"""Public demo boundary regressions. Providers are mocked; no live accuracy claim."""
import copy
import csv
import io
import json
import time
import pytest
from fastapi.testclient import TestClient
from app import database as db
from app import main,batch
from hosting import demo_service as demo
from hosting.api import api

@pytest.fixture
def client(tmp_path,monkeypatch):
    monkeypatch.setattr(db,'DATA_DIR',tmp_path)
    monkeypatch.setattr(main,'DATA_DIR',tmp_path)
    monkeypatch.setenv('WORKSPACE_TOKEN','private-test-token-that-is-not-a-real-secret')
    monkeypatch.setenv('DEMO_LIVE_ENABLED','false')
    with TestClient(api) as client: yield client


def login(client):
    response=client.post('/demo/sessions'); assert response.status_code==200
    headers={'Authorization':'Bearer '+response.json()['token']}
    workspace=client.get('/demo/workspace',headers=headers).json()
    project=next(p for p in workspace['projects'] if p['question_count']==3)
    answers=client.get(f"/demo/projects/{project['id']}/answers",headers=headers).json()
    return headers,workspace,project,answers


def test_demo_login_and_cross_session_boundaries(client):
    private=db.put('kb','private-owner',{'name':'PRIVATE-SENTINEL','chunks':[]})
    a,wa,pa,aa=login(client); b,wb,pb,ab=login(client)
    assert a!=b and pa['id']!=pb['id'] and aa[0]['id']!=ab[0]['id']
    assert len(wa['knowledge_base']['chunks'])==191
    assert sorted(p['question_count'] for p in wa['projects'])==[3,60]
    assert all(x['review_status']=='pending' for x in aa+ab)
    assert 'PRIVATE-SENTINEL' not in json.dumps(wa)
    assert 'original_path' not in json.dumps(wa)
    for path in [f"/demo/projects/{pb['id']}/answers",f"/demo/projects/{pb['id']}/export",
                 f"/demo/answers/{ab[0]['id']}/audit"]:
        assert client.get(path,headers=a).status_code==404
    assert client.patch(f"/demo/answers/{ab[0]['id']}",headers=a,json={'action':'approve'}).status_code==404
    assert client.post(f"/demo/answers/{ab[0]['id']}/restore",headers=a).status_code==404
    assert client.get('/private/knowledge-bases',headers={'X-Workspace-Token':a['Authorization'][7:]}).status_code==401
    assert client.get('/demo/workspace').status_code==401
    assert client.post('/demo/knowledge-bases',headers=a,json={'name':'x'}).status_code==404


def test_demo_review_and_approved_export_preserves_original_ai(client):
    headers,workspace,project,answers=login(client)
    url=f"/demo/projects/{project['id']}/export"
    assert client.get(url,headers=headers,params={'draft':False}).status_code==422
    first=answers[0]; original=first['result']['generated']['answer']
    edited='=HYPERLINK("unsafe")'
    assert client.patch(f"/demo/answers/{first['id']}",headers=headers,json={'action':'edit','answer':edited}).status_code==200
    for answer in answers:
        assert client.patch(f"/demo/answers/{answer['id']}",headers=headers,json={'action':'approve'}).status_code==200
    current=client.get(f"/demo/projects/{project['id']}/answers",headers=headers).json()
    assert current[0]['result']['generated']['answer']==original
    assert current[0]['human_answer']==edited
    data=client.get(url,headers=headers,params={'draft':False,'format':'csv'})
    assert data.status_code==200
    rows=list(csv.reader(io.StringIO(data.content.decode('utf-8-sig'))))
    assert len(rows)==4
    assert rows[1][first['question_data']['columns']['answer']].startswith("'=HYPERLINK")
    assert 'Human edited' in rows[1][first['question_data']['columns']['comments']]
    audit=client.get(f"/demo/answers/{first['id']}/audit",headers=headers).json()
    assert [a['event']['action'] for a in audit][-2:]==['edit','approve']
    full=next(p for p in workspace['projects'] if p['question_count']==60)
    for extension in ['xlsx','csv']:
        response=client.get(f"/demo/projects/{full['id']}/export",headers=headers,params={'format':extension})
        assert response.status_code==200 and len(response.content)>1000
    assert client.get(f"/demo/projects/{full['id']}/export",headers=headers,params={'draft':False}).status_code==422


def enable_fake_live(monkeypatch,workspace,headers):
    monkeypatch.setenv('DEMO_LIVE_ENABLED','true')
    monkeypatch.setenv('GROQ_API_KEY','fixture-not-a-live-key')
    monkeypatch.setenv('PINECONE_API_KEY','fixture-not-a-live-key')
    owner=demo.session_for(headers['Authorization'])['owner']
    kb=db.get(workspace['knowledge_base']['id'],owner,'kb')
    kb['index_status']='indexed'; db.put('kb',owner,kb,kb['id'])
    def fake(question,kb_id,chunks):
        return demo.remapped_result(demo.seed()['answers'][0]['result'],chunks)
    monkeypatch.setattr(batch,'run_question',fake)


def test_live_limits_and_regeneration_invalidate_decisions(client,monkeypatch):
    a,wa,pa,aa=login(client); b,wb,pb,ab=login(client); c,wc,pc,ac=login(client)
    enable_fake_live(monkeypatch,wa,a)
    answer=aa[0]
    client.patch(f"/demo/answers/{answer['id']}",headers=a,json={'action':'edit','answer':'Reviewed fixture'})
    client.patch(f"/demo/answers/{answer['id']}",headers=a,json={'action':'approve'})
    assert client.post(f"/demo/answers/{answer['id']}/generate",headers=a).status_code==200
    updated=client.get(f"/demo/projects/{pa['id']}/answers",headers=a).json()[0]
    assert updated['demo_origin']=='live_generated' and updated['review_status']=='pending'
    assert 'human_answer' not in updated and 'human_response_value' not in updated
    audit=client.get(f"/demo/answers/{answer['id']}/audit",headers=a).json()
    assert any(e['event']['action']=='before_demo_live_attempt' and e['event']['snapshot'].get('review_status')=='approved' for e in audit)
    assert client.post(f"/demo/answers/{answer['id']}/generate",headers=a).status_code==429
    enable_fake_live(monkeypatch,wb,b)
    assert client.post(f"/demo/answers/{ab[0]['id']}/generate",headers=b).status_code==200
    enable_fake_live(monkeypatch,wc,c)
    assert client.post(f"/demo/answers/{ac[0]['id']}/generate",headers=c).status_code==429
    assert client.post(f"/demo/answers/{ac[1]['id']}/generate",headers=a).status_code==404


def test_provider_outage_keeps_saved_example_and_restore_requires_new_approval(client,monkeypatch):
    headers,workspace,project,answers=login(client)
    enable_fake_live(monkeypatch,workspace,headers)
    def broken(*args): raise RuntimeError('Provider fixture unavailable')
    monkeypatch.setattr(batch,'run_question',broken)
    answer=answers[0]
    client.patch(f"/demo/answers/{answer['id']}",headers=headers,json={'action':'approve'})
    assert client.post(f"/demo/answers/{answer['id']}/generate",headers=headers).status_code==200
    failed=client.get(f"/demo/projects/{project['id']}/answers",headers=headers).json()[0]
    assert failed['status']=='error' and failed['result'] is None and failed['demo_saved_result']
    assert failed['review_status']=='pending' and failed['demo_origin']=='live_failed'
    assert client.patch(f"/demo/answers/{answer['id']}",headers=headers,json={'action':'approve'}).status_code==422
    restored=client.post(f"/demo/answers/{answer['id']}/restore",headers=headers)
    assert restored.status_code==200
    assert restored.json()['review_status']=='pending' and restored.json()['demo_origin']=='previously_generated'
    assert client.post(f"/demo/answers/{answer['id']}/generate",headers=headers).status_code==429


def test_expired_session_and_session_creation_limit(client,monkeypatch):
    headers,workspace,project,answers=login(client)
    digest=demo.session_for(headers['Authorization'])['token_hash']
    with db.connection() as connection:
        connection.execute('UPDATE demo_sessions SET expires=? WHERE token_hash=?',(time.time()-1,digest))
    assert client.get('/demo/workspace',headers=headers).status_code==401
    newer,_,_,_=login(client)
    assert client.get('/demo/workspace',headers=newer).status_code==200
    monkeypatch.setattr(demo,'MAX_ACTIVE_SESSIONS',1)
    assert client.post('/demo/sessions').status_code==429


def test_public_seed_and_frozen_pipeline_integrity():
    from evals.evaluate import configuration_hash
    assert configuration_hash()=='51aa800d688230212f9b0a34ad165193851a8c5a7a414da981a8b42acd253da2'
    data=json.dumps(demo.seed())
    for forbidden in ['required_facts','prohibited_claims','covered_fact_indices','86f2dea2b4894281b944ec76c84e269c','original_path','human_answer','reviewer_type']:
        assert forbidden not in data
    assert len(demo.seed()['answers'])==7


def test_provider_rate_limit_pauses_future_public_live_attempts(client,monkeypatch):
    from types import SimpleNamespace
    headers,workspace,project,answers=login(client)
    enable_fake_live(monkeypatch,workspace,headers)
    def limited(*args):
        root=RuntimeError('fixture rate limit')
        root.status_code=429
        root.body={'error':{'message':'tokens per minute: Limit 1000 Requested 1200'}}
        root.response=SimpleNamespace(headers={})
        raise RuntimeError('bounded fixture failure') from root
    monkeypatch.setattr(batch,'run_question',limited)
    assert client.post(f"/demo/answers/{answers[0]['id']}/generate",headers=headers).status_code==200
    other,second,_,second_answers=login(client)
    enable_fake_live(monkeypatch,second,other)
    assert client.get('/demo/workspace',headers=other).json()['live']['provider_paused'] is True
    assert client.post(f"/demo/answers/{second_answers[0]['id']}/generate",headers=other).status_code==429


def test_demo_login_client_omits_empty_bearer_header(monkeypatch):
    import httpx
    from hosting import demo_ui
    monkeypatch.setattr(demo_ui.st,'session_state',{})
    captured=[]
    def fake(method,url,**kwargs):
        captured.append(kwargs['headers'])
        return httpx.Response(200,json={'token':'fixture'},request=httpx.Request(method,url))
    monkeypatch.setattr(demo_ui.httpx,'request',fake)
    assert demo_ui.request('POST','/sessions').status_code==200
    assert 'Authorization' not in captured[0]
