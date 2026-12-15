"""Synthetic reviewer sessions and bounded live access; frozen app/ is reused unchanged."""
import copy
import hashlib
import json
import os
import secrets
import threading
import time
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from fastapi import APIRouter, BackgroundTasks, Header, HTTPException
from fastapi.responses import Response
from app import database as db
from app.config import ROOT, SAMPLE_KB, SAMPLE_QUESTIONS
from app.ingestion import extract_chunks
from app.main import new_questionnaire
from app.batch import process, answers_for
from app.review import review_answer, get_response_value
from app.export import export_questionnaire
from app.questionnaire import parse_questionnaire
from app.schemas import ReviewAction

router = APIRouter(prefix='/demo')
_live_guard = threading.Lock()  # One API worker; avoid simultaneous model loads/calls.
ASSETS = ROOT/'hosting/assets'
SESSION_SECONDS = 2*60*60
MAX_ACTIVE_SESSIONS = 30
MAX_SESSIONS_PER_HOUR = 40
DAILY_LIVE_LIMIT = 2

@lru_cache(maxsize=1)
def seed():
    return json.loads((ASSETS/'demo_seed.json').read_text(encoding='utf-8'))


def tables(connection):
    connection.execute('CREATE TABLE IF NOT EXISTS demo_sessions (token_hash TEXT PRIMARY KEY, owner TEXT, kb_id TEXT, created REAL, expires REAL, live_uses INTEGER)')
    connection.execute('CREATE TABLE IF NOT EXISTS demo_budget (day TEXT PRIMARY KEY, attempts INTEGER)')
    connection.execute('CREATE TABLE IF NOT EXISTS demo_provider_pause (id INTEGER PRIMARY KEY, until REAL)')


def session_for(authorization):
    token = authorization.removeprefix('Bearer ') if authorization.startswith('Bearer ') else ''
    if len(token)<32:
        raise HTTPException(401,'Demo session missing. Choose Demo Login to start.')
    digest = hashlib.sha256(token.encode()).hexdigest()
    with db.connection() as connection:
        tables(connection)
        row = connection.execute('SELECT * FROM demo_sessions WHERE token_hash=?',(digest,)).fetchone()
    if not row or row['expires']<=time.time():
        raise HTTPException(401,'Demo session expired. Start a new demo; download work before leaving.')
    return dict(row)


def remapped_result(result, chunks):
    by_content = {(c['source_filename'],c['section_id'],c['text']):c for c in chunks}
    result = copy.deepcopy(result); mapping={}
    for i, old in enumerate(result['evidence']):
        new = copy.deepcopy(by_content[(old['source_filename'],old['section_id'],old['text'])])
        mapping[old['chunk_id']]=new['chunk_id']
        if 'dense_score' in old: new['dense_score']=old['dense_score']
        result['evidence'][i]=new
    for citation in result['generated']['citations']:
        citation['chunk_id']=mapping[citation['chunk_id']]
    for item in result['generated']['supported_facts']+result['generated']['question_parts']:
        item['chunk_ids']=[mapping[x] for x in item['chunk_ids']]
    return result


def cleanup_expired(connection):
    rows=connection.execute('SELECT owner FROM demo_sessions WHERE expires<=?',(time.time(),)).fetchall()
    for row in rows:
        owner=row['owner']
        if not owner.startswith('demo:'): continue
        projects=connection.execute("SELECT body FROM records WHERE kind='questionnaire' AND owner=?",(owner,)).fetchall()
        for project in projects:
            path=Path(json.loads(project['body'])['original_path']).resolve()
            if path.is_relative_to(db.DATA_DIR.resolve()): path.unlink(missing_ok=True)
        connection.execute('DELETE FROM records WHERE owner=?',(owner,))
        connection.execute('DELETE FROM audit WHERE owner=?',(owner,))
    connection.execute('DELETE FROM demo_sessions WHERE expires<=?',(time.time(),))


@router.post('/sessions')
def create_session():
    token=secrets.token_urlsafe(32); digest=hashlib.sha256(token.encode()).hexdigest()
    owner='demo:'+digest; now=time.time()
    with db.connection() as connection:
        tables(connection); connection.execute('BEGIN IMMEDIATE'); cleanup_expired(connection)
        active=connection.execute('SELECT COUNT(*) FROM demo_sessions').fetchone()[0]
        recent=connection.execute('SELECT COUNT(*) FROM demo_sessions WHERE created>?',(now-3600,)).fetchone()[0]
        if active>=MAX_ACTIVE_SESSIONS or recent>=MAX_SESSIONS_PER_HOUR:
            raise HTTPException(429,'Demo session capacity reached. Please try later.')
        connection.execute('INSERT INTO demo_sessions VALUES (?,?,?,?,?,0)',(digest,owner,'',now,now+SESSION_SECONDS))
    kb=db.put('kb',owner,{'name':'MeridianCloud | synthetic reviewer workspace','chunks':[],'index_status':'pending'})
    chunks=[c for p in sorted(SAMPLE_KB.glob('*.md')) for c in extract_chunks(p.name,p.read_bytes(),kb['id'])]
    kb.update(chunks=chunks); db.put('kb',owner,kb,kb['id'])
    prepared={a['question_id']:a for a in seed()['answers']}
    sources=[('Quick review | 3 questions.csv',ASSETS/'quick_review.csv'),
             ('MeridianCloud | full 60 questions.xlsx',SAMPLE_QUESTIONS/'security_questionnaire.xlsx')]
    for name,path in sources:
        project=new_questionnaire(kb['id'],name,path.read_bytes(),owner)
        for answer in answers_for(project['id'],owner):
            qid=answer['question_data']['question_id']
            answer.update(demo_origin='not_generated',demo_live_allowed=qid in prepared)
            if qid in prepared:
                item=prepared[qid]; result=remapped_result(item['result'],chunks)
                answer.update(result=result,demo_saved_result=copy.deepcopy(result),
                    status='needs_review' if result['confidence']['needs_review'] else 'drafted',
                    review_status='pending',demo_origin='previously_generated',
                    model=item['model'],verification_model=item['verification_model'])
                db.audit(answer['id'],owner,{'action':'demo_example_loaded','disclosure':seed()['disclosure']})
            db.put('answer',owner,answer,answer['id'])
    with db.connection() as connection:
        connection.execute('UPDATE demo_sessions SET kb_id=? WHERE token_hash=?',(kb['id'],digest))
    return {'token':token,'expires_at':now+SESSION_SECONDS,'disclosure':seed()['disclosure']}


def availability(session):
    day=datetime.now(timezone.utc).date().isoformat()
    with db.connection() as connection:
        tables(connection)
        row=connection.execute('SELECT attempts FROM demo_budget WHERE day=?',(day,)).fetchone()
        pause=connection.execute('SELECT until FROM demo_provider_pause WHERE id=1').fetchone()
    enabled=os.getenv('DEMO_LIVE_ENABLED','false').lower()=='true'
    configured=bool(os.getenv('GROQ_API_KEY') and os.getenv('PINECONE_API_KEY'))
    remaining=max(0,DAILY_LIVE_LIMIT-(row['attempts'] if row else 0))
    blocked=bool(pause and pause['until']>time.time())
    allowed=enabled and configured and remaining>0 and session['live_uses']==0 and not blocked
    return {'allowed':allowed,'enabled':enabled,'configured':configured,'remaining_global_attempts':remaining,
            'session_attempt_used':bool(session['live_uses']),'provider_paused':blocked,
            'limits':'One live question per session; two attempts per UTC day across all demo sessions. Failed attempts count.'}


@router.get('/workspace')
def workspace(authorization: str=Header(default='')):
    session=session_for(authorization); owner=session['owner']
    kb=db.get(session['kb_id'],owner,'kb')
    projects=[{k:p[k] for k in ['id','filename','question_count']} for p in db.records('questionnaire',owner)]
    return {'knowledge_base':kb,'projects':projects,'disclosure':seed()['disclosure'],
            'live':availability(session),'expires_at':session['expires']}


@router.get('/projects/{project_id}/answers')
def project_answers(project_id: str,authorization: str=Header(default='')):
    session=session_for(authorization)
    answers=answers_for(project_id,session['owner'])
    for answer in answers: answer['response_value']=get_response_value(answer)
    return answers


@router.patch('/answers/{answer_id}')
def review(answer_id: str,body: ReviewAction,authorization: str=Header(default='')):
    session=session_for(authorization)
    return review_answer(answer_id,session['owner'],body.action,body.answer,body.response_value)


@router.get('/answers/{answer_id}/audit')
def audit(answer_id: str,authorization: str=Header(default='')):
    return db.history(answer_id,session_for(authorization)['owner'])


@router.post('/answers/{answer_id}/restore')
def restore(answer_id: str,authorization: str=Header(default='')):
    owner=session_for(authorization)['owner']; answer=db.get(answer_id,owner,'answer')
    if answer['status']=='processing': raise HTTPException(409,'Wait for the current attempt to finish.')
    if not answer.get('demo_saved_result'): raise HTTPException(422,'No saved example exists for this question.')
    db.audit(answer_id,owner,{'action':'restore_saved_demo_example','snapshot':answer})
    for key in ['human_answer','human_edited','human_response_value']: answer.pop(key,None)
    answer.update(result=copy.deepcopy(answer['demo_saved_result']),review_status='pending',
        status='needs_review' if answer['demo_saved_result']['confidence']['needs_review'] else 'drafted',
        demo_origin='previously_generated',error=None,failure_reason=None,stale=False)
    return db.put('answer',owner,answer,answer_id)


def run_live(project_id,owner,answer_id):
    try:
        answer=db.get(answer_id,owner,'answer')
        db.audit(answer_id,owner,{'action':'before_demo_live_attempt','snapshot':answer})
        for key in ['human_answer','human_edited','human_response_value']: answer.pop(key,None)
        answer.update(status='processing',review_status='pending')
        db.put('answer',owner,answer,answer_id)
        project=db.get(project_id,owner,'questionnaire'); kb=db.get(project['kb_id'],owner,'kb')
        if kb['index_status']!='indexed':
            from app.embeddings import embed,embedding_text,RECIPE
            from app.pinecone_store import upsert_chunks
            upsert_chunks(kb['chunks'],embed([embedding_text(c) for c in kb['chunks']]),kb['id'])
            kb.update(index_status='indexed',embedding_recipe=RECIPE); db.put('kb',owner,kb,kb['id'])
        process(project_id,owner,answer_id)  # Exact frozen batching, retrieval and answering pipeline.
        answer=db.get(answer_id,owner,'answer')
        answer['demo_origin']='live_failed' if answer['status']=='error' else 'live_generated'
        answer['demo_attempted_at']=datetime.now(timezone.utc).isoformat()
        db.put('answer',owner,answer,answer_id)
        if answer.get('failure_reason') in {'daily_quota','rate_limited'}:
            with db.connection() as connection:
                connection.execute('INSERT OR REPLACE INTO demo_provider_pause VALUES (1,?)',(time.time()+86400,))
    except Exception as exc:
        answer=db.get(answer_id,owner,'answer')
        answer.update(status='error',review_status='pending',result=None,demo_origin='live_failed',
                      error='Live generation is unavailable. Restore the saved example to continue reviewing.',
                      failure_reason='provider_or_processing_error',error_type=type(exc).__name__)
        db.audit(answer_id,owner,{'action':'demo_live_failed','error_type':type(exc).__name__})
        db.put('answer',owner,answer,answer_id)
    finally:
        _live_guard.release()


@router.post('/answers/{answer_id}/generate')
def generate(answer_id: str,tasks: BackgroundTasks,authorization: str=Header(default='')):
    session=session_for(authorization); answer=db.get(answer_id,session['owner'],'answer')
    if not answer.get('demo_live_allowed'): raise HTTPException(403,'Live demo is limited to prepared synthetic examples.')
    if not availability(session)['allowed']:
        raise HTTPException(429,'Live demo is disabled, unavailable, or its allowance is exhausted. Saved examples, review and downloads still work.')
    if not _live_guard.acquire(blocking=False): raise HTTPException(409,'Another controlled demo generation is running. Try later.')
    try:
        day=datetime.now(timezone.utc).date().isoformat()
        with db.connection() as connection:
            tables(connection); connection.execute('BEGIN IMMEDIATE')
            current=connection.execute('SELECT live_uses FROM demo_sessions WHERE token_hash=?',(session['token_hash'],)).fetchone()
            budget=connection.execute('SELECT attempts FROM demo_budget WHERE day=?',(day,)).fetchone()
            if current['live_uses'] or (budget and budget['attempts']>=DAILY_LIVE_LIMIT):
                raise HTTPException(429,'The controlled live allowance has been used.')
            connection.execute('UPDATE demo_sessions SET live_uses=live_uses+1 WHERE token_hash=?',(session['token_hash'],))
            connection.execute('INSERT INTO demo_budget VALUES (?,1) ON CONFLICT(day) DO UPDATE SET attempts=attempts+1',(day,))
        tasks.add_task(run_live,answer['project_id'],session['owner'],answer_id)
        return {'status':'scheduled','limits':availability(session)['limits']}
    except Exception:
        _live_guard.release(); raise


@router.get('/projects/{project_id}/export')
def export(project_id: str,draft: bool=True,format: str='',authorization: str=Header(default='')):
    owner=session_for(authorization)['owner']; project=db.get(project_id,owner,'questionnaire')
    answers=answers_for(project_id,owner)
    if any(a['status']=='processing' for a in answers): raise HTTPException(409,'Wait for this project to finish processing.')
    extension=format or Path(project['filename']).suffix.lstrip('.')
    if extension not in {'csv','xlsx'}: raise HTTPException(422,'Choose CSV or XLSX.')
    if project['question_count']==3 and extension!='csv': raise HTTPException(422,'The quick-review source format is CSV.')
    original=Path(project['original_path']).read_bytes(); filename=project['filename']
    if extension!=Path(filename).suffix.lstrip('.'):
        path=SAMPLE_QUESTIONS/f'security_questionnaire.{extension}'; original=path.read_bytes(); filename=path.name
        mapping={q['question_id']:q for q in parse_questionnaire(filename,original)}
        answers=[dict(a,question_data=mapping[a['question_data']['question_id']]) for a in answers]
    data=export_questionnaire(original,filename,answers,draft)
    return Response(data,media_type='application/octet-stream',headers={'Content-Disposition':f'attachment; filename="trustfill-demo-{"draft" if draft else "approved"}.{extension}"'})
