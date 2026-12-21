# python -I fc1_eval.py RUN_DIR : use of final_check per trial, then B/A if both arms are there (prereg fc1.md)
import sys,glob,json,os,re,math,collections,statistics as st,importlib.util
here=os.path.dirname(os.path.abspath(__file__));run=sys.argv[1];sys.argv=['x'];sys.path.insert(0,here)
sp=importlib.util.spec_from_file_location('pa',os.path.join(here,'phase_audit.py'));P=importlib.util.module_from_spec(sp);sp.loader.exec_module(P);m=P.m
STASH=re.compile(r'\bgit (?:stash|worktree|checkout|show)\b')
T={}
for rp in sorted(glob.glob(run+'/*/jobs/*/*/result.json')):
  r=json.load(open(rp,encoding='utf8'));arm=r['agent_info']['name'].replace('-hard12','');t=r['task_name'].split('/')[-1];ad=os.path.dirname(rp)+'/agent'
  x=r.get('agent_execution')or{}
  if not x.get('finished_at') or not os.path.exists(ad+'/karox6.jsonl'):print('VOID',arm,t);continue
  a0,b0=m.T(x['started_at']),m.T(x['finished_at']);ev=sorted(m.kx(ad));pa=collections.defaultdict(str)
  for (q,p) in P.paths(ad,'kx'):pa[round(q,3)]=pa[round(q,3)] or p
  ed=[a for a,b,n,cmd,o in ev if P.srcedit(n.lower(),cmd,pa[round(b,3)])];last=ed[-1] if ed else a0
  fc=[(a,b,o or '') for a,b,n,cmd,o in ev if n=='final_check'];tail=[(a,b,n,cmd) for a,b,n,cmd,o in ev if a>=last]
  runs=[c for a,b,n,c in tail if n.lower()=='bash' and P.segs(c)];after=[c for a,b,n,c in tail if fc and a>fc[-1][0] and n.lower()=='bash' and P.segs(c)]
  rew=float(((r.get('verifier_result')or{}).get('rewards')or{}).get('reward') or 0)
  T[arm,t]=dict(wall=b0-a0,tail=b0-last,fc=len(fc),fcs=sum(b-a for a,b,o in fc),runs=len(runs),after=len(after),stash=sum(bool(STASH.search(c)) for a,b,n,c in tail if n.lower()=='bash'),steps=len(tail),reward=rew)
  v=[(re.findall(r'\[final_check: ([^,\]]+)',o) or [o[:120]])[-1] for a,b,o in fc]
  print(arm,t[4:44],{k:round(z,1) for k,z in T[arm,t].items()},v)
use=[z for (a,t),z in T.items() if z['fc']];print('trials',len(T),'| called final_check',len(use),'| tests by hand after it',sum(z['after']>0 for z in use))
ks=[t for a,t in T if a=='karox6' and ('karox6b',t) in T]
if ks:
  import random;random.seed(12);g=lambda f,s:math.exp(st.mean(math.log(max(1,T['karox6b',t][f])/max(1,T['karox6',t][f])) for t in s))
  for f in('wall','tail','steps'):
    b=sorted(g(f,random.choices(ks,k=len(ks))) for _ in range(5000));print(f'{f} B/A {g(f,ks):.2f} [{b[125]:.2f}, {b[4875]:.2f}]')
  print('pairs',len(ks),'solves B',sum(T['karox6b',t]['reward'] for t in ks),'A',sum(T['karox6',t]['reward'] for t in ks),'runs after edit B/A',*[round(st.mean(T[a,t]['runs'] for t in ks),1) for a in('karox6b','karox6')])
