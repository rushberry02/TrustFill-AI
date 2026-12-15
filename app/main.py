"""REST API for a private single-owner prototype. Public mode refuses private uploads."""
import hashlib
import os
import secrets
import uuid
from pathlib import Path
from fastapi import FastAPI, Depends, Header, HTTPException, UploadFile, BackgroundTasks
from fastapi.responses import Response, JSONResponse
from pydantic import BaseModel
from app import database as db
from app.config import DATA_DIR, MAX_BYTES, PUBLIC_DEMO, SAMPLE_KB, SAMPLE_QUESTIONS
from app.ingestion import extract_chunks
from app.questionnaire import parse_questionnaire
from app.batch import process, answers_for, is_processing
from app.review import review_answer, get_response_value
from app.export import export_questionnaire
from app.schemas import ReviewAction
from pinecone.exceptions import PineconeException

app = FastAPI(title='TrustFill AI', version='0.1.0')

def owner(x_workspace_token: str = Header(default='')) -> str:
    configured = os.getenv('WORKSPACE_TOKEN', '')
    if len(configured) < 24:
        raise HTTPException(503, 'Configure WORKSPACE_TOKEN with at least 24 random characters.')
    if not secrets.compare_digest(configured, x_workspace_token):
        raise HTTPException(401, 'Invalid workspace token.')
    return hashlib.sha256(configured.encode()).hexdigest()

@app.exception_handler(KeyError)
async def missing(request, exc):
    return JSONResponse(status_code=404, content={'detail': 'Record not found.'})

@app.exception_handler(ValueError)
async def invalid(request, exc):
    return JSONResponse(status_code=422, content={'detail': str(exc)})

@app.exception_handler(RuntimeError)
async def unavailable(request, exc):
    return JSONResponse(status_code=503, content={'detail': 'Provider unavailable. Check backend configuration and provider status.'})

@app.exception_handler(PineconeException)
async def pinecone_unavailable(request, exc):
    return JSONResponse(status_code=503, content={'detail': 'Pinecone unavailable. Check index readiness, credentials and account limits.'})

@app.get('/health')
def health():
    return {'status': 'ok', 'public_demo': PUBLIC_DEMO, 'providers_configured': {
        'groq': bool(os.getenv('GROQ_API_KEY')), 'pinecone': bool(os.getenv('PINECONE_API_KEY'))}}

class KBRequest(BaseModel):
    name: str

@app.post('/knowledge-bases')
def create_kb(body: KBRequest, user=Depends(owner)):
    if PUBLIC_DEMO:
        raise HTTPException(403, 'Public demo is read-only; uploads and processing are local only.')
    return db.put('kb', user, {'name': body.name[:100], 'chunks': [], 'index_status': 'empty'})

@app.get('/knowledge-bases')
def list_kbs(user=Depends(owner)):
    return [{k: v for k, v in kb.items() if k != 'chunks'} for kb in db.records('kb', user)]

def editable():
    if PUBLIC_DEMO:
        raise HTTPException(403, 'Public demo is read-only. Use a private local instance for changes.')

def ingest(kb_id: str, user: str, files: list[tuple[str, bytes]]):
    kb = db.get(kb_id, user, 'kb')
    if any(is_processing(p['id']) for p in db.records('questionnaire', user) if p['kb_id'] == kb_id):
        raise HTTPException(409, 'Wait until this knowledge base finishes processing before changing its sources.')
    chunks = kb['chunks']
    changed = set()
    for name, content in files:
        new = extract_chunks(name, content, kb_id)
        if new and any(c['document_hash'] == new[0]['document_hash'] and c['source_filename'] == name for c in chunks):
            continue
        chunks = [c for c in chunks if c['source_filename'] != name] + new
        changed.add(name)
    if not changed:
        return {'chunks': len(chunks), 'index_status': kb['index_status'], 'duplicate': True}
    kb.update(chunks=chunks, index_status='pending')
    db.put('kb', user, kb, kb_id)
    projects = {p['id'] for p in db.records('questionnaire', user) if p['kb_id'] == kb_id}
    for answer in db.records('answer', user):
        evidence = (answer.get('result') or {}).get('evidence', [])
        if answer['project_id'] in projects and any(c['source_filename'] in changed for c in evidence):
            answer.update(stale=True, status='needs_review', review_status='needs_review')
            db.audit(answer['id'], user, {'action': 'source_changed', 'filenames': sorted(changed)})
            db.put('answer', user, answer, answer['id'])
    return {'chunks': len(chunks), 'index_status': 'pending'}

@app.post('/knowledge-bases/{kb_id}/documents')
async def upload_document(kb_id: str, file: UploadFile, user=Depends(owner)):
    editable()
    return ingest(kb_id, user, [(file.filename or '', await file.read(MAX_BYTES+1))])

@app.post('/knowledge-bases/{kb_id}/sample')
def load_sample(kb_id: str, user=Depends(owner)):
    editable()
    return ingest(kb_id, user, [(p.name, p.read_bytes()) for p in sorted(SAMPLE_KB.glob('*.md'))])

@app.get('/knowledge-bases/{kb_id}/documents')
def documents(kb_id: str, user=Depends(owner)):
    kb = db.get(kb_id, user, 'kb')
    return {'index_status': kb['index_status'], 'chunks': kb['chunks']}

@app.post('/knowledge-bases/{kb_id}/index')
def index_kb(kb_id: str, user=Depends(owner)):
    editable()
    from app.embeddings import embed, embedding_text, RECIPE
    from app.pinecone_store import upsert_chunks
    kb = db.get(kb_id, user, 'kb')
    if any(is_processing(p['id']) for p in db.records('questionnaire', user) if p['kb_id'] == kb_id):
        raise HTTPException(409, 'Wait until processing finishes before reindexing.')
    if not kb['chunks']:
        raise ValueError('Upload documents first.')
    upsert_chunks(kb['chunks'], embed([embedding_text(c) for c in kb['chunks']]), kb_id)
    kb['index_status'] = 'indexed'
    kb['embedding_recipe'] = RECIPE
    db.put('kb', user, kb, kb_id)
    return {'status': 'indexed', 'chunks': len(kb['chunks'])}

def new_questionnaire(kb_id, name, content, user):
    db.get(kb_id, user, 'kb')
    questions = parse_questionnaire(name, content)
    identifier = uuid.uuid4().hex
    path = DATA_DIR / (identifier + Path(name).suffix.lower())
    path.write_bytes(content)
    project = db.put('questionnaire', user, {'kb_id': kb_id, 'filename': Path(name).name,
                      'original_path': str(path), 'question_count': len(questions)}, identifier)
    for question in questions:
        db.put('answer', user, {'project_id': identifier, 'question_data': question,
                               'status': 'pending', 'review_status': 'pending'})
    return project

@app.post('/questionnaires')
async def upload_questionnaire(kb_id: str, file: UploadFile, user=Depends(owner)):
    editable()
    return new_questionnaire(kb_id, file.filename or '', await file.read(MAX_BYTES+1), user)

@app.post('/questionnaires/sample')
def sample_questionnaire(kb_id: str, user=Depends(owner)):
    editable()
    path = SAMPLE_QUESTIONS / 'security_questionnaire.xlsx'
    return new_questionnaire(kb_id, path.name, path.read_bytes(), user)

@app.get('/questionnaires')
def list_questionnaires(user=Depends(owner)):
    return [{k: v for k, v in p.items() if k != 'original_path'} for p in db.records('questionnaire', user)]

@app.post('/questionnaires/{project_id}/process')
def start(project_id: str, tasks: BackgroundTasks, user=Depends(owner)):
    editable()
    project = db.get(project_id, user, 'questionnaire')
    if db.get(project['kb_id'], user, 'kb')['index_status'] != 'indexed':
        raise ValueError('Index documents before processing.')
    tasks.add_task(process, project_id, user)
    return {'status': 'scheduled'}

@app.get('/questionnaires/{project_id}/status')
def status(project_id: str, user=Depends(owner)):
    answers = answers_for(project_id, user)
    counts = {s: sum(a['status'] == s for a in answers) for s in
              ['pending', 'processing', 'drafted', 'needs_review', 'approved', 'rejected', 'error']}
    return {'total': len(answers), 'counts': counts, 'running': is_processing(project_id)}

@app.get('/questionnaires/{project_id}/answers')
def list_answers(project_id: str, user=Depends(owner)):
    answers = answers_for(project_id, user)
    for answer in answers:
        answer['response_value'] = get_response_value(answer)
    return answers

@app.patch('/answers/{answer_id}')
def review(answer_id: str, body: ReviewAction, user=Depends(owner)):
    editable()
    answer = db.get(answer_id, user, 'answer')
    if answer['status'] == 'processing':
        raise HTTPException(409, 'Wait until this question finishes before reviewing it.')
    return review_answer(answer_id, user, body.action, body.answer, body.response_value)

@app.post('/answers/{answer_id}/retry')
def retry(answer_id: str, tasks: BackgroundTasks, user=Depends(owner)):
    editable()
    answer = db.get(answer_id, user, 'answer')
    if is_processing(answer['project_id']):
        raise HTTPException(409, 'Project is already processing.')
    tasks.add_task(process, answer['project_id'], user, answer_id)
    return {'status': 'scheduled'}

@app.get('/answers/{answer_id}/audit')
def audit(answer_id: str, user=Depends(owner)):
    return db.history(answer_id, user)

@app.get('/questionnaires/{project_id}/export')
def export(project_id: str, draft: bool = False, user=Depends(owner)):
    project = db.get(project_id, user, 'questionnaire')
    if is_processing(project_id):
        raise HTTPException(409, 'Wait until processing finishes before exporting.')
    content = export_questionnaire(Path(project['original_path']).read_bytes(), project['filename'],
                                  answers_for(project_id, user), draft)
    suffix = Path(project['filename']).suffix.lower()
    return Response(content, media_type='application/octet-stream',
                    headers={'Content-Disposition': f'attachment; filename="trustfill-{"draft" if draft else "approved"}{suffix}"'})
