"""Bounded Groq JSON calls. Failures are errors, never abstentions."""
import json
import os
import time
import threading
import re
from collections import deque
from pydantic import BaseModel, ConfigDict
from app.config import MODEL, VERIFY_MODEL
from app.schemas import GeneratedAnswer
from app.prompts import SYSTEM, VERIFY

_request_lock = threading.Lock()
_usage: dict[str, deque] = {}

def rate_limit_info(error) -> dict:
    """Keep safe quota diagnostics, never provider IDs, payloads or credentials."""
    body = getattr(error, 'body', {})
    detail = body.get('error', body) if isinstance(body, dict) else {}
    message = str(detail.get('message', '')).lower() if isinstance(detail, dict) else ''
    headers = getattr(getattr(error, 'response', None), 'headers', {})
    daily = ('requests per day' in message or 'tokens per day' in message
             or headers.get('x-ratelimit-remaining-requests') == '0')
    scope = 'daily' if daily else 'per_minute' if 'per minute' in message else 'unknown'
    result = {'scope': scope}
    for label, pattern in [('requested', r'requested\s+(\d+)'), ('limit', r'limit\s+(\d+)'), ('used', r'used\s+(\d+)')]:
        match = re.search(pattern, message)
        if match:
            result[label] = int(match[1])
    return result

def compact_evidence(evidence: list[dict]) -> list[dict]:
    return [{key: chunk.get(key, '') for key in ['chunk_id', 'document_id', 'document_title', 'section_id', 'section_title', 'text']}
            for chunk in evidence]

def alias_evidence(evidence: list[dict]) -> tuple[list[dict], dict[str, str]]:
    """Short per-request labels avoid asking an LLM to copy 64 hex characters."""
    compact = compact_evidence(evidence)
    mapping = {}
    for number, chunk in enumerate(compact, 1):
        alias = f'E{number}'
        mapping[alias] = chunk['chunk_id']
        chunk['chunk_id'] = alias
    return compact, mapping

def remap_answer(answer: GeneratedAnswer, mapping: dict[str, str]) -> GeneratedAnswer:
    result = answer.model_copy(deep=True)
    for citation in result.citations:
        citation.chunk_id = mapping.get(citation.chunk_id, citation.chunk_id)
    for item in [*result.supported_facts, *result.question_parts]:
        item.chunk_ids = [mapping.get(identifier, identifier) for identifier in item.chunk_ids]
    return result

def pace(estimated_tokens: int, model: str):
    """Conservative rolling free-tier token budget within this API process."""
    budget = int(os.getenv('GROQ_TPM_BUDGET', '7500'))
    if estimated_tokens > budget:
        raise RuntimeError('Evidence payload exceeds the configured token budget. Reduce evidence size.')
    usage = _usage.setdefault(model, deque())
    while usage:
        now = time.monotonic()
        while usage and now-usage[0][0] >= 61:
            usage.popleft()
        if sum(tokens for _, tokens in usage) + estimated_tokens <= budget:
            break
        time.sleep(min(30, max(0.1, 61-(now-usage[0][0]))))

class Verification(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    claims_supported: bool
    complete: bool
    issues: list[str]

def request_json(system: str, payload: dict, schema: type[BaseModel], model: str = MODEL) -> BaseModel:
    from groq import Groq, APIConnectionError, APIStatusError
    if not os.getenv('GROQ_API_KEY'):
        raise RuntimeError('Configure GROQ_API_KEY in the backend environment.')
    client = Groq(api_key=os.environ['GROQ_API_KEY'], timeout=45, max_retries=0)
    last = None
    for attempt in range(3):
        try:
            messages = [{'role': 'system', 'content': system + '\nJSON schema: ' + json.dumps(schema.model_json_schema())},
                        {'role': 'user', 'content': json.dumps(payload)}]
            with _request_lock:
                options = {'reasoning_effort': os.getenv('GROQ_REASONING_EFFORT', 'low')} if ('gpt-oss' in model or model.startswith('qwen/')) else {}
                if 'gpt-oss' in model:
                    options['include_reasoning'] = False
                if model.startswith('qwen/'):
                    options['reasoning_format'] = 'hidden'
                output_budget = int(os.getenv('GROQ_MAX_COMPLETION_TOKENS', '4000'))
                if not 1000 <= output_budget <= 6000:
                    raise RuntimeError('Completion budget must be between 1000 and 6000 tokens.')
                estimated_input = int(len(json.dumps(messages))/3)
                available = int(os.getenv('GROQ_TPM_BUDGET', '7500')) - estimated_input
                output_budget = min(output_budget, available)
                if output_budget < 1000:
                    raise RuntimeError('Evidence payload leaves insufficient free-tier response budget.')
                pace(estimated_input + output_budget, model)
                response = client.chat.completions.create(
                    model=model, temperature=0, max_tokens=output_budget, response_format={'type': 'json_object'}, messages=messages, **options)
                _usage[model].append((time.monotonic(), response.usage.total_tokens if response.usage else 3000))
            if getattr(response.choices[0], 'finish_reason', None) == 'length':
                raise RuntimeError('Groq response truncated at the configured output budget.')
            return schema.model_validate_json(response.choices[0].message.content)
        except APIStatusError as exc:
            if exc.status_code not in {429, 500, 502, 503, 504}:
                raise RuntimeError(f'Groq request rejected (HTTP {exc.status_code}).') from exc
            last = exc
            if exc.status_code == 429 and attempt < 2:
                try:
                    delay = float(exc.response.headers.get('retry-after', '60'))
                except ValueError:
                    delay = 60
                time.sleep(min(60, max(1, delay)))
                continue
        except (APIConnectionError, ValueError) as exc:
            last = exc
        if attempt < 2:
            time.sleep(2 ** attempt)
    raise RuntimeError('Groq failed after three bounded attempts; retry this question.') from last

def generate(question: str, evidence: list[dict], feedback: list[str]) -> GeneratedAnswer:
    compact, mapping = alias_evidence(evidence)
    output = request_json(SYSTEM, {'question': question, 'evidence': compact, 'correction_feedback': feedback}, GeneratedAnswer)
    return remap_answer(output, mapping)

def verify(question: str, answer: GeneratedAnswer, evidence: list[dict]) -> Verification:
    compact, mapping = alias_evidence(evidence)
    draft = remap_answer(answer, {value: key for key, value in mapping.items()})
    return request_json(VERIFY, {'question': question, 'draft': draft.model_dump(), 'evidence': compact}, Verification, model=VERIFY_MODEL)
