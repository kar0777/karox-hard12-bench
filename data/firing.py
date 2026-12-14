"""Where the shipped finish_after_green rule would fire in recorded trials, and whether the code was right then."""
import sys,glob,json,collections,io,contextlib
sys.path[:0]=['D:/проекты/karox6-wt-mech/src','.'];sys.argv=['x','fg11']
from karox6.core.loopguard import tests_passed
from firstgreen_def import green
with contextlib.redirect_stdout(io.StringIO()): import firstgreen11 as F
import eff_common as E
K=E.karox(E.H+'/codex12_run');ok=F.ok
def cmds(d):
    by={};st=0
    for l in open(d+'/agent/karox6.jsonl',encoding='utf8'):
        try:e=json.loads(l)
        except ValueError: continue
        if e.get('type')=='usage': st=e['step']
        elif e.get('type')=='tool_started': by[e['call_id']]=e.get('arguments') or '{}'
        elif e.get('type')=='tool_finished' and e['name']=='bash' and not e.get('is_error'):
            try: yield st,json.loads(by.get(e['call_id'],'{}')).get('command') or '',e.get('output') or ''
            except ValueError: pass
for name,rows,dirof in(('GLM',[json.loads(l) for f in glob.glob('fg/**/prefix.jsonl',recursive=True) for l in open(f,encoding='utf8')],lambda r:K[r['task']]['dir']),('Haiku',F.rows,lambda r:F.D[r['trial']])):
    c=collections.Counter();a=b=0
    for r in rows:
        if not r.get('faithful') or not r['states']: continue
        S=r['states'];c['n']+=1;d=dirof(r);st=F.steps(d);b+=F.tm(st)
        g=next((s for s,q,o in cmds(d) if s>=S[0][0] and tests_passed(q,o)),None)
        if g is None: c['never fires']+=1;continue
        k=[k for s,k in S if s<=g][-1]
        if k not in r['rewards']: c['ungraded']+=1;continue
        c['fires']+=1;x=ok(r['rewards'][k]);y=ok(r['final_reward']);c['right at fire']+=x;c['right at end']+=y;c['lost if stopped']+=y and not x
        a+=F.tm([s for s in st if s['i']>g])
        if y and not x: print('LOSS',r['task'],g)
    print(name,dict(c),'time after firing / all time %.0f%%'%(100*a/b))
