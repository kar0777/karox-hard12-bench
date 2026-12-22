# $0: every shell command of recorded KaroX sessions that broadrun.parse would hold back; what else is in them?
import glob,json,os,sys,collections,re
sys.path.insert(0,'D:/проекты/karox6-wt-batch/src')
from karox6.tools.broadrun import parse
import phase_audit as P
C=collections.Counter();ex={};n=0;tot=0
for run in sorted(glob.glob('*_run')):
  for rp in glob.glob(run+'/*/jobs/*/*/result.json'):
    try:
      if not json.load(open(rp,encoding='utf8'))['agent_info']['name'].startswith('karox'):continue
      ev=P.m.kx(os.path.dirname(rp)+'/agent')
    except Exception:continue
    for a,b,t,c,o in ev:
      if not c:continue
      try:c=json.loads(c)['command'] if c.lstrip().startswith('{') else c
      except Exception:pass
      tot+=1
      try:p=parse(c)
      except Exception as e:print('CRASH',type(e),c[:200]);continue
      if not p:continue
      n+=1
      for q in re.split(r'[;|&\n]+',re.sub(r"2>&1|&>",' ',c)):
        q=q.strip(' (){}')
        if not q or 'pytest' in q or 'py.test' in q:continue
        k=re.sub(r"'[^']*'|\"[^\"]*\"",'Q',q);k=re.sub(r'[\w./-]*/[\w./*-]+','P',k);k=re.sub(r'\d+','9',k)
        C[k]+=1;ex.setdefault(k,c)
print('commands',tot,'held',n,'shapes',len(C))
for k,v in C.most_common(400):print(v,k[:110])
