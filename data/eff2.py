import sys,collections,re,json;sys.path.insert(0,'.')
from eff_common import *
K,C=load();both=sorted(t for t in K if K[t]['reward']==1 and C[t]['reward']==1)
def cmd(q):
    try:a=json.loads(q['arg']);return str(a.get('command') or a.get('cmd') or a.get('chars') or a)
    except Exception:return q['arg']
def npass(o):
    m=re.findall(r'(\d+) passed',o);return int(m[-1]) if m else None
print('task | Ktest n s wide rep | Ctest | K reason top1 top3 share')
agg=collections.Counter();long=[]
for t in both:
    row=[]
    for n,X in(('K',K),('C',C)):
        ts=[q for s in X[t]['steps'] for q in s['calls'] if q['kind']=='test'];w=0;rep=0;seen=collections.Counter()
        for q in ts:
            p=npass(q['out']);big=p is not None and p>=200
            w+=big;agg[n+'_wide_n']+=big;agg[n+'_wide_s']+=q['dur']*big;agg[n+'_n']+=1;agg[n+'_s']+=q['dur']
            key=re.sub(r'\s*\|.*|2>&1|-q|-v|-x|--tb=\w+','',cmd(q)).strip()
            if seen[key]: rep+=1;agg[n+'_rep']+=1;agg[n+'_rep_s']+=q['dur']
            seen[key]+=1
            if re.search(r'stash|checkout',cmd(q)): agg[n+'_baseline']+=1;agg[n+'_baseline_s']+=q['dur']
            if n=='K': long.append((q['dur'],t,p,cmd(q)[:230].replace('\n',' ; ')))
        row.append(f"{len(ts):3} {sum(q['dur'] for q in ts):5.0f}s wide {w} rep {rep}")
    r=sorted((s['reason'] for s in K[t]['steps']),reverse=True);row.append(f"{sum(r):6} top1 {r[0]/max(sum(r),1):.0%} top3 {sum(r[:3])/max(sum(r),1):.0%} max {r[0]}")
    print(t[4:34].ljust(31),' | '.join(row))
print(dict((k,round(v)) for k,v in sorted(agg.items())))
for x in sorted(long,key=lambda x:-x[0])[:22]: print(round(x[0]),x[1][4:28],x[2],x[3])
for n,X in(('K',K),('C',C)):
    b=collections.Counter();bt=collections.Counter()
    for t in both:
        for s in X[t]['steps']:
            r=s['reason'];k='0' if r==0 else '<200' if r<200 else '<1k' if r<1000 else '<4k' if r<4000 else '>=4k';b[k]+=1;bt[k]+=r
    print(n,{k:(b[k],bt[k]) for k in b})
