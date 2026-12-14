"""Both CLIs' trajectories as one list of steps per task: {i, reason, out, inp, model_s, calls:[{name,arg,out,dur,kind}], text}."""
import json,glob,os,re,datetime as dt
H=os.path.dirname(os.path.abspath(__file__))
TEST=re.compile(r'pytest|unittest|tox\b|runtests|bin/test|manage\.py test|nox\b')
WRITE=re.compile(r"sed -i|apply_patch|write_text|cat\s*>|tee |open\([^)]*['\"][wa]['\"]|git (checkout|stash|restore|apply)|perl -p?i")
LINT=re.compile(r'\b(ruff|flake8|mypy|black|pre-commit|git diff|git status|git log|pyright|isort)\b')
def kind(name,arg):
    n=name.lower()
    if n in('edit','write','multi_edit','apply_patch','multiedit'): 
        return 'edit_test' if re.search(r'(^|[/"\\ ])(tests?/|test_|conftest)|_test\.py',arg[:400]) else 'edit_src'
    if n in('read','grep','glob','ls','view','view_image'): return 'look'
    if TEST.search(arg): return 'test'
    if WRITE.search(arg):
        return 'edit_test' if re.search(r'tests?/|test_',arg) and not re.search(r'src/',arg) else 'edit_src' if re.search(r'apply_patch|sed -i|write_text|perl',arg) else 'script'
    if LINT.search(arg): return 'lint_git'
    if re.search(r'\bpython[0-9.]*\b',arg): return 'script'
    if re.search(r'\b(cat|sed -n|grep|rg|ls|find|head|nl|wc)\b',arg): return 'look'
    return 'other'
def karox(root):
    T={}
    for p in glob.glob(root+'/trial-*-karox6/jobs/*/*/result.json'):
        r=json.load(open(p,encoding='utf8'));t=r['task_name'].split('/')[-1]
        f=os.path.dirname(p)+'/agent/karox6.jsonl';steps=[];cur=None;byid={}
        for l in open(f,encoding='utf8'):
            try:e=json.loads(l)
            except ValueError: continue
            y=e.get('type')
            if y=='usage':
                u=e['usage'];cur=dict(i=e['step'],reason=u['reasoning_tokens'],out=u['output_tokens'],inp=u['input_tokens'],cached=u['cached_tokens'],model_s=e['total_s'] or 0,calls=[],text='');steps.append(cur)
            elif y=='assistant_message' and cur:
                cur['text']=e.get('text') or ''
            elif y=='tool_finished' and cur:
                c=byid.get(e['call_id']);a=c or ''
                cur['calls'].append(dict(name=e['name'],arg=a,out=e.get('output') or '',dur=(e.get('duration_ms') or 0)/1e3,kind=kind(e['name'],a),err=e.get('is_error')))
            elif y=='tool_started': byid[e['call_id']]=e.get('arguments') or ''
        T[t]=dict(steps=steps,reward=((r.get('verifier_result')or{}).get('rewards')or{}).get('reward'),dir=os.path.dirname(p))
    return T
def codex(root):
    T={};ts=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
    for p in glob.glob(root+'/trial-*-codex/jobs/*/*/result.json'):
        r=json.load(open(p,encoding='utf8'));t=r['task_name'].split('/')[-1];d=os.path.dirname(p)
        f=sorted(glob.glob(d+'/agent/codex-home/sessions/**/rollout*.jsonl',recursive=True))[0]
        steps=[];pend=[];text='';open_={};last=None
        for l in open(f,encoding='utf8'):
            e=json.loads(l);q=e.get('payload') or {};y=q.get('type')
            if e['type']=='response_item' and y in('function_call','custom_tool_call'):
                a=q.get('arguments') or q.get('input') or '';c=dict(name=q['name'],arg=a,out='',dur=0,kind=kind(q['name'],a),err=False,t=ts(e['timestamp']));open_[q['call_id']]=c;pend.append(c)
            elif e['type']=='response_item' and y in('function_call_output','custom_tool_call_output'):
                c=open_.get(q['call_id'])
                if c: c['out']=q['output'] if isinstance(q['output'],str) else json.dumps(q['output']);c['dur']=max(0,ts(e['timestamp'])-c['t'])
            elif e['type']=='response_item' and y=='message' and q.get('role')=='assistant': text+=''.join(x.get('text','') for x in q.get('content') or [])
            elif e['type']=='event_msg' and y=='token_count' and (q.get('info') or {}).get('last_token_usage'):
                u=q['info']['last_token_usage'];tot=q['info']['total_token_usage']
                if tot==last: continue
                last=dict(tot);steps.append(dict(i=len(steps)+1,reason=u.get('reasoning_output_tokens',0),out=u['output_tokens'],inp=u['input_tokens'],cached=u.get('cached_input_tokens',0),model_s=0,calls=pend,text=text));pend=[];text=''
        T[t]=dict(steps=steps,reward=((r.get('verifier_result')or{}).get('rewards')or{}).get('reward'),dir=d)
    return T
def load():
    return karox(H+'/codex12_run'),codex(H+'/codex12r_run')
def phases(steps):
    ed=[k for k,s in enumerate(steps) if any(c['kind']=='edit_src' for c in s['calls'])]
    a,b=(ed[0],ed[-1]) if ed else (len(steps),len(steps))
    return {'explore':steps[:a],'implement':steps[a:b+1],'after_last_src_edit':steps[b+1:]}
