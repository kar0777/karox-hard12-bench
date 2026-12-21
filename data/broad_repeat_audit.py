# $0 ceiling for "offer a narrow command before a slow broad test run is repeated". python -I broad_repeat_audit.py [-v] run[:arm]...
import sys,glob,json,os,re,math,statistics as st,importlib.util
argv=sys.argv;sys.argv=['x'];sp=importlib.util.spec_from_file_location('tta',os.path.join(os.path.dirname(os.path.abspath(__file__)),'test_time_audit.py'));m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);sys.argv=argv
V='-v' in argv;SLOW=60
def segs(cmd):
  """scopes of the test runs inside one command: 'broad' or 'narrow'"""
  vars_=dict(re.findall(r'(\w+)="([^"]*)"',cmd));out=[]
  for p in re.split(r'&&|\|\||;|\n',cmd):
    if not m.RUN.search(p):continue
    a=re.split(r'\b(?:pytest|py\.test|unittest|tox|nox)\b',p,maxsplit=1)[1]
    a=re.sub(r'\$\{?(\w+)\}?',lambda k:vars_.get(k[1],k[0]),a);dyn='$(' in a
    a=re.split(r'\||\d?>|<',a)[0];a=re.sub(r'--(?:ignore|deselect|rootdir|cov)[= ]\S+|-p \S+|-n \S+|-W \S+|-m (?:"[^"]*"|\'[^\']*\'|\S+)','',a)
    if '--co' in a or '--version' in a:continue
    pos=[x.strip('"\'') for x in a.split() if not x.startswith('-') and re.search(r'[/.]|^tests?$',x)]
    files=[x for x in pos if '.py' in x];dirs=[x for x in pos if '.py' not in x]
    out.append('narrow' if (re.search(r'\s-k[ =]|--lf|::',a) or (files and not dirs and len(files)<=5 and not dyn)) else 'broad')
  return out
WR=re.compile(r"sed\s+(?:-\w+\s+)*-\w*i|perl\s+-\S*i|write_text|\.write\(|writelines|git apply|\bpatch -|apply_patch|(?:cat|tee)\b[^|;\n]*?>\s*(?!/tmp)\S+\.\w+[^\n]*<<|<<[^\n]*>\s*(?!/tmp)\S+\.\w+")
TESTP=re.compile(r'(?:^|/)(?:tests?|testing)/|(?:^|/)test_[^/]*$|_test\.\w+$|conftest\.py$|(?:^|/)tests?\.py$')
def istest(p):return bool(TESTP.search(re.sub(r'^/testbed/','',p)))
def srcedit(n,cmd,path):
  if n in('edit','write','multiedit'):return bool(path) and not istest(path) and not path.startswith('/tmp')
  if n!='bash' or not WR.search(cmd):return False
  names=[x for x in re.findall(r'(?<![\w./-])[\w./-]+\.(?:py|pyi|toml|cfg|js|vue|ts|c|h|lark|proto)\b',cmd) if not x.startswith('/tmp')]
  return any(not istest(x) for x in names)
def paths(ad):
  c={};o={}
  for l in open(ad+'/karox6.jsonl',encoding='utf8',errors='replace'):
    try:e=json.loads(l)
    except ValueError:continue
    if e.get('type')=='assistant_message':
      for t in e.get('tool_calls')or[]:
        try:q=json.loads(t['arguments']);c[t['id']]=q.get('path') or q.get('file_path') or ''
        except Exception:pass
    if e.get('type')=='tool_finished' and c.get(e['call_id']):o[round(e['ts'],3)]=c[e['call_id']]
  return o
G=dict(trials=0,slow_broad=0,rep=0)
allr=[];ratio=[];walls=0
for spec in [a for a in argv[1:] if a!='-v']:
  run,_,arm=spec.partition(':');rows=[]
  for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'));h=r['agent_info']['name'].replace('-hard12','')
    if h!=(arm or 'karox6'):continue
    x=r['agent_execution'];wall=m.T(x['finished_at'])-m.T(x['started_at']);ev=sorted(m.kx(os.path.dirname(rp)+'/agent'));pth=paths(os.path.dirname(rp)+'/agent')
    # merge background waits into the test command that started the job
    L=[];last=None
    for a,b,n,cmd,o in ev:
      if n=='bash' and segs(cmd):
        last=dict(s=b-a,t=a,cmd=cmd,o=o,seg=segs(cmd),kind='test',ed=srcedit(n,cmd,'') and not re.search(r'git stash|git show HEAD|_fixed',cmd),bg='background job' in o);L.append(last)
      elif (n=='job_output' or (n=='bash' and re.search(r'\bsleep \d',cmd))) and last and last['bg']:last['s']+=b-a;last['o']+=o
      else:L.append(dict(kind='edit' if srcedit(n,cmd,pth.get(round(b,3),'')) else 'x'))
    seen=False;save=0;nar=[e['s'] for e in L if e['kind']=='test' and 'broad' not in e['seg']];nm=min(30,st.median(nar)) if nar else 15
    slow=0
    for i,e in enumerate(L):
      if e['kind']!='test' or 'broad' not in e['seg']:continue
      k=e['seg'].count('broad');per=e['s']/k
      if per<SLOW:continue
      slow+=k;rep=k if seen else k-1;seen=True
      if rep:
        later=any(z['kind']=='edit' or z.get('ed') for z in L[i+1:])
        s=rep*max(0,per-nm);save+=s
        allr.append((s,later,'git stash' in e['cmd'] or 'git checkout' in e['cmd'] or 'git show' in e['cmd'] or 'worktree' in e['cmd'],rep,run,r['task_name'].split('/')[-1],e['cmd'],e['o'][-160:]))
    rows.append((wall,save,slow))
  W=sum(a for a,_,_ in rows);S=sum(b for _,b,_ in rows);ratio+=[math.log((a-b)/a) for a,b,_ in rows]
  print(f"{spec:18} trials {len(rows)} | with slow broad {sum(c>0 for *_,c in rows)} | with a repeat {sum(b>0 for _,b,_ in rows)} | wall {W/3600:.2f}h, max saving {S/3600:.2f}h ({100*S/W:.0f}%) | geo {math.exp(st.mean(math.log((a-b)/a) for a,b,_ in rows)):.3f}")
print('ALL geo %.3f'%math.exp(st.mean(ratio)))
f=lambda q:(len(q),round(sum(x[0] for x in q)/3600,2))
print('repeats',f(allr),'| source edited afterwards',f([x for x in allr if x[1]]),'| compares with old code',f([x for x in allr if x[2]]),'| no later edit',f([x for x in allr if not x[1]]))
if V:
  for x in sorted(allr,reverse=True)[:30]:print(round(x[0]),'EDIT-AFTER' if x[1] else '','OLD' if x[2] else '',x[3],x[4],x[5][4:],'|',repr(x[6][:260]),'=>',repr(x[7]))
