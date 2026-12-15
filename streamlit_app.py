"""Hosted entry point: password-free isolated demo plus optional private sign-in."""
import atexit
import os
import runpy
import secrets
import subprocess
import sys
import time
from pathlib import Path
import httpx
import streamlit as st
from dotenv import load_dotenv
from streamlit.errors import StreamlitSecretNotFoundError

ROOT=Path(__file__).resolve().parent
load_dotenv(ROOT/'.env')
try: hosting_secrets=st.secrets.to_dict()
except StreamlitSecretNotFoundError: hosting_secrets={}
for name in ['GROQ_API_KEY','GROQ_MODEL','GROQ_VERIFY_MODEL','PINECONE_API_KEY','PINECONE_INDEX',
             'WORKSPACE_TOKEN','UI_ACCESS_PASSWORD','DEMO_LIVE_ENABLED','DATA_DIR']:
    if name in hosting_secrets: os.environ[name]=str(hosting_secrets[name])
if not os.getenv('WORKSPACE_TOKEN'): os.environ['WORKSPACE_TOKEN']=secrets.token_urlsafe(32)
os.environ['REQUIRE_UI_LOGIN']='true'
os.environ['TRUSTFILL_GATEWAY_UI']='true'
port=int(os.getenv('TRUSTFILL_API_PORT','8000'))
root_url=f'http://127.0.0.1:{port}'
os.environ['TRUSTFILL_API_ROOT']=root_url
os.environ['API_URL']=root_url+'/private'

@st.cache_resource
def start_backend():
    try:
        existing=httpx.get(root_url+'/health',timeout=1)
        if existing.is_success:
            if existing.json().get('service')=='trustfill-reviewer-gateway': return None
            raise RuntimeError('The internal API port is occupied by another application. Choose a different TRUSTFILL_API_PORT for local testing.')
    except httpx.RequestError: pass
    process=subprocess.Popen([sys.executable,'-m','uvicorn','hosting.api:api','--host','127.0.0.1','--port',str(port)],cwd=str(ROOT))
    for _ in range(30):
        if process.poll() is not None: raise RuntimeError('Backend did not start. Check hosting logs.')
        try:
            response=httpx.get(root_url+'/health',timeout=1)
            if response.is_success and response.json().get('service')=='trustfill-reviewer-gateway':
                atexit.register(process.terminate); return process
        except httpx.RequestError: pass
        time.sleep(1)
    process.terminate(); raise RuntimeError('Backend startup timed out. Please retry shortly.')

try: start_backend()
except RuntimeError as exc:
    st.error(str(exc)); st.stop()
runpy.run_path(str(ROOT/'frontend/app.py'),run_name='__main__')
