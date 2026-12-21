# $0: shipped prompt (dev8; dev9 defaults) vs Claude Code over every run that shares tasks. Cross-run pairs differ in runner load/day.
import glob,json,math,random,statistics as st,datetime as D,collections
T=lambda s:D.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp()
def load(run,arm):
  o={}
  for p in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(p,encoding='utf8'));h=r['agent_info']['name'].replace('-hard12','')
    if h==arm:
      x=r['agent_execution'];o[r['task_name'].split('/')[-1]]=(T(x['finished_at'])-T(x['started_at']),float(((r.get('verifier_result')or{}).get('rewards')or{}).get('reward',0)))
  return o
def cmp(n,A,B):
  k=sorted(set(A)&set(B));l=[math.log(A[t][0]/B[t][0]) for t in k];d=[A[t][1]-B[t][1] for t in k];random.seed(0);q=[]
  w=[]
  for _ in range(4000):
    i=random.choices(range(len(k)),k=len(k));q.append(math.exp(st.mean(l[j] for j in i)));w.append(sum(d[j] for j in i))
  q.sort();w.sort();print(f"{n:52} n={len(k)} time {math.exp(st.mean(l)):.2f} [{q[100]:.2f},{q[3899]:.2f}] hours {sum(A[t][0] for t in k)/3600:.2f}/{sum(B[t][0] for t in k)/3600:.2f} solves {sum(A[t][1] for t in k):.0f}/{sum(B[t][1] for t in k):.0f} diff [{w[100]:.0f},{w[3899]:.0f}]")
K='karox6';C='claude-code'
c89,c1012,c13=load('duel89h_run',C),load('duel1012h_run',C),load('duel13h_run',C)
d89=load('duel89h_run',K);r1,r1b=load('rt1_run',K),load('rt1_run',K+'b');q,qb=load('rt1r_run',K),load('rt1r_run',K+'b');t=load('tc1h_run',K)
cmp('SAME RUN dev8 / CC pool8+9',d89,c89)
cmp('A/A dev8(duel89h) / dev8(rt1)',d89,r1b)
cmp('cross dev8(rt1) / CC pool8+9',r1b,c89)
cmp('cross old prompt(rt1) / CC pool8+9',r1,c89)
cmp('cross dev8(rt1r) / CC pool10+12',qb,c1012)
cmp('A/A old prompt (rt1r) / dev6(duel1012h)',q,load('duel1012h_run',K))
cmp('cross dev9 defaults(tc1h) / CC pool11+13',t,c13)
av={k:((d89[k][0]*r1b[k][0])**.5,(d89[k][1]+r1b[k][1])/2) for k in d89 if k in r1b}
cmp('ALL dev8 (pool8+9 averaged over 2 runs) / CC',{**av,**qb,**t},{**c89,**c1012,**c13})
cmp('ALL cross-run only / CC',{**r1b,**qb,**t},{**c89,**c1012,**c13})
P={};[P.update(x) for x in (r1b,qb)];O={};[O.update(x) for x in (r1,q)];cmp('SAME RUN dev8 prompt / old prompt, pooled',P,O)
