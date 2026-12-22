# Smoke run: what follows each "[not run" answer; broad shell test runs after the first source edit; solves.
import glob,json,os,sys,re
sys.path.insert(0,'D:/проекты/karox6-wt-batch/src')
from karox6.tools.broadrun import parse
import phase_audit as P
TEST=re.compile(r'\b(pytest|py\.test|unittest|tox|nox)\b')
def kind(t,c,o):
  if t=='final_check':return 'final_check'
  if not (TEST.search(c) and not re.match(r'\s*(grep|cat|ls|sed|pip)\b',c)):return None
  if '[not run' in (o or '')[:200]:return 'ANSWERED'
  return 'broad' if parse(c) else 'shell-test'
follow=[]
for rp in sorted(glob.glob(sys.argv[1]+'/**/result.json',recursive=True)):
  r=json.load(open(rp,encoding='utf8'))
  if 'agent_info' not in r:continue
  rew=((r.get('verifier_result') or {}).get('rewards') or {}).get('reward');seq=[]
  try:ev=P.m.kx(os.path.dirname(rp)+'/agent')
  except Exception as e:print(r.get('task_name'),'no events',e);continue
  edited=False
  for a,b,t,c,o in sorted(ev,key=lambda e:e[0]):
    c=c or ''
    try:c2=json.loads(c).get('command',c) if c.lstrip().startswith('{') else c
    except Exception:c2=c
    if t in('edit','write','apply_patch','multi_edit') and re.search(r'\.py',c) and not re.search(r'test',c):edited=True
    k=kind(t,c2,o)
    if k:seq.append((k,round(b-a),edited,' '.join(c2.split())[:110],(o or '')[-200:]))
  print('\n==',r['task_name'][-60:],'reward',rew,'exc',(r.get('exception_info') or {}).get('exception_type'))
  for i,(k,d,e,c,o) in enumerate(seq):
    print('  ',k,d,'s','after-edit' if e else '',c, '|'+o.strip().splitlines()[-1][:90] if k=='final_check' and o.strip() else '')
    if k=='ANSWERED':follow.append(seq[i+1][0] if i+1<len(seq) else 'none')
print('\nafter answers:',follow)
