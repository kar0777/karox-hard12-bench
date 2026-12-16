"""fag9 arm A prefix_grade: passing states lost later; source edits after first green own tests."""
import glob,json,collections
import eff_common as E
from firstgreen_def import green
K=E.karox(E.H+'/fag9_run')
rows=[json.loads(l) for f in glob.glob(E.H+'/fg9a/**/prefix.jsonl',recursive=True) for l in open(f,encoding='utf8')]
print('rows',len(rows),'faithful',sum(r['faithful'] for r in rows))
lost=[];drop=[];c=collections.Counter();after=[]
for r in rows:
    rw=[r['rewards'][h]=='1' for _,h in r['states']]
    if any(rw) and not rw[-1]: lost.append(r['task'])
    if any(a and not b for a,b in zip(rw,rw[1:])): drop.append(r['task'])
    if not r['faithful'] or not r['states']: continue
    st=K[r['task']]['steps'];S=r['states']
    g=next((s['i'] for s in st if s['i']>=S[0][0] and any(green(q) for q in s['calls'])),None)
    if g is None: continue
    c['green']+=1
    if any(s>g for s,_ in S):
        c['src changed after green']+=1
        pre=[h for s,h in S if s<=g][-1:] ;post=[r['rewards'][h] for s,h in S if s>g]
        after.append((r['task'],r['rewards'][pre[0]] if pre else '?',post[-1]))
print('pass state then final fail:',len(lost),lost)
print('any 1->0 drop:',len(drop),drop)
print(dict(c))
for a in after: print('  after-green',a)
