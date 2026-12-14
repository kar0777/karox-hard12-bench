import sys,glob,json,collections
sys.argv=['x','fg11'];import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import firstgreen11 as F
from firstgreen_def import green
import eff_common as E
def go(name,rows,getsteps):
    c=collections.Counter()
    for r in rows:
        if not r.get('faithful') or not r['states']: continue
        st=getsteps(r);S=r['states'];g=next((s['i'] for s in st if s['i']>=S[0][0] and any(green(q) for q in s['calls'])),None)
        if g is None: continue
        c['n']+=1;late=[s for s in st if s['i']>g];c['source changed later']+=any(s>g for s,k in S);c['tests edited later']+=any(q['kind']=='edit_test' for s in late for q in s['calls']);c['steps later']+=len(late)
    print(name,dict(c))
K=E.karox(E.H+'/codex12_run')
go('GLM pool12',[json.loads(l) for f in glob.glob('fg/**/prefix.jsonl',recursive=True) for l in open(f,encoding='utf8')],lambda r:K[r['task']]['steps'])
go('Haiku pool11',F.rows,lambda r:F.steps(F.D[r['trial']]))
for n in(34,40,74): print(n,'tasks, 0 events: one-sided 95%% upper %.1f%%, two-sided %.1f%%'%(100*(1-.05**(1/n)),100*(1-.025**(1/n))))
