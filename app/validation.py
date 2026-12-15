"""Exact normalized quotations establish provenance, not semantic entailment."""
import re
from app.schemas import GeneratedAnswer

def normalize(text: str) -> str:
    return ' '.join(text.split()).casefold()

def citation_problem(citation: dict, chunks: dict, kb_id: str) -> str | None:
    chunk = chunks.get(citation['chunk_id'])
    if not chunk or chunk['kb_id'] != kb_id:
        return 'Citation was not available in this knowledge base.'
    quotation = normalize(citation['quote'])
    if (citation['document_id'] != chunk['document_id'] or citation['section_id'] != chunk['section_id']
            or not quotation or quotation not in normalize(chunk['text'])):
        return 'Citation metadata or quotation is invalid.'
    return None

def validate(answer: GeneratedAnswer, evidence: list[dict], kb_id: str) -> list[str]:
    chunks = {c['chunk_id']: c for c in evidence}
    issues = []
    for citation in answer.citations:
        problem = citation_problem(citation.model_dump(), chunks, kb_id)
        if problem:
            issues.append(problem)
    cited = {c.chunk_id for c in answer.citations}
    for fact in answer.supported_facts:
        if not set(fact.chunk_ids) <= cited:
            issues.append('A supported fact lacks a corresponding citation.')
    for part in answer.question_parts:
        if part.supported and (not part.chunk_ids or not set(part.chunk_ids) <= cited):
            issues.append('A question component lacks a corresponding citation.')
    if answer.answerability != 'insufficient_evidence' and (not answer.citations or not answer.supported_facts):
        issues.append('Substantive answers require cited facts.')
    # Deterministic numerical guard catches values absent from all quoted evidence.
    quoted = normalize(' '.join(c.quote for c in answer.citations))
    pattern = r'(?<!\d)\d+(?:\.\d+)?(?!\d)'
    quoted_numbers = set(re.findall(pattern, quoted))
    for number in re.findall(pattern, answer.answer):
        if number not in quoted_numbers:
            issues.append(f'Numerical assertion {number} absent from quotations; derived calculations require human review.')
    return sorted(set(issues))
