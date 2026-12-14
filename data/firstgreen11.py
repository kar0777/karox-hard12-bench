"""Read-out of the pool11 addendum of prereg firstgreen12: python firstgreen11.py <snap dir>"""
import sys,glob,json,re,os,random,collections;sys.path.insert(0,'.')
import eff_common as E
from firstgreen_def import green
P='D:/проекты/karox6-bench-data/runs/p11b*'
D={os.path.basename(os.path.dirname(p)):os.path.dirname(p) for p in glob.glob(P+'/trial-*/jobs/*/*/result.json')}
def steps(d):
    st=[];cur=None;by={}
    for l in open(d+'/agent/karox6.jsonl',encoding='utf8'):
        try:e=json.loads(l)
        except ValueError: continue
        y=e.get('type')
        if y=='usage': cur=dict(i=e['step'],model_s=e.get('total_s') or e.get('latency_s') or 0,calls=[]);st.append(cur)
        elif y=='tool_started': by[e['call_id']]=e.get('arguments') or ''
        elif y=='tool_finished' and cur: a=by.get(e['call_id'],'');cur['calls'].append(dict(kind=E.kind(e['name'],a),out=e.get('output') or '',dur=(e.get('duration_ms') or 0)/1e3))
    return st
tm=lambda ss:sum(s['model_s']+sum(c['dur'] for c in s['calls']) for s in ss)
ok=lambda v:v is not None and str(v) in('1','1.0')
rows=[json.loads(l) for f in glob.glob(sys.argv[1]+'/**/prefix.jsonl',recursive=True) for l in open(f,encoding='utf8')]
c=collections.Counter();T=collections.defaultdict(list);a=b=0
for r in rows:
    c['trials']+=1
    if not r.get('faithful'): c['unfaithful']+=1;continue
    S=r['states'];rw=r['rewards']
    if not S: c['no source state']+=1;continue
    if ok(rw.get(S[-1][1]))!=ok(r['final_reward']): c['reward not reproduced']+=1;continue
    st=steps(D[r['trial']]);g=next((s['i'] for s in st if s['i']>=S[0][0] and any(green(q) for q in s['calls'])),None)
    if g is None: c['no green']+=1;continue
    k=[k for s,k in S if s<=g][-1]
    if k not in rw: c['state not graded']+=1;continue
    x,y=ok(rw[k]),ok(r['final_reward']);T[r['task']].append(y-x);c['used']+=1;c['at green']+=x;c['at end']+=y
    a+=tm([s for s in st if s['i']>g]);b+=tm(st)
    if x!=y: print('GAINED' if y else 'LOST',r['task'],r['trial'],'green step',g,'of',len(st),'states',len(S))
print(dict(c),'tasks',len(T));t=list(T);rng=random.Random(12);bs=[]
for _ in range(10000):
    d=[v for q in rng.choices(t,k=len(t)) for v in T[q]];bs.append(100*sum(d)/len(d))
bs.sort();n=sum(map(sum,T.values()))
print('net gain of later work %+.1f points, 95%% CI [%+.1f, %+.1f]; time after first green %.0f%%'%(100*n/c['used'],bs[249],bs[9749],100*a/b))
