# $0: container CPU of a trial against the seconds spent in test commands and in total, per arm of one run
import sys,json,glob,os,statistics as st,importlib.util
from mem_audit import load
r,arms=sys.argv[1],sys.argv[2].split(',')
D={a:load(r,a) for a in arms};W={a:{} for a in arms}
for p in glob.glob(r+'/*/jobs/*/*/result.json'):
  j=json.load(open(p,encoding='utf8'));a=j['agent_info']['name'].replace('-hard12','')
  if a in W:
    import datetime as d
    x=j['agent_execution'];f=lambda s:d.datetime.fromisoformat(s.replace('Z','+00:00')).timestamp();tests=calls=0
    q=os.path.dirname(p)+'/agent/karox6.jsonl'
    if os.path.exists(q):
      s={}
      for l in open(q,encoding='utf8',errors='replace'):
        try:e=json.loads(l)
        except ValueError:continue
        if e.get('type')=='tool_started':s[e['call_id']]=e['ts']
        if e.get('type')=='tool_finished' and e['call_id'] in s:tests+=e['ts']-s[e['call_id']];calls+=1
    W[a][j['task_name'].split('/')[-1]]=(f(x['finished_at'])-f(x['started_at']),tests,calls)
ks=[t for t in D[arms[0]] if all(t in D[a] and t in W[a] for a in arms)]
for t in sorted(ks,key=lambda t:-D[arms[0]][t][2])[:12]+sorted(ks,key=lambda t:D[arms[0]][t][2])[:8]:
  print(t[4:40],*[f"{a}: cpu {D[a][t][2]:.0f} wall {W[a][t][0]:.0f} tools {W[a][t][1]:.0f} n{W[a][t][2]} |" for a in arms])
for a in arms:print(a,'total cpu %.0f'%sum(D[a][t][2] for t in ks),'median %.0f'%st.median(D[a][t][2] for t in ks),'min %.0f'%min(D[a][t][2] for t in ks),'wall %.0f'%sum(W[a][t][0] for t in ks))
