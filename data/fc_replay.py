# PYTHONPATH=<karox src> python -X utf8 fc_replay.py RUN_DIR OUT.jsonl SAMPLES  (prereg fc1.md, "Replay"); key only from FREEINFERENCE_API_KEY
import sys,glob,json,os,re,time,urllib.request,urllib.error,random
from pathlib import Path
from karox6.core.messages import Message
from karox6.core.prompt import FINAL_CHECK_PROMPT,environment_block
from karox6.providers.openai_chat import to_wire
from karox6.tools.finalcheck import FinalCheckTool
from karox6.tools.registry import build_tools,tool_specs
from karox6.tools.shell import ShellInfo
run,out,N=sys.argv[1],sys.argv[2],int(sys.argv[3]);KEY=os.environ['FREEINFERENCE_API_KEY']
SAY=" The change is verified. Leave the whole suite to CI: run no more tests unless you edit the code again or the user asked for them."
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
cases=[]
for p in sorted(glob.glob(run+'/*/jobs/*/*/agent/karox6/sessions/*/session.jsonl')):
  M=[json.loads(l)['message'] for l in open(p,encoding='utf8') if '"kind": "message"' in l[:40] or '"message"' in l and json.loads(l).get('kind')=='message']
  i=max((k for k,m in enumerate(M) if m['role']=='tool' and m.get('name')=='final_check'),default=None)
  if i is None or '[final_check: passed' not in M[i]['content']:continue
  d=Path(p).parents[4]/'verifier'/'agent.diff';cases.append((Path(p).parents[5].name[:40],M[:i+1],d.read_text('utf8','replace')[:6000] if d.exists() else ''))
print(len(cases),'cases',len(tools),'tools',flush=True)
done={(json.loads(l)['case'],json.loads(l)['arm'],json.loads(l)['k']) for l in open(out,encoding='utf8')} if os.path.exists(out) else set()
for k in range(N):
  for c,M,diff in cases:
    for arm in('AB' if k%2==0 else 'BA'):
      if (c,arm,k) in done:continue
      w=[{'role':'system','content':FINAL_CHECK_PROMPT+'\n\n'+env}]+[to_wire(Message.from_dict(m)) for m in M]
      if arm=='B':w[-1]['content']=re.sub(r'(\[final_check: passed, [\d.]+ s)\]\s*$',lambda m:m[1]+'.'+SAY+']',w[-1]['content']);assert SAY in w[-1]['content']
      acts=[];test=None;t0=time.time()
      for step in range(8):
        m=call(w);tc=m.get('tool_calls')or[]
        if not tc:acts.append('END');break
        w.append({k_:v for k_,v in m.items() if k_ in('role','content','tool_calls','reasoning_content') and v is not None})
        for t in tc:
          n,a=t['function']['name'],t['function']['arguments'];acts.append(n+' '+' '.join(a.split())[:240])
          if n=='final_check' or n=='bash' and runs_tests(a):test=test or acts[-1]
          r=diff if 'git diff' in a or 'git status' in a else 'All checks passed!' if 'ruff' in a or 'mypy' in a else '(no output)'
          w.append({'role':'tool','tool_call_id':t['id'],'content':r})
        if test:break
      z=dict(case=c,arm=arm,k=k,test=test,acts=acts,s=round(time.time()-t0,1))
      open(out,'a',encoding='utf8').write(json.dumps(z,ensure_ascii=False)+'\n');print(arm,k,c[12:40],'TEST' if test else 'no',len(acts),z['s'],(test or '')[:150],flush=True)
