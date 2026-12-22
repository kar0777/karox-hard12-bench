# PYTHONPATH=<karox src> python -X utf8 fc_replay.py RUN_DIR OUT.jsonl SAMPLES  (prereg fc1.md, "Replay"); key only from FREEINFERENCE_API_KEY
import shlex,sys,glob,json,os,re,time,urllib.request,urllib.error,random
from pathlib import Path
from karox6.core.messages import Message
from karox6.core.prompt import FINAL_CHECK_PROMPT,environment_block
from karox6.providers.openai_chat import to_wire
from karox6.tools.finalcheck import FinalCheckTool
from karox6.tools.registry import build_tools,tool_specs
from karox6.tools.shell import ShellInfo
run,out,N=sys.argv[1],sys.argv[2],int(sys.argv[3]);KEY=os.environ['FREEINFERENCE_API_KEY']
SAY="Until then run only the test files nearest to the change; do not run directories or the whole suite yourself, give them to final_check as related_tests."
ANCHOR="unless you edit the code again. "
assert FINAL_CHECK_PROMPT.count(ANCHOR)==1
TEST_=re.compile(r'\b(pytest|py\.test|unittest|tox|nox|runtests|bin/test)\b(?!\.(?:ini|toml|cfg))');
def segments(c):
  """Split a command at shell operators, never inside quotes."""
  out=[''];q=''
  i=0
  while i<len(c):
    ch=c[i]
    if ch=='\\' and q!="'":out[-1]+=c[i:i+2];i+=2;continue
    if q:q='' if ch==q else q
    elif ch in'"\'':q=ch
    elif ch in';|&\n':out.append('');i+=1;continue
    out[-1]+=ch;i+=1
  return out
def runs_tests(a):
  try:c=json.loads(a).get('command','')
  except ValueError:c=a
  return any(TEST_.search(g) and not re.match(r'\s*(?:grep|rg|cat|sed|head|tail|ls|find|which|pip|echo|git)\b',g) for g in segments(c))
sh=ShellInfo('bash','/bin/bash','bash')
env=environment_block(Path(os.getcwd()),sh).replace(str(Path(os.getcwd())),'/testbed').replace(sys.platform,'linux')
env=re.sub(r'(?im)^(.*(?:platform|os)[^:\n]*:).*$',r'\1 Linux',env)
import inspect;kw={'shell':sh} if 'shell' in inspect.signature(build_tools).parameters else {}
try:T=build_tools(**kw)
except TypeError:T=build_tools(sh)
tools=[{'type':'function','function':{'name':s.name,'description':s.description,'parameters':s.parameters}} if not isinstance(s,dict) else s for s in tool_specs([*T,FinalCheckTool()])]
def call(msgs):
  body=dict(model='glm-5.3-flash',messages=msgs,tools=tools,temperature=1.0,top_p=.95,max_tokens=32768,reasoning_effort='max',stream=False)
  for a in range(12):
    try:
      r=urllib.request.urlopen(urllib.request.Request('https://freeinference.org/v1/chat/completions',json.dumps(body).encode(),{'Authorization':'Bearer '+KEY,'Content-Type':'application/json','User-Agent':'curl/8.5'}),timeout=600)
      return json.loads(r.read())['choices'][0]['message']
    except urllib.error.HTTPError as e:
      t=e.read()[:200].decode('utf8','replace')
      if e.code!=429 and e.code<500:raise SystemExit(f'HTTP {e.code} {t}')
      time.sleep(5+5*a)
    except Exception as e:time.sleep(10)
  raise SystemExit('lane gone')
def kind(n,a):
  """broad | narrow | final_check | None: a test action by its targets"""
  if n=='final_check':return n
  if n!='bash' or not runs_tests(a):return None
  try:c=json.loads(a).get('command','')
  except ValueError:c=a
  k='narrow'
  for g in segments(c):
    if not TEST_.search(g) or re.match(r'\s*(?:grep|rg|cat|sed|head|tail|ls|find|which|pip|echo|git)\b',g):continue
    if re.search(r'--version|--help|--co\b|--collect-only',g):continue
    w=g[TEST_.search(g).end():]
    try:w=shlex.split(w)
    except ValueError:w=w.split()
    skip=False;t=[]
    for x in w:
      if skip:skip=False;continue
      if x in('-k','-m','-n','-p','-o','-c','--timeout','--tb','--deselect','--ignore'):skip=True;continue
      if x.startswith('-') or '>' in x or x.isdigit():continue
      t.append(x)
    files={x.split('::')[0] for x in t if '.py' in x};dirs=[x for x in t if '.py' not in x and re.match(r'[\w./~-]+$',x)]
    if not t or dirs or len(files)>=3:k='broad'
  return k
calls=lambda m:[((t.get('function')or t).get('name'),(lambda a:a if isinstance(a,str) else json.dumps(a))((t.get('function')or t).get('arguments',''))) for t in m.get('tool_calls')or[]]
def src_edit(n,a):
  if n not in('edit','write','multi_edit','apply_patch'):return False
  try:p=json.loads(a).get('file_path','')
  except ValueError:p=a
  return bool(p) and not re.search(r'(^|/)(tests?|testing)/|test_|_test\.|^/tmp',p)
ANSWER="[not run] A broad test run belongs to the final check. If the change and its test are written, call final_check with related_tests %s: it runs them once, together with your new tests, and compares failures with the original code. If you are still working, run only the test file nearest to the change. To run this command anyway, send it again."
def targets(c):
  out=[]
  for g in segments(c):
    if TEST_.search(g) and not re.match(r'\s*(?:grep|rg|cat|sed|head|tail|ls|echo)\b',g):
      w=shlex.split(g[TEST_.search(g).end():]);skip=False
      for x in w:
        if skip:skip=False
        elif x in('-k','-m','-n','-p','-o','-c','--timeout','--tb','--deselect','--ignore'):skip=True
        elif not x.startswith('-') and '>' not in x and not x.isdigit() and x!='discover':out.append(x)
  return list(dict.fromkeys(out))
cases=[]
for r_ in run.split(','):
  for p in sorted(glob.glob(r_+'/*/jobs/*/*/agent/karox6*/sessions/*/session.jsonl')):
    M=[json.loads(l)['message'] for l in open(p,encoding='utf8') if json.loads(l).get('kind')=='message'];ed=False;pts=[]
    for i,m in enumerate(M):
      if m['role']!='assistant':continue
      c=calls(m)
      if any(n=='final_check' for n,_ in c):break
      if ed and any(kind(n,a)=='broad' for n,a in c):pts.append(i)
      ed=ed or any(src_edit(n,a) for n,a in c)
    else:pts=pts if any(n=='final_check' for m in M for n,_ in calls(m)) else []
    d=Path(p).parents[4]/'verifier'/'agent.diff';df=d.read_text('utf8','replace')[:6000] if d.exists() else ''
    for i in dict.fromkeys(pts[:1]+pts[-1:]):cases.append((Path(p).parents[4].name[:30]+f'@{i}',M[:i+1],df))
print(len(cases),'points',[c[0] for c in cases],flush=True)
if N==0:
  for r_ in run.split(','):
    for p in sorted(glob.glob(r_+'/*/jobs/*/*/agent/karox6*/sessions/*/session.jsonl')):
      print('##',p[-90:-30]);M=[json.loads(l)['message'] for l in open(p,encoding='utf8') if json.loads(l).get('kind')=='message']
      for m in M:
        for n,a in calls(m):
          if kind(n,a):print('   ',kind(n,a),a[:170])
  sys.exit()
done={(json.loads(l)['case'],json.loads(l)['arm'],json.loads(l)['k']) for l in open(out,encoding='utf8')} if os.path.exists(out) else set()
for k in range(N):
  for c,M,diff in cases:
    for arm in 'R':
      if (c,arm,k) in done:continue
      P_=FINAL_CHECK_PROMPT
      w=[{'role':'system','content':P_+'\n\n'+env}]+[to_wire(Message.from_dict(m)) for m in M]
      T_=[]
      for t in M[-1].get('tool_calls')or[]:
        (n,a),=calls({'tool_calls':[t]});r='(no output)'
        if kind(n,a)=='broad':
          T_=targets(json.loads(a)['command']);r=ANSWER%(json.dumps(T_) if T_ else 'the test directory')
        w.append({'role':'tool','tool_call_id':t['id'],'content':r})
      assert any('[not run]' in str(m['content']) for m in w[-3:]),c
      acts=[];got=None;t0=time.time()
      for step in range(4):
        m=call(w);tc=m.get('tool_calls')or[]
        if not tc:acts.append('END');break
        w.append({k_:v for k_,v in m.items() if k_ in('role','content','tool_calls','reasoning_content') and v is not None})
        ks=[]
        for t in tc:
          n,a=t['function']['name'],t['function']['arguments'];acts.append(n+' '+' '.join(a.split())[:300]);ks.append(kind(n,a))
          r=diff if 'git diff' in a or 'git status' in a else 'All checks passed!' if 'ruff' in a or 'mypy' in a else '(no output)'
          w.append({'role':'tool','tool_call_id':t['id'],'content':r})
        got=next((x for x in('broad','final_check','narrow') if x in ks),None)
        if got:break
      z=dict(case=c,arm=arm,k=k,got=got,T=T_,acts=acts,s=round(time.time()-t0,1))
      open(out,'a',encoding='utf8').write(json.dumps(z,ensure_ascii=False)+'\n');print(arm,k,c[4:34],got,len(acts),z['s'],flush=True)
