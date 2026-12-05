import streamlit as st
import networkx as nx
import json, os
from datetime import date
from engine import Mesh
from storage import export, restore
from cloud_storage import CloudStore, CloudError, mutate
from semantic import search
from impact import impact, conflicts
from memorymesh_language import extract, evidence_weight, expand_query, WEIGHTS
st.set_page_config(page_title='MemoryMesh',page_icon='🧠',layout='wide')
if os.getenv('MEMORYMESH_LOCAL') == '1':
    st.session_state.path=os.path.join(os.path.dirname(__file__),'memory.db')
else:
    st.session_state.path=':memory:'
if 'mesh' not in st.session_state or st.session_state.get('mesh_path') != st.session_state.path:
    st.session_state.mesh=Mesh(st.session_state.path)
    st.session_state.mesh_path=st.session_state.path
# Browser credential is stored locally, never in a URL or shared cache.
cloud=None
if os.getenv('MEMORYMESH_LOCAL') != '1':
    try:
        config=st.secrets['memorymesh_cloud']
        cloud=CloudStore(config['url'],config['secret'])
    except (KeyError,FileNotFoundError,CloudError): pass
    if cloud:
        import streamlit.components.v1 as components
        identity=components.declare_component('memorymesh_identity',path=os.path.join(os.path.dirname(__file__),'browser_identity'))
        result=identity(adopt=st.session_state.get('browser_adopt'),key='browser_identity',default=None)
        if result is None:
            st.info('Opening your private memory workspace…'); st.stop()
        if result.get('error'):
            st.error('Browser storage is unavailable. Enable browser storage and reload.'); st.stop()
        key=result.get('key','')
        if st.session_state.get('browser_adopt') and key != st.session_state.browser_adopt:
            st.info('Restoring your workspace…'); st.stop()
        if st.session_state.get('cloud_key') != key:
            try:
                mesh,rev=cloud.open_browser(key)
                st.session_state.update(cloud_key=key,mesh=mesh,cloud_revision=rev,mesh_path=':memory:',path=':memory:')
            except ValueError as err:
                st.error(str(err)); st.button('Retry connection'); st.stop()
m=st.session_state.mesh
active_cloud='cloud_key' in st.session_state

def change(operation):
    if not active_cloud: return operation()
    def save():
        if cloud is None: raise CloudError('Cloud configuration unavailable.')
        st.session_state.cloud_revision=cloud.save(st.session_state.cloud_key,m,st.session_state.cloud_revision)
    return mutate(m,operation,save)

st.markdown("""<style>
 .block-container {max-width:1350px;padding-top:2.8rem;padding-bottom:3rem;}
[data-testid="stAppViewContainer"] {background:radial-gradient(ellipse at 90% 0%,#202047 0%,#0b1120 45%);}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#202044,#111a30);border-right:1px solid #41456c;}
[data-testid="stSidebar"] [role="radiogroup"] label {padding:10px 9px;border-radius:9px;}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#35345e;}
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {background:#39376b;border-left:3px solid #a5b4fc;}
[data-testid="stMetric"] {background:linear-gradient(135deg,#24264a,#17263a);border:1px solid #41476b;border-radius:16px;padding:20px;box-shadow:0 6px 18px #0003;}
[data-testid="stMetricValue"] {color:#c7d2fe;font-weight:700;}
.stButton button,.stDownloadButton button,[data-testid="stFormSubmitButton"] button {min-height:48px;border-radius:10px;font-weight:650;border:1px solid #6575a0;transition:background .15s,border-color .15s;}
button[kind="primary"] {background:linear-gradient(110deg,#5145cd,#405ac2);color:white;border-color:#818cf8;}
.stButton button:hover,.stDownloadButton button:hover,[data-testid="stFormSubmitButton"] button:hover {border-color:#a5b4fc;background:#373d70;color:white;}
button:focus-visible {outline:2px solid #a5b4fc;outline-offset:3px;}
[data-testid="stGraphVizChart"] {background:#111b30;border:1px solid #46577a;border-radius:16px;padding:12px;overflow:auto;}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius:16px;}
.mm-hero {background:linear-gradient(115deg,#312e81,#23365d 70%,#164e63);border:1px solid #6366a5;border-radius:20px;padding:28px;margin-bottom:18px;box-shadow:0 8px 24px #0003;}
.mm-hero h1 {font-size:2rem;line-height:1.2;margin:8px 0;color:#fff;}
.mm-hero p {color:#dbeafe;margin:8px 0 0;}
.mm-kicker {font-size:.78rem;letter-spacing:.13em;color:#c4b5fd;font-weight:700;}
.mm-section {border-left:4px solid #818cf8;background:linear-gradient(90deg,#24264a,#17233a);border-radius:8px;padding:12px 16px;margin:12px 0;color:#e0e7ff;font-weight:650;}
</style>""", unsafe_allow_html=True)
with st.sidebar:
    st.title('🧠 MemoryMesh')
    st.caption('Teach · Ask · Explore')
    page=st.radio('Workspace', ['Home','Teach MemoryMesh','Ask MemoryMesh','Memory Explorer','Insights & Audit','Settings & Backup','Technical Evaluation'], key='workspace_page', format_func=lambda p: {'Home':'⌂','Teach MemoryMesh':'✚','Ask MemoryMesh':'💬','Memory Explorer':'🔗','Insights & Audit':'📋','Settings & Backup':'⚙','Technical Evaluation':'📊'}[p]+'  '+p)
    st.caption('Local persistent storage' if os.getenv('MEMORYMESH_LOCAL')=='1' else ('Cloud memory enabled · automatic saving' if active_cloud else 'Temporary hosted session'))
    st.caption('SNH 2026 • AI-03')
headers={
'Home':('MEMORY INTELLIGENCE','Information changes. Your AI should remember why.','Teach new information, uncover contradictions and retrieve evidence-backed answers.'),
'Teach MemoryMesh':('01 / CAPTURE','Teach MemoryMesh','Turn dated claims into traceable memories.'),
'Ask MemoryMesh':('02 / RETRIEVE','Ask MemoryMesh','Find what was known, when it was valid and where it came from.'),
'Memory Explorer':('03 / CONNECT','Memory Explorer','Explore evidence relationships, contradictions and dependencies.'),
'Insights & Audit':('04 / UNDERSTAND','Insights & Audit','Trace decisions and inspect downstream effects.'),
'Settings & Backup':('05 / PROTECT','Settings & Backup','Manage portable evidence and workspace storage.'),
'Technical Evaluation':('06 / VALIDATE','Technical Evaluation','Compare reproducible synthetic scenarios against an append-only baseline.')}
kicker,heading,description=headers[page]
st.markdown(f'<div class="mm-hero"><div class="mm-kicker">{kicker}</div><h1>{heading}</h1><p>{description}</p></div>',unsafe_allow_html=True)
if page=='Home':
    st.write('When information changes, MemoryMesh remembers what was true, what is disputed, and what needs checking. Use it to track changing facts without silently overwriting history.')
    quick=st.columns(3)
    for col,label,target,description in zip(quick,['Add information','Ask a question','Explore changes'],['Teach MemoryMesh','Ask MemoryMesh','Memory Explorer'],['Save a dated claim and its source.','Get an answer backed by stored evidence.','See conflicts, history and dependencies.']):
        col.button({'Add information':'＋ Add information','Ask a question':'💬 Ask a question','Explore changes':'🔗 Explore changes'}[label],type='primary',on_click=lambda target=target: st.session_state.update(workspace_page=target),use_container_width=True)
        col.caption(description)
    if st.button('▶ Load synthetic demo'):
        if not m.facts():
            def load_demo():
                _,a=m.add('Server A','runtime','Python 3.10','production','2026-12-01','inventory',.8)
                _,b_id=m.add('Server A','package compatibility','legacy package','production','2026-12-01','test report',.8,[a])
                m.add('Server A','deployment readiness','approved','production','2026-12-01','release checklist',.8,[b_id])
                m.add('Server A','runtime','Python 3.12','production','2026-12-02','migration log',.95)
                m.add('Server A','runtime','Python 3.9','staging','2026-12-01','inventory',.9)
                m.add('Server A','runtime','Python 3.11','production','2026-12-02','unverified report',.6)
            try: change(load_demo)
            except ValueError as err: st.error(str(err))
        else: st.warning('Demo requires an empty session.')
    st.caption('For IT operations teams: track changing configurations and avoid acting on outdated deployment evidence.')
    st.info('Start with the synthetic demo in an empty workspace, then choose Ask MemoryMesh. Try What Python version does Server A use in production? Explore the graph and audit to see why conflicting evidence is not confirmed.')
    st.markdown('**Teach:** add a sentence and confirm its extracted fields.  \n**Ask:** find dated evidence and uncertainty warnings.  \n**Explore:** inspect history, sources and dependencies.')
    rows=m.facts()
    cols=st.columns(3)
    cols[0].metric('Stored memories',len(rows)); cols[1].metric('Disputed records',sum(r['status']=='conflict' for r in rows)); cols[2].metric('Need review',sum(r['status']=='review' for r in rows))
    st.subheader('Recent decisions')
    for event in reversed(m.events()[-5:]):
        with st.container(border=True):
            st.markdown('**'+event['action'].title()+'**')
            st.write(event['reason'])
if page=='Settings & Backup':
    st.warning('Use synthetic or non-sensitive data only. Guest sessions are temporary. Cloud workspaces use private recovery keys, not accounts. Backups are not encrypted.')
    st.info('Persistent local workspace' if os.getenv('MEMORYMESH_LOCAL')=='1' else ('Cloud workspace: changes are saved remotely. Keep your recovery key safe.' if active_cloud else 'Private session workspace. Download JSON backup to retain memories across restarts.'))
    if active_cloud:
        with st.expander('Optional workspace recovery'):
            st.caption('Keep this key private. It restores your workspace on another browser or device.')
            if st.checkbox('Show recovery key'): st.code(st.session_state.cloud_key)
            with st.form('recover_workspace'):
                recovery=st.text_input('Existing recovery key',type='password')
                recover=st.form_submit_button('Restore existing workspace')
            if recover:
                try:
                    restored,rev=cloud.load(recovery.strip())
                    restored.db.close()
                    st.session_state.browser_adopt=recovery.strip()
                    st.rerun()
                except ValueError as err: st.error(str(err))
            if st.button('Reload last saved cloud state'):
                try:
                    restored,rev=cloud.load(st.session_state.cloud_key)
                    st.session_state.update(mesh=restored,cloud_revision=rev)
                    st.rerun()
                except ValueError as err: st.error(str(err))
    st.subheader('01 · Create a backup')
    st.download_button('Download portable memory backup',export(m),'memory-backup.json',mime='application/json')
    st.subheader('02 · Restore a workspace')
    backup=st.file_uploader('Restore JSON backup (empty workspace only)',type=['json'])
    if st.button('Restore backup',disabled=backup is None):
        try: change(lambda: restore(m,backup.getvalue())); st.rerun()
        except (ValueError,TypeError) as err: st.error(str(err))
    st.subheader('03 · Export technical records')
    st.download_button('Export SQLite memory',m.db.serialize(),'memory.db')
    st.download_button('Export audit JSON',json.dumps(m.events(),indent=2),'audit.json')
rows=m.facts()
if page=='Teach MemoryMesh':
    st.caption('Use the sentence form below, or expand manual entry for unsupported sentences.')
    a=st.expander('Advanced: enter structured evidence')
else:
    a=None
if a is not None:
  with a:
    st.subheader('Register evidence')
    st.caption('Add a fact with its source, validity and dependencies.')
    with st.form('add'):
        entity=st.text_input('Entity'); predicate=st.text_input('Attribute'); value=st.text_input('Value'); context=st.text_input('Context','production'); source=st.text_input('Source'); start=st.date_input('Effective from'); confidence=st.slider('Evidence confidence (user supplied)',0.,1.,.8); deps=st.multiselect('Depends on fact IDs',[r['id'] for r in rows]); submitted=st.form_submit_button('Reconcile evidence')
    if submitted:
        try: st.success(str(change(lambda: m.add(entity,predicate,value,context,start.isoformat(),source,confidence,deps)))); st.rerun()
        except ValueError as e: st.error(str(e))
    st.dataframe(rows,use_container_width=True)
if page=='Ask MemoryMesh':
    from answers import answer, summarize
    st.caption('Ask about a stored entity and attribute. Answers are extracted from dated evidence, not generated by an LLM.')
    q=st.text_input('Your question',placeholder='What Python version does Server A use in production?')
    ctx=st.selectbox('Context (optional)', ['']+sorted({r['context'] for r in rows}),format_func=lambda x:x or 'Infer from question / all contexts')
    when=st.date_input('Valid on',date.today())
    if q.strip():
        state,groups=answer(m,q,ctx,when.isoformat())
        if state=='clarify': st.info('Please name a stored entity and attribute, and choose a consistent context. Use advanced search below if needed.')
        elif state=='missing': st.info('No eligible evidence for this question on the selected date.')
        for group in groups:
            from graph_view import display_status
            first=group[0]; status,claims=summarize(group)
            day=when.isoformat()
            history=sorted((r for r in rows if all(r[k].casefold()==first[k].casefold() for k in ('entity','predicate','context')) and r['start']<=day),key=lambda r:(r['start'],r['id']))
            with st.container(border=True):
                st.subheader(f"{first['entity']} — {first['predicate']} ({first['context']})")
                st.caption(f"Answer as of {day}")
                if status.startswith('Disputed'):
                    st.warning(status)
                    st.write('Competing stored claims: '+ ' versus '.join(c[0]['value'] for c in claims)+'. A single confirmed answer would be misleading.')
                    st.write('Next step: verify the competing claims with an authoritative source.')
                elif status.startswith('Needs review'):
                    st.warning(status)
                    st.write('Stored claim: '+claims[0][0]['value'])
                    st.write('Next step: inspect dependencies in Insights & Audit.')
                else:
                    st.success('Currently valid' if when==date.today() else 'Valid on selected date')
                    st.subheader(claims[0][0]['value'])
                    st.caption(status)
                if len(history)>1:
                    st.markdown('**Memory evolution**')
                    from temporal import project
                    projected={r['id']:r for r in project(rows,day)}
                    for r in history:
                        state_at_day=display_status(projected[r['id']],day)
                        labels={'historical':'Historically valid' if r['status']=='valid' else 'Historical record', 'valid':'Currently valid' if when==date.today() else 'Valid on selected date', 'conflict':'Disputed', 'review':'Needs review', 'rejected':'Rejected'}
                        icon={'historical':'⚪','valid':'🟢','conflict':'🔴','review':'🟠','rejected':'⚪'}.get(state_at_day,'')
                        st.write(f"{icon} {r['value']} — {labels.get(state_at_day,state_at_day.title())}")
                with st.expander('Supporting evidence and decision history'):
                    st.caption('Validity intervals use an exclusive end date. States reflect stored evidence, not independent verification.')
                    for r in history:
                        st.write(r['value'])
                        st.caption(f"Memory #{r['id']} | Source: {r['source']} | Evidence weight {r['confidence']:.2f}")
                        st.caption(f"Validity: {r['start']} to {r['end'] or 'open-ended'} | Dependencies: {r['depends']}")
                        for event in m.events():
                            if event['fact_id']==r['id']:
                                st.caption(f"{event['action'].title()}: {event['reason']}")
        with st.expander('Advanced similarity search (not confirmed answers)'):
            st.dataframe(search(m,q,ctx,when.isoformat()),use_container_width=True)
if page=='Memory Explorer':
    from graph_view import graph_dot, display_status
    st.markdown('<div class="mm-section">Relationship canvas</div>',unsafe_allow_html=True)
    graph_day=st.date_input('Graph validity date',date.today(),key='graph_day')
    st.caption('Choose a date and entity to see how claims relate. Arrows show support or chronological succession; dashed red lines show contradictions.')
    st.markdown('🟢 **Valid** · 🟠 **Needs review** · 🔴 **Disputed** · ⚪ **Historical / rejected** · 🔵 **Future**')
    if rows:
        options=['All memories']+sorted({r['entity'] for r in rows})
        entity_filter=st.selectbox('Focus entity',options)
        from temporal import project
        dated_rows=project(rows,graph_day.isoformat())
        visible=dated_rows if entity_filter=='All memories' else [r for r in dated_rows if r['entity']==entity_filter]
        direction=st.radio('Diagram layout',['Top to bottom','Left to right'],horizontal=True)
        st.graphviz_chart(graph_dot(visible,graph_day.isoformat(),direction='TB' if direction=='Top to bottom' else 'LR'),use_container_width=True)
        st.caption('Solid arrows: supports · Dotted arrows: next claim · Dashed red lines: contradicts. A next claim is not necessarily an accepted replacement.')
        st.subheader('Inspect evidence')
        selected=st.selectbox('Inspect memory',[r['id'] for r in visible],format_func=lambda i: next(f"#{r['id']} — {r['value']}" for r in visible if r['id']==i))
        fact=next(r for r in visible if r['id']==selected)
        x,y,z=st.columns(3)
        x.metric('Evidence weight',f"{fact['confidence']:.2f}")
        y.metric('State',display_status(fact,graph_day.isoformat()).title())
        z.metric('Dependencies',len(json.loads(fact['depends'])))
        st.write('Source:',fact['source'])
        st.write('Validity:',fact['start'],'→',fact['end'] or 'open-ended')
        st.dataframe([e for e in m.events() if e['fact_id']==selected],column_order=['id','action','reason'],use_container_width=True)
    else: st.info('Load the synthetic demo or register evidence to explore the graph.')
if page=='Insights & Audit':
    st.subheader('Decision audit and historical replay')
    events=m.events(); st.dataframe([{k:v for k,v in e.items() if k!='snapshot'} for e in events])
    if events:
        index=st.selectbox('Replay after event',[e['id'] for e in events]); st.dataframe(json.loads(next(e['snapshot'] for e in events if e['id']==index)))

if page=='Teach MemoryMesh':
    st.subheader('Extract evidence from text')
    st.caption('Local pattern-based NLP. Review every extracted field. Unsupported sentences are not guessed.')
    text=st.text_area('Evidence sentence', 'Server A migrated from Python 3.10 to Python 3.12 in production on December 2, 2026, according to deployment report')
    if st.button('Extract fields',type='primary'):
        try:
            st.session_state['draft']=extract(text)
            st.session_state.pop('last_intake', None)
        except ValueError as err:
            st.session_state.pop('draft',None); st.error(str(err))
    if 'draft' in st.session_state:
        draft=st.session_state['draft']
        if not draft['date_explicit']: st.info('Effective date was not stated. Confirm when this claim became valid; a date in the value is not the effective date.')
        if not draft['context'] or not draft['source']: st.caption('Fill missing context and source before saving (for example, education and university notice).')
        with st.form('nl_review'):
            ent=st.text_input('Entity',draft['entity']); pred=st.text_input('Attribute',draft['predicate']); val=st.text_input('Value',draft['value']); ctx2=st.text_input('Context (confirm)',draft['context']); src=st.text_input('Source (confirm)',draft['source']); dt=st.date_input('Effective date (confirm)',date.fromisoformat(draft['start'])); dated=st.checkbox('Effective date supported by evidence',draft['date_explicit']); kind=st.selectbox('Evidence category (self-reported)',list(WEIGHTS),index=2); deps2=st.multiselect('Dependency IDs',[r['id'] for r in rows]); confirmed=st.checkbox('I reviewed the extracted fields'); save=st.form_submit_button('Reconcile reviewed evidence',type='primary')
        if save:
            if not confirmed: st.warning('Review and confirm first.')
            else:
                try:
                    weight=evidence_weight(kind,bool(src.strip()),dated)
                    action,i=change(lambda: m.add(ent,pred,val,ctx2,dt.isoformat(),src,weight,deps2))
                    st.session_state['last_intake']={'action':action,'id':i,'weight':weight,'reason':m.events()[-1]['reason'],'value':val,'source':src}; st.session_state.pop('draft',None); st.rerun()
                except ValueError as err: st.error(str(err))
    if 'last_intake' in st.session_state:
        outcome=st.session_state['last_intake']
        if isinstance(outcome,dict):
            with st.container(border=True):
                st.subheader('Decision: '+{'coexist':'Keep evidence alongside existing records','modify':'Update matching evidence','replace':'Supersede earlier evidence','reject':'Reject weak evidence'}.get(outcome['action'],outcome['action']))
                st.write(outcome['value']); st.write(outcome['reason'])
                st.caption(f"Source: {outcome['source']} | Evidence weight: {outcome['weight']:.3f} | Memory #{outcome['id']}")
                st.write('Open Memory Explorer for history or Insights & Audit for affected memories.')
        else: st.info(outcome)

if page=='Insights & Audit':
    st.subheader('Dependency impact lab')
    st.caption('Read-only simulation: inspect potential downstream impact without changing stored evidence.')
    if rows:
        root=st.selectbox('Fact to inspect',[r['id'] for r in rows],format_func=lambda i: next(f"#{r['id']} — {r['entity']}: {r['value']}" for r in rows if r['id']==i))
        affected=impact(rows,root)
        st.metric('Potential downstream impact',len(affected))
        if affected: st.dataframe(affected,use_container_width=True)
        else: st.info('No downstream dependencies recorded.')
        st.subheader('Conflicting evidence at a date')
        day=st.date_input('Inspect validity on',date.today(),key='impact_date')
        pairs=conflicts(rows,day.isoformat())
        if pairs: st.dataframe(pairs,use_container_width=True)
        else: st.info('No overlapping contradictory values found for this date.')
        st.subheader('Evidence history')
        selected=next(r for r in rows if r['id']==root)
        st.dataframe([r for r in rows if all(r[k].casefold()==selected[k].casefold() for k in ('entity','predicate','context'))],use_container_width=True)
    else: st.info('Add evidence or load the synthetic demo first.')

if page=='Technical Evaluation':
    from benchmark import evaluate
    st.subheader('Reproducible evaluation')
    st.caption('Seven developer-authored synthetic scenarios. Baseline: append-only storage with attribute and context filtering, no temporal or conflict reasoning. Not a real-world accuracy estimate.')
    if st.button('Run evaluation',type='primary'):
        st.session_state['evaluation']=evaluate()
    if 'evaluation' in st.session_state:
        report=st.session_state['evaluation']
        x,y=st.columns(2)
        x.metric('MemoryMesh scenarios passed',f"{sum(r['memorymesh'] for r in report)}/{len(report)}")
        y.metric('Append-only scenarios passed',f"{sum(r['append_only'] for r in report)}/{len(report)}")
        st.markdown('**Scenario comparison — number passed**')
        st.progress(sum(r['memorymesh'] for r in report)/len(report),text='MemoryMesh')
        st.progress(sum(r['append_only'] for r in report)/len(report),text='Append-only baseline')
        st.dataframe(report,use_container_width=True)
        st.caption('Engine milliseconds measure insertion only, not retrieval or end-to-end latency; no speed comparison is claimed.')
        st.download_button('Export evaluation JSON',json.dumps(report,indent=2),'evaluation.json')
