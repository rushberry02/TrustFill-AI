"""Human review preserves the AI draft and records explicit approval."""
from app import database as db
from app.questionnaire import is_binary
import re

RESPONSE_VALUES = ['Yes', 'No', 'Partial', 'Not applicable', 'Insufficient evidence']

def get_response_value(answer: dict) -> str | None:
    if answer.get('human_response_value') in RESPONSE_VALUES:
        return answer['human_response_value']
    generated = (answer.get('result') or {}).get('generated', {})
    if generated.get('answerability') == 'insufficient_evidence':
        return 'Insufficient evidence'
    text = ' '.join(generated.get('answer', '').split()).casefold()
    if text.startswith(('no evidence', 'no information', 'no documentation')):
        return None
    if generated.get('response_value') in RESPONSE_VALUES:
        return generated['response_value']
    if generated.get('answerability') == 'partially_supported':
        return 'Partial'
    for value in RESPONSE_VALUES:
        if re.match(re.escape(value.casefold())+r'(?=\W|$)', text):
            return value
    return None

def review_answer(answer_id: str, owner: str, action: str, text: str | None = None, response_value: str | None = None) -> dict:
    answer = db.get(answer_id, owner, 'answer')
    if answer['status'] in {'pending', 'processing', 'error'}:
        raise ValueError('Generate an answer before reviewing it.')
    if action == 'edit':
        if text is None or not text.strip():
            raise ValueError('An edited answer cannot be empty.')
        answer.update(human_answer=text, human_edited=True, review_status='needs_review', status='needs_review')
        if response_value is not None:
            if response_value not in RESPONSE_VALUES:
                raise ValueError('Choose a permitted response value.')
            answer['human_response_value'] = response_value
    elif action == 'approve':
        if answer.get('stale'):
            raise ValueError('Source documents changed. Reindex and regenerate before approving this answer.')
        if is_binary(answer.get('question_data', {})) and get_response_value(answer) is None:
            raise ValueError('Select an explicit Yes/No response value before approval.')
        answer.update(review_status='approved', status='approved')
    elif action == 'reject':
        answer.update(review_status='rejected', status='rejected')
    elif action == 'needs_information':
        answer.update(review_status='needs_information', status='needs_review')
    else:
        raise ValueError('Unknown review action.')
    db.audit(answer_id, owner, {'action': action, 'human_answer': text, 'response_value': response_value})
    return db.put('answer', owner, answer, answer_id)
