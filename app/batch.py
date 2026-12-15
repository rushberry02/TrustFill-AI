"""Sequential resumable processing with durable per-question results."""
import time
from filelock import FileLock, Timeout
from app import database as db
from app.config import MODEL, VERIFY_MODEL
from app.workflow import run_question
from app.llm import rate_limit_info

def answers_for(project_id: str, owner: str) -> list[dict]:
    db.get(project_id, owner, 'questionnaire')
    return sorted([a for a in db.records('answer', owner) if a['project_id'] == project_id],
                  key=lambda a: a['question_data'].get('row', 0))

def process(project_id: str, owner: str, retry_id: str | None = None):
    lock = FileLock(str(db.DATA_DIR / f'{project_id}.lock'))
    try:
        lock.acquire(timeout=0)
    except Timeout:
        return
    try:
        project = db.get(project_id, owner, 'questionnaire')
        kb = db.get(project['kb_id'], owner, 'kb')
        if kb.get('index_status') != 'indexed':
            raise ValueError('Index the knowledge base before processing.')
        for answer in answers_for(project_id, owner):
            if retry_id and answer['id'] != retry_id:
                continue
            if not retry_id and answer['status'] not in {'pending', 'processing', 'error'}:
                continue
            # All earlier drafts/edits stay in audit; regeneration requires fresh approval.
            if answer.get('result'):
                db.audit(answer['id'], owner, {'action': 'before_regeneration', 'snapshot': answer})
            answer.update(status='processing', review_status='pending', error=None,
                          failure_reason=None, error_type=None, provider_status=None)
            answer.pop('human_answer', None)
            answer.pop('human_edited', None)
            answer.pop('human_response_value', None)
            db.put('answer', owner, answer, answer['id'])
            started = time.monotonic()
            try:
                result = run_question(answer['question_data']['question'], kb['id'], kb['chunks'])
                answer.update(result=result, status='needs_review' if result['confidence']['needs_review'] else 'drafted',
                              review_status='pending', stale=False, model=MODEL, verification_model=VERIFY_MODEL, latency_seconds=time.monotonic()-started)
                db.audit(answer['id'], owner, {'action': 'generated', 'result': result, 'model': MODEL, 'verification_model': VERIFY_MODEL})
            except Exception as exc:
                root = exc.__cause__
                quota = rate_limit_info(root) if getattr(root, 'status_code', None) == 429 else {}
                reason = ('daily_quota' if quota.get('scope') == 'daily' else 'rate_limited') if getattr(root, 'status_code', None) == 429 else (
                    'output_truncated' if str(exc).startswith('Groq response truncated') else (
                    'invalid_output' if type(root).__name__ == 'ValidationError' else 'provider_or_processing_error'))
                # Never persist provider exception strings containing request payloads or secrets.
                answer.update(status='error', review_status='pending', result=None,
                              error='Processing failed. Check provider credentials, limits and connectivity; retry this question.',
                              error_type=type(exc).__name__, provider_status=getattr(exc.__cause__, 'status_code', None),
                              failure_reason=reason,
                              quota_details=quota,
                              latency_seconds=time.monotonic()-started)
                db.audit(answer['id'], owner, {'action': 'processing_error', 'reason': reason,
                                              'provider_status': answer['provider_status']})
            db.put('answer', owner, answer, answer['id'])
            if answer.get('failure_reason') == 'daily_quota' and answer['status'] == 'error':
                break
    finally:
        lock.release()

def is_processing(project_id: str) -> bool:
    lock = FileLock(str(db.DATA_DIR / f'{project_id}.lock'))
    try:
        lock.acquire(timeout=0)
    except Timeout:
        return True
    lock.release()
    return False
