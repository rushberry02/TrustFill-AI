"""Public demonstration UI; anonymous tokens stay in Streamlit's server session."""
import os
import logging
import secrets
import httpx
import streamlit as st
import pandas as pd


def clear_login():
    for key in list(st.session_state): del st.session_state[key]
    st.rerun()


def request(method,path,**kwargs):
    root=os.getenv('TRUSTFILL_API_ROOT','http://127.0.0.1:8000')
    token=st.session_state.get('demo_token','')
    headers={'Authorization':'Bearer '+token} if token else {}
    try:
        response=httpx.request(method,root+'/demo'+path,headers=headers,timeout=45,**kwargs)
        response.raise_for_status()
        return response
    except httpx.HTTPStatusError as exc:
        try: message=exc.response.json().get('detail','The request could not be completed.')
        except ValueError: message='The demo service is temporarily unavailable.'
        st.error(message)
    except httpx.RequestError as exc:
        logging.getLogger(__name__).warning('Demo gateway request failed: %s',type(exc).__name__)
        st.error('The demo service is starting or temporarily unavailable. Please try again shortly.')
    return None


def access_gate():
    mode=st.session_state.get('workspace_mode')
    if mode=='private' and st.session_state.get('authenticated'): return mode
    if mode=='demo' and st.session_state.get('demo_token'): return mode
    with st.container(key='trustfill-landing'):
        st.markdown('''<style>
.st-key-trustfill-landing {max-width:1100px;margin:0 auto;padding:32px 36px;background:#f7f9fc;
color:#16324f;border:1px solid #dde6ec;border-radius:16px;font-family:Inter,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
.st-key-trustfill-landing .tf-brand {display:flex;align-items:center;gap:12px;margin-bottom:38px}
.st-key-trustfill-landing .tf-icon {width:44px;height:44px;flex:none;color:#176b77}
.st-key-trustfill-landing .tf-name {font-size:1.4rem;font-weight:750;line-height:1.2;letter-spacing:-.025em}
.st-key-trustfill-landing .tf-subtitle {color:#526578;font-size:.82rem;margin-top:4px}
.st-key-trustfill-landing h1.tf-headline {color:#16324f;font-size:clamp(2.15rem,4.5vw,3.55rem);font-weight:750;
line-height:1.12;letter-spacing:-.045em;max-width:800px;padding:0;margin:0 0 18px}
.st-key-trustfill-landing .tf-description {color:#526578;font-size:1.06rem;line-height:1.65;max-width:690px;margin:0 0 16px}
.st-key-trustfill-landing .tf-cta-note {color:#526578;font-size:.85rem;margin:0 0 8px}
.st-key-trustfill-landing .stButton>button {min-height:48px;min-width:190px;max-width:240px;width:100%;background:#176b77;color:#fff;
border:1px solid #176b77;border-radius:8px;font-weight:650}
.st-key-trustfill-landing .stButton>button:hover {background:#115963;border-color:#115963;color:#fff}
.st-key-trustfill-landing .stButton>button:focus-visible {outline:3px solid #8ec9ce;outline-offset:3px}
.st-key-trustfill-landing .tf-demo-note {border-left:3px solid #176b77;background:#eaf2f4;padding:12px 16px;
margin:12px 0 28px;color:#36536a;font-size:.85rem;line-height:1.55;border-radius:0 6px 6px 0}
.st-key-trustfill-landing .tf-demo-note strong {color:#16324f}
.st-key-trustfill-landing .tf-features {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin:0 0 28px}
.st-key-trustfill-landing .tf-card {background:#fff;border:1px solid #dde6ec;border-radius:10px;padding:20px}
.st-key-trustfill-landing .tf-card h2 {color:#16324f;font-size:1rem;font-weight:700;line-height:1.35;margin:0 0 9px;padding:0}
.st-key-trustfill-landing .tf-card p {color:#526578;font-size:.88rem;line-height:1.6;margin:0}
.st-key-trustfill-landing .tf-section-label {color:#526578;font-size:.74rem;font-weight:650;letter-spacing:.075em;
text-transform:uppercase;margin:0 0 12px}
.st-key-trustfill-landing .tf-flow {display:flex;flex-wrap:wrap;gap:14px;list-style:none;padding:0;margin:0 0 28px;
color:#16324f;font-size:.96rem;font-weight:600}
.st-key-trustfill-landing .tf-flow li {display:flex;align-items:center;gap:14px;padding:0;margin:0}
.st-key-trustfill-landing .tf-flow li+li::before {content:"\\2192";color:#176b77;font-weight:400}
.st-key-trustfill-landing .tf-stats {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border-top:1px solid #dde6ec;
border-bottom:1px solid #dde6ec;padding:20px 0;margin-bottom:20px;gap:12px}
.st-key-trustfill-landing .tf-stat strong {display:block;color:#16324f;font-size:1.65rem;line-height:1.2;letter-spacing:-.03em}
.st-key-trustfill-landing .tf-stat span {display:block;color:#526578;font-size:.82rem;margin-top:5px}
.st-key-trustfill-landing .tf-footer {color:#526578;font-size:.77rem;line-height:1.6;margin:0}
.st-key-trustfill-landing [data-testid="stExpander"] {background:#fff;color:#16324f}
@media(max-width:700px) {
 .st-key-trustfill-landing {padding:24px 20px;border-radius:12px}
 .st-key-trustfill-landing .tf-brand {margin-bottom:28px;gap:10px}
 .st-key-trustfill-landing .tf-name {font-size:1.25rem}
 .st-key-trustfill-landing .tf-subtitle {font-size:.74rem}
 .st-key-trustfill-landing .tf-description {font-size:.96rem}
 .st-key-trustfill-landing .tf-features {grid-template-columns:1fr;gap:10px;margin-bottom:24px}
 .st-key-trustfill-landing .tf-card {padding:16px 18px}
 .st-key-trustfill-landing .tf-flow,.st-key-trustfill-landing .tf-flow li {gap:7px;font-size:.76rem}
 .st-key-trustfill-landing .tf-stat strong {font-size:1.4rem}
 .st-key-trustfill-landing .tf-stat span {font-size:.72rem}
 .st-key-trustfill-landing .stButton>button {width:100%;max-width:none}
}
</style>
<div class="tf-brand">
<svg class="tf-icon" viewBox="0 0 40 44" fill="none" aria-hidden="true" focusable="false">
<path d="M20 3L35 9V21C35 30 29 36 20 41C11 36 5 30 5 21V9L20 3Z" stroke="currentColor" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M12 21L18 27L28 16" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
<div><div class="tf-name">TrustFill AI</div><div class="tf-subtitle">Enterprise Questionnaire Intelligence</div></div>
</div>
<h1 class="tf-headline">Security questionnaires, simplified.</h1>
<p class="tf-description">Turn company policies into evidence-grounded drafts for RFPs and security questionnaires.
Inspect citations, review every answer, and export to Excel or CSV.</p>
<p class="tf-cta-note">Explore the synthetic MeridianCloud workspace. No account required.</p>
''',unsafe_allow_html=True)
        if st.button('Demo Login',type='primary',use_container_width=True):
            response=request('POST','/sessions')
            if response is not None:
                st.session_state['demo_token']=response.json()['token']
                st.session_state['workspace_mode']='demo'
                st.rerun()
        live_enabled=os.getenv('DEMO_LIVE_ENABLED','false').lower()=='true'
        live_message=('Live generation is currently disabled.' if not live_enabled else
                      'Live generation is limited and depends on provider availability.')
        st.markdown('''<div class="tf-demo-note"><strong>Prepared-answer demo.</strong> This hosted demo uses previously generated answers from fictional MeridianCloud policies. '''+live_message+''' Your edits and approvals are isolated from other reviewers.</div>
<div class="tf-features">
<section class="tf-card"><h2>Evidence-grounded AI</h2><p>Trace draft answers to policy sections and source quotations, with confidence signals and missing information visible.</p></section>
<section class="tf-card"><h2>Human oversight</h2><p>Inspect citations, edit responses and explicitly approve answers. Every final decision stays with the reviewer.</p></section>
<section class="tf-card"><h2>Seamless export</h2><p>Download Excel or CSV questionnaires, with clearly labelled drafts and approval-gated final exports.</p></section>
</div>
<p class="tf-section-label">From policy to reviewed response</p>
<ol class="tf-flow" aria-label="Questionnaire workflow"><li>Upload</li><li>Retrieve</li><li>Draft</li><li>Review</li><li>Export</li></ol>
<div class="tf-stats" aria-label="Project statistics">
<div class="tf-stat"><strong>60</strong><span>sample questions</span></div>
<div class="tf-stat"><strong>12</strong><span>policy documents</span></div>
<div class="tf-stat"><strong>50</strong><span>passing tests</span></div>
</div>
<p class="tf-footer">Human-supervised enterprise AI prototype. Prepared examples were checked by the implementation assistant, not an independent human evaluator. Source quotations and confidence scores do not guarantee correctness. No answer is automatically approved.</p>
''',unsafe_allow_html=True)
        password=os.getenv('UI_ACCESS_PASSWORD','')
        if len(password)>=24:
            with st.expander('Private workspace sign-in'):
                with st.form('private-sign-in'):
                    entered=st.text_input('Workspace password',type='password')
                    submit=st.form_submit_button('Sign in to private workspace')
                if submit:
                    if secrets.compare_digest(entered,password):
                        st.session_state.update(authenticated=True,workspace_mode='private'); st.rerun()
                    else: st.error('Incorrect workspace password.')
    st.stop()


def show_result(result):
    generated=result['generated']; confidence=result['confidence']
    st.markdown('#### Answer')
    st.write(generated['answer'])
    cols=st.columns(3)
    cols[0].metric('Evidence status',generated['answerability'].replace('_',' '))
    cols[1].metric('Confidence',f"{confidence['score']}/100")
    cols[2].metric('Review route','Needs attention' if confidence['needs_review'] else 'Standard review')
    st.caption('Confidence is an uncalibrated heuristic, not a probability. Even high-confidence answers need review.')
    if generated.get('missing_information'): st.warning('Missing information: '+'; '.join(generated['missing_information']))
    if generated.get('warnings'): st.info('Model cautions: '+'; '.join(generated['warnings']))
    if result.get('issues'): st.warning('Validation notices: '+'; '.join(result['issues']))
    st.markdown('#### Source citations')
    if not generated['citations']: st.info('No supporting citation was supplied. Insufficient evidence must not be turned into a documented No.')
    labels={c['chunk_id']:f'E{i}' for i,c in enumerate(result['evidence'],1)}
    for citation in generated['citations']:
        with st.expander(f"{labels.get(citation['chunk_id'],'Source')} | {citation['document_id']} section {citation['section_id']}",expanded=True):
            st.text(citation['quote'])
    with st.expander('Confidence signals and retrieved passages'):
        st.json({'signals':confidence['signals'],'verification':result['verification'],'evidence':result['evidence']})


DEMO_STEPS=['1 | Knowledge Base','2 | Questionnaire','3 | Generate','4 | Review','5 | Export']


def navigate_demo(index):
    """Button callback: change the visible stage, never the underlying answers."""
    st.session_state['demo-workflow']=DEMO_STEPS[index]


def answer_status_label(answer):
    if answer['status']=='processing': return 'Generating'
    if answer['status']=='error': return 'Generation failed'
    if answer['status']=='pending' or not answer.get('result'): return 'Not generated'
    if answer['review_status']=='approved': return 'Approved'
    if answer['result']['generated']['answerability']=='insufficient_evidence': return 'Insufficient evidence'
    if answer['status']=='needs_review': return 'Needs review'
    return 'Ready for review'


def status_cell_style(label):
    colors={'Approved':('#d9f0e5','#145c3c'),'Ready for review':('#dff0f1','#13545f'),
            'Needs review':('#fff0cd','#704500'),'Insufficient evidence':('#e8e8f7','#4a3e7c'),
            'Generating':('#dce9fa','#214a80'),'Generation failed':('#fbe2e5','#8e263a'),
            'Not generated':('#e7ebf0','#445165')}
    background,foreground=colors[label]
    return f'background-color:{background};color:{foreground};font-weight:600'


def render_demo():
    with st.sidebar:
        st.header('Reviewer demo')
        st.caption('Synthetic data | isolated two-hour session | temporary storage')
        step=st.radio('Workflow',DEMO_STEPS,index=3,key='demo-workflow')
        if st.button('Refresh saved progress'): st.rerun()
        if st.button('Leave demo'): clear_login()
    response=request('GET','/workspace')
    if response is None:
        if st.button('Return to Demo Login'): clear_login()
        st.stop()
    workspace=response.json()
    st.markdown('''<style>
.tf-dashboard-brand {display:flex;align-items:center;gap:12px;margin:8px 0 14px;
font-family:Inter,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:inherit}
.tf-dashboard-icon {width:36px;height:40px;flex:none;color:#176b77}
h1.tf-dashboard-name {font-size:1.4rem;font-weight:750;letter-spacing:-.025em;line-height:1.2;color:inherit;padding:0;margin:0}
.tf-dashboard-subtitle {font-size:.8rem;opacity:.75;margin-top:4px}
main:has(.tf-dashboard-brand) .stButton>button[kind="primary"] {background:#176b77;border-color:#176b77;color:#fff}
main:has(.tf-dashboard-brand) .stButton>button[kind="primary"]:hover {background:#115963;border-color:#115963;color:#fff}
.st-key-demo-overview [data-testid="stHorizontalBlock"] {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}
.st-key-demo-overview [data-testid="stColumn"] {width:100%;min-width:0}
.st-key-demo-overview [data-testid="stMetric"] {border:1px solid color-mix(in srgb,currentColor 15%,transparent);
background:color-mix(in srgb,currentColor 3%,transparent);border-radius:10px;padding:12px 16px}
.st-key-demo-overview [data-testid="stMetricValue"] {font-size:1.8rem}
@media(max-width:600px) {
 .st-key-demo-overview [data-testid="stHorizontalBlock"] {grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
 .st-key-demo-overview [data-testid="stMetricValue"] {font-size:1.55rem}
 .tf-dashboard-subtitle {font-size:.73rem}
}
</style>
<div class="tf-dashboard-brand">
<svg class="tf-dashboard-icon" viewBox="0 0 40 44" fill="none" aria-hidden="true" focusable="false">
<path d="M20 3L35 9V21C35 30 29 36 20 41C11 36 5 30 5 21V9L20 3Z" stroke="currentColor" stroke-width="2.5" stroke-linejoin="round"/>
<path d="M12 21L18 27L28 16" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>
</svg><div><h1 class="tf-dashboard-name">TrustFill AI</h1>
<div class="tf-dashboard-subtitle">Enterprise Questionnaire Intelligence</div></div></div>
''',unsafe_allow_html=True)
    st.caption('MeridianCloud synthetic reviewer workspace. Your edits and approvals stay in your session.')
    project=st.selectbox('Questionnaire',workspace['projects'],
        format_func=lambda p:'Quick Demo \u2014 3 Questions' if p['question_count']==3 else 'Full Security Questionnaire \u2014 60 Questions',key='demo-project')
    st.caption('Seven curated workbook examples are preloaded; the quick demo contains three of them. The separate 50/60 offline evaluation is not loaded into this workspace.')
    pid=project['id']; response=request('GET',f'/projects/{pid}/answers')
    if response is None: st.stop()
    answers=response.json(); running=any(a['status']=='processing' for a in answers)
    saved=sum(bool(a.get('result')) and a['status'] not in {'pending','processing','error'} for a in answers)
    failed=sum(a['status']=='error' for a in answers); approved=sum(a['review_status']=='approved' for a in answers)
    with st.container(key='demo-overview'):
        cols=st.columns(4)
        for column,label,value in zip(cols,['Questions','Saved drafts','Failed attempts','Approved'],[len(answers),saved,failed,approved]): column.metric(label,value)
    if running: st.info('A controlled live attempt is running. Refresh saved progress to see its result; free-provider pacing can take several minutes.')
    if step.startswith('1'):
        st.header('Preloaded knowledge base')
        st.write('Twelve original fictional MeridianCloud policy documents. The demo does not accept arbitrary public uploads.')
        st.button('Continue to Questionnaire',type='primary',on_click=navigate_demo,args=(1,),use_container_width=True)
        chunks=workspace['knowledge_base']['chunks']
        for name in sorted({c['source_filename'] for c in chunks}):
            with st.expander(name):
                for c in chunks:
                    if c['source_filename']==name:
                        st.markdown('**'+c['section_title']+'**'); st.text(c['text'])
    elif step.startswith('2'):
        st.header('Questionnaire overview')
        st.write('Review three prepared examples in the quick demo, or explore seven curated examples in the full workbook. Other workbook questions have no prepared draft.')
        st.button('Start Reviewing Answers',type='primary',on_click=navigate_demo,args=(3,),use_container_width=True)
        st.caption('Inspect the evidence, save any edits, then explicitly approve each answer.')
        origins={'previously_generated':'Prepared AI example','live_generated':'New live answer',
                 'live_failed':'Live attempt failed','not_generated':'Not generated'}
        rows=pd.DataFrame([{'ID':a['question_data']['question_id'],'Status':answer_status_label(a),
                            'Question':a['question_data']['question'],
                            'Source':origins.get(a['demo_origin'],'Not generated')} for a in answers])
        st.dataframe(rows.style.map(status_cell_style,subset=['Status']),use_container_width=True,hide_index=True,
            column_config={'Status':st.column_config.TextColumn(width='medium'),
                           'Question':st.column_config.TextColumn(width='large')})
        st.button('View Generation Availability',on_click=navigate_demo,args=(2,),use_container_width=True)
    elif step.startswith('3'):
        info=workspace['live']
        if not info['enabled']:
            st.header('Prepared AI answers are available')
            st.info('Live generation is currently disabled. Provider rate limits prevent a reliable live demonstration.')
            st.write('Continue with the previously generated examples: three in Quick Demo, or seven in the full workbook. Inspect citations, edit responses and approve answers before export.')
            st.caption('These are curated saved AI drafts, not newly generated answers or the separate 50/60 offline evaluation results.')
        else:
            st.header('Controlled live generation')
            st.write(info['limits'])
            st.info('Saved examples, review and exports work even when live generation is disabled or provider capacity is unavailable.')
            if not info['allowed']:
                if info['provider_paused']: st.warning('A provider limit was encountered. Live demo is paused; restore/use saved examples.')
                elif info['session_attempt_used']: st.caption('This session has already used its one live attempt.')
                elif not info['enabled'] or not info['configured']: st.caption('Live generation is not enabled on this instance.')
                else: st.caption('The daily demo allowance has been used.')
            candidates=[a for a in answers if a.get('demo_live_allowed')]
            chosen=st.selectbox('Prepared question for the live attempt',candidates,format_func=lambda a:a['question_data']['question_id']+' | '+a['question_data']['question'])
            st.caption('This re-runs the unchanged answering pipeline. Earlier edits and approvals are invalidated and retained in the audit history. Failed attempts count toward the limit.')
            if st.button('Generate one answer live',type='primary',disabled=not info['allowed'] or running):
                if request('POST',f"/answers/{chosen['id']}/generate") is not None: st.success('Live attempt scheduled. Use Refresh saved progress.'); st.rerun()
        st.button('Continue to Review Answers',type='primary' if not info['enabled'] else 'secondary',
                  on_click=navigate_demo,args=(3,),use_container_width=True)
        st.button('Back to Questionnaire',on_click=navigate_demo,args=(1,),use_container_width=True)
    elif step.startswith('4'):
        st.header('Review evidence and make a decision')
        st.caption('Save edits and approve answers before exporting. Unapproved questionnaires can be downloaded as labelled drafts.')
        st.button('Continue to Export',on_click=navigate_demo,args=(4,),use_container_width=True)
        state=st.selectbox('Filter',['Prepared or generated','All questions','Low-confidence / incomplete','Needs review','Approved','Failed','Not generated'])
        visible=[a for a in answers if state=='All questions' or
                 (state=='Prepared or generated' and (a.get('result') or a['status']=='error')) or
                 (state=='Low-confidence / incomplete' and (a.get('result') or {}).get('confidence',{}).get('needs_review')) or
                 (state=='Needs review' and a['review_status']!='approved' and a.get('result')) or
                 (state=='Approved' and a['review_status']=='approved') or
                 (state=='Failed' and a['status']=='error') or (state=='Not generated' and a['status']=='pending')]
        if not visible: st.info('No questions match this filter.'); st.stop()
        answer=st.selectbox('Question to review',visible,format_func=lambda a:a['question_data']['question_id']+' | '+a['question_data']['question'])
        aid=answer['id']; st.subheader(answer['question_data']['question'])
        origin=answer['demo_origin']
        if origin=='previously_generated':
            st.info('Previously generated sample | quotations checked | implementation-assistant reviewed | not independent human validation. Your approval is still required.')
        elif origin=='live_generated': st.success('New live-generated answer in this reviewer session. It has not received the earlier sample review.')
        elif origin=='live_failed': st.error('The live attempt failed. This is a processing error, not an evidence abstention.')
        else: st.info('This question has no prepared answer. Use a prepared example for immediate review.')
        result=answer.get('result')
        if answer.get('error'): st.error('Provider processing failed. Saved examples can still be restored and reviewed.')
        if result: show_result(result)
        elif answer.get('demo_saved_result'):
            with st.expander('Previous saved example | reference only'): show_result(answer['demo_saved_result'])
        if answer.get('demo_saved_result') and origin!='previously_generated':
            if st.button('Restore saved example',disabled=answer['status']=='processing'):
                if request('POST',f'/answers/{aid}/restore') is not None: st.rerun()
        if result and answer['status'] not in {'pending','processing','error'}:
            edited=st.text_area('Reviewed answer',answer.get('human_answer',result['generated']['answer']),key='demo-text-'+aid,height=150)
            value=answer.get('response_value'); binary=answer['question_data']['response_type'].casefold().replace(' ','') in {'yes/no','yes-no','yesorno','boolean'}
            if binary:
                values=['Yes','No','Partial','Not applicable','Insufficient evidence']
                value=st.selectbox('Categorical response',values,index=values.index(value) if value in values else None,key='demo-value-'+aid)
            if answer.get('human_edited'): st.caption('Reviewer edited. Changes are not AI verified; the original AI draft remains above and in audit.')
            cols=st.columns(2)
            for column,label,action in [(cols[0],'Save edit','edit'),(cols[1],'Approve answer','approve')]:
                if column.button(label,key='demo-'+action+aid):
                    if action=='edit' or edited!=answer.get('human_answer',result['generated']['answer']) or value!=answer.get('response_value'):
                        response=request('PATCH',f'/answers/{aid}',json={'action':'edit','answer':edited,'response_value':value})
                        if response is None: st.stop()
                    if action=='approve' and request('PATCH',f'/answers/{aid}',json={'action':'approve'}) is None: st.stop()
                    st.rerun()
        if st.button('View audit history',key='demo-audit'+aid):
            response=request('GET',f'/answers/{aid}/audit')
            if response is not None: st.json(response.json())
    else:
        st.header('Export your questionnaire')
        unresolved=len(answers)-approved
        if unresolved: st.warning(f'{unresolved} answers are not approved. Only a clearly labelled draft can be exported.')
        else: st.success('All answers in this selected questionnaire were explicitly approved in your session.')
        if project['question_count']==3: st.caption('This is the three-question derived quick-review CSV, not a completed 60-question submission.')
        formats=['csv'] if project['question_count']==3 else ['xlsx','csv']
        extension=st.selectbox('Download format',formats)
        draft=st.checkbox('Download labelled draft',value=bool(unresolved),disabled=bool(unresolved))
        if st.button('Prepare download',type='primary',disabled=running):
            response=request('GET',f'/projects/{pid}/export',params={'draft':str(draft).lower(),'format':extension})
            if response is not None: st.download_button('Download draft' if draft else 'Download approved selection',response.content,file_name=f'trustfill-demo-{"draft" if draft else "approved"}.{extension}')
        st.caption('Session storage is temporary and expires. Download your work before leaving. Drafts are not final approved submissions.')
        st.button('Back to Review Answers',on_click=navigate_demo,args=(3,),use_container_width=True)
