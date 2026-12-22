# $0: which of KaroX's recorded slow test commands (Haiku, dev8) would the harness answer (dev20 broadrun.parse)?
import glob,json,os,sys,collections,re
sys.path.insert(0,'D:/проекты/karox6-wt-batch/src')
from karox6.tools.broadrun import parse
import phase_audit as P
m=P.m;T=collections.Counter();N=collections.Counter();miss=[];first=0;tasks=0;hit=0
for run,arm in(('rt1_run','karox6b'),('rt1r_run','karox6b'),('tc1h_run','karox6'),('duel89h_run','karox6')):
  for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
    r=json.load(open(rp,encoding='utf8'))
    if r['agent_info']['name'].replace('-hard12','')!=arm:continue
    ev=sorted(m.kx(os.path.dirname(rp)+'/agent'));tasks+=1;h=0;seen=set()
    for a,b,t,c,o in ev:
      if not re.search(r'pytest|unittest|\btox\b|\bnox\b',c or ''):continue
      try:c=json.loads(c)['command'] if c.lstrip().startswith('{') else c
      except Exception:pass
      p=parse(c);k='broad' if p else 'other';d=b-a;T[k]+=d;N[k]+=1
      if p:
        h=1
        if p.key in seen:T['broad repeated']+=d
        seen.add(p.key)
      elif d>60:miss.append((d,c))
    hit+=h
print('trials',tasks,'with a broad run',hit);print({k:round(v) for k,v in T.items()},dict(N))
for d,c in sorted(miss,reverse=True)[:45]:print(round(d),' '.join(c.split())[:210])
