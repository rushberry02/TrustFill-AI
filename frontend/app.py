"""Four-step Streamlit client; provider credentials never leave the API."""
import os
import secrets
import httpx
import streamlit as st
from dotenv import load_dotenv

load_dotenv()
st.set_page_config(page_title='TrustFill AI', page_icon='✓', layout='wide')
if os.getenv('REQUIRE_UI_LOGIN', 'false').lower() == 'true' or os.getenv('TRUSTFILL_GATEWAY_UI', 'false').lower() == 'true':
    from hosting.demo_ui import access_gate, render_demo, clear_login
    mode = access_gate()
    if mode == 'demo':
        render_demo()
        st.stop()
    if st.sidebar.button('Sign out of private workspace'):
        clear_login()
st.markdown('''<style>.stApp {background:#f7f9fc} h1,h2,h3 {color:#16324f}
.stButton>button[kind="primary"] {background:#176b77;border:0} </style>''', unsafe_allow_html=True)
st.title('TrustFill AI')
st.caption('Evidence-backed security questionnaire automation.')
st.write('Build a knowledge library, draft grounded responses, review the evidence, and export your questionnaire.')
API = os.getenv('API_URL', 'http://127.0.0.1:8000')
TOKEN = os.getenv('WORKSPACE_TOKEN', '')

def api(method, path, **kwargs):
    try:
        response = httpx.request(method, API+path, headers={'X-Workspace-Token': TOKEN}, timeout=300, **kwargs)
        response.raise_for_status()
        return response
    except httpx.HTTPStatusError as exc:
        try:
            message = exc.response.json().get('detail', 'Request failed.')
        except ValueError:
            message = 'Backend request failed. Check backend logs and configuration.'
        st.error(message)
    except httpx.RequestError:
        st.error('Cannot reach the API. Start FastAPI and check API_URL.')
    st.stop()

with st.sidebar:
    st.subheader('Workspace')
    if len(TOKEN) < 24:
        st.warning('Set WORKSPACE_TOKEN in your local .env (at least 24 random characters).')
        st.stop()
    st.caption('Private single-owner prototype. Every final answer needs human approval.')
    section = st.radio('Workflow', ['1 · Knowledge Base', '2 · Questionnaire', '3 · Review', '4 · Export'])
    if st.button('Refresh saved progress'):
        st.rerun()

kbs = api('GET', '/knowledge-bases').json()
if section.startswith('1'):
    st.header('Knowledge Base')
    name = st.text_input('Knowledge base name', 'MeridianCloud · fictional sample')
    if st.button('Create knowledge base', type='primary'):
        api('POST', '/knowledge-bases', json={'name': name})
        st.rerun()
if not kbs:
    st.info('Create a knowledge base, then load the fictional sample or upload your company policies.')
    st.stop()
kb = st.sidebar.selectbox('Knowledge base', kbs, format_func=lambda x: x['name'])
kid = kb['id']
if section.startswith('1'):
    if st.button('Load MeridianCloud sample documents'):
        api('POST', f'/knowledge-bases/{kid}/sample')
        st.success('Sample documents loaded. Index them before autofill.')
    files = st.file_uploader('Upload Markdown, TXT or text PDF (10 MB per file)', type=['md', 'txt', 'pdf'], accept_multiple_files=True)
    if files and st.button('Add documents'):
        for file in files:
            api('POST', f'/knowledge-bases/{kid}/documents', files={'file': (file.name, file.getvalue())})
        st.success('Documents saved.')
    if st.button('Index knowledge base in Pinecone', type='primary'):
        with st.spinner('Embedding and indexing documents…'):
            api('POST', f'/knowledge-bases/{kid}/index')
        st.success('Indexing request completed. Pinecone search can take a few seconds to reflect new vectors.')
    data = api('GET', f'/knowledge-bases/{kid}/documents').json()
    st.write('Index status:', data['index_status'])
    chunks = data['chunks']
    for filename in sorted({c['source_filename'] for c in chunks}):
        with st.expander(filename):
            for chunk in (c for c in chunks if c['source_filename'] == filename):
                st.markdown(f"**{chunk['section_title']}**")
                st.text(chunk['text'])
    st.stop()

if section.startswith('2'):
    st.header('Questionnaire')
    file = st.file_uploader('Upload an Excel or UTF-8 CSV questionnaire', type=['xlsx', 'csv'])
    if file and st.button('Import questionnaire'):
        api('POST', f'/questionnaires?kb_id={kid}', files={'file': (file.name, file.getvalue())})
        st.rerun()
    if st.button('Load sample 60-question workbook'):
        api('POST', f'/questionnaires/sample?kb_id={kid}')
        st.rerun()
projects = [p for p in api('GET', '/questionnaires').json() if p['kb_id'] == kid]
if not projects:
    st.info('Import a questionnaire in step 2.')
    st.stop()
project = st.selectbox('Saved questionnaire', projects, format_func=lambda p: f"{p['filename']} · {p['id'][:8]}")
pid = project['id']
status = api('GET', f'/questionnaires/{pid}/status').json()
answers = api('GET', f'/questionnaires/{pid}/answers').json()
total = len(answers)
approved = sum(a['review_status'] == 'approved' for a in answers)
finished = sum(a['status'] not in {'pending', 'processing'} for a in answers)
columns = st.columns(3)
columns[0].metric('Questions', total)
columns[1].metric('Approved', approved)
columns[2].metric('Unresolved', total-approved)
st.progress(finished/total if total else 0, text=f'{finished}/{total} processed · {"running" if status["running"] else "idle"}')

if section.startswith('2'):
    st.dataframe([{'ID': a['question_data']['question_id'], 'Category': a['question_data']['category'],
                   'Question': a['question_data']['question'], 'Response type': a['question_data']['response_type'],
                   'Status': a['status']} for a in answers], use_container_width=True)
    if st.button('Start / resume autofill', type='primary', disabled=status['running']):
        api('POST', f'/questionnaires/{pid}/process')
        st.rerun()
    st.caption('Sequential processing saves each result. Refresh to see progress; resume retries errors and interrupted questions.')
elif section.startswith('3'):
    st.header('Review responses')
    st.caption('Confidence is a heuristic, not a probability. Review all final answers, including high-confidence drafts.')
    cols = st.columns(3)
    category = cols[0].selectbox('Category', ['All'] + sorted({a['question_data']['category'] for a in answers}))
    state = cols[1].selectbox('Status', ['All', 'unresolved', 'needs_review', 'drafted', 'approved', 'rejected', 'error', 'pending'])
    level = cols[2].selectbox('Confidence', ['All', 'high', 'medium', 'low'])
    eligible = []
    for answer in answers:
        q, result = answer['question_data'], answer.get('result') or {}
        if category != 'All' and category != q['category']:
            continue
        if state == 'unresolved' and answer['review_status'] == 'approved':
            continue
        if state not in {'All', 'unresolved'} and state != answer['status']:
            continue
        if level != 'All' and result.get('confidence', {}).get('level') != level:
            continue
        eligible.append(answer)
    if not eligible:
        st.info('No questions match these filters.')
        st.stop()
    selected = st.selectbox('Question to review', eligible,
                            format_func=lambda a: f"{a['question_data']['question_id']} · {a['status']} · {a['question_data']['question']}")
    for answer in [selected]:
        q, result = answer['question_data'], answer.get('result') or {}
        aid = answer['id']
        with st.expander(f"{q['question_id']} · {answer['status']} · {q['question']}", expanded=True):
            st.write(q['question'])
            if answer.get('error'):
                st.error(answer['error'])
            if answer.get('stale'):
                st.warning('Supporting sources changed. Reindex and regenerate this answer before approval.')
            if result:
                generated = result['generated']
                confidence = result['confidence']
                st.write(f"{generated['answerability']} · {confidence['score']}/100 · {confidence['level']}")
                st.caption(confidence['explanation'])
                st.json(confidence['signals'], expanded=False)
                if generated.get('question_parts'):
                    st.table([{'Requested part': p['part'], 'Evidence': 'Supported' if p['supported'] else 'Missing'}
                              for p in generated['question_parts']])
                st.markdown('**Original AI draft**')
                st.write(generated['answer'])
                if generated['missing_information']:
                    st.warning('Missing information: ' + '; '.join(generated['missing_information']))
                if generated.get('warnings'):
                    st.warning('Warnings: ' + '; '.join(generated['warnings']))
                if result['issues']:
                    st.warning('; '.join(result['issues']))
                for citation in generated['citations']:
                    st.text(f"{citation['document_id']} §{citation['section_id']}: {citation['quote']}")
                with st.expander('Retrieved supporting evidence and verification'):
                    st.json({'evidence': result['evidence'], 'verification': result['verification']})
                edited = st.text_area('Reviewed answer', answer.get('human_answer', generated['answer']), key='text-'+aid)
                response_values = ['Yes', 'No', 'Partial', 'Not applicable', 'Insufficient evidence']
                current_value = answer.get('response_value')
                binary = q['response_type'].casefold().replace(' ', '') in {'yes/no', 'yes-no', 'yesorno', 'boolean'}
                selected_value = current_value
                if binary:
                    selected_value = st.selectbox('Response value for the original questionnaire', response_values,
                        index=response_values.index(current_value) if current_value in response_values else None, key='value-'+aid)
                if answer.get('human_edited'):
                    st.caption('Human edited; the changes are not AI verified.')
                buttons = st.columns(4)
                for column, label, action in zip(buttons, ['Save edit', 'Approve', 'Reject', 'Needs information'],
                                                 ['edit', 'approve', 'reject', 'needs_information']):
                    if column.button(label, key=action+aid, disabled=answer['status'] == 'processing'):
                        if action == 'approve' and (edited != answer.get('human_answer', generated['answer']) or selected_value != current_value):
                            api('PATCH', f'/answers/{aid}', json={'action': 'edit', 'answer': edited, 'response_value': selected_value})
                        api('PATCH', f'/answers/{aid}', json={'action': action, 'answer': edited if action == 'edit' else None,
                                                            'response_value': selected_value if action == 'edit' else None})
                        st.rerun()
            if st.button('Regenerate / retry', key='retry'+aid, disabled=status['running']):
                api('POST', f'/answers/{aid}/retry')
                st.rerun()
            if st.button('View audit trail', key='audit'+aid):
                st.json(api('GET', f'/answers/{aid}/audit').json())
else:
    st.header('Export questionnaire')
    unresolved = [a['question_data']['question_id'] for a in answers if a['review_status'] != 'approved']
    if unresolved:
        st.warning(f'{len(unresolved)} unresolved questions. Only a draft can be downloaded.')
        st.write(', '.join(unresolved))
    draft = st.checkbox('Download explicitly labelled draft', value=bool(unresolved), disabled=bool(unresolved))
    if st.button('Prepare download', disabled=status['running']):
        response = api('GET', f'/questionnaires/{pid}/export', params={'draft': str(draft).lower()})
        extension = os.path.splitext(project['filename'])[1]
        st.download_button('Download draft' if draft else 'Download approved questionnaire', response.content,
                           file_name=f'trustfill-{"draft" if draft else "approved"}{extension}')
