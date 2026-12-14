import sys,collections,re,json,statistics as S;sys.path.insert(0,'.')
from eff_common import *
K,C=load();both=sorted(t for t in K if K[t]['reward']==1 and C[t]['reward']==1)
def cmd(q):
    try:a=json.loads(q['arg']);return str(a.get('command') or a.get('cmd') or '')
    except Exception:return q['arg']
def targets(c):
    """each pytest invocation, without output filters and verbosity"""
    out=[]
    for seg in re.split(r'&&|;|\n|\|\|',c):
        if re.search(r'pytest|unittest',seg) and not re.search(r'pip |grep .*pytest$',seg):
            s=seg.split('|')[0];s=re.sub(r'2>&1|>\s*\S+|timeout \d+|\s-(q+|v+|x|s|rs|ra|rA)\b|--tb[= ]\w+|-p no:\w+|--no-header|python3? -m|cd \S+','',s);out.append(' '.join(sorted(s.split())))
    return out
for n,X in(('KaroX',K),('Codex',C)):
    tot=collections.Counter();per=[];ex=[]
    for t in both:
        seen={};ver=0;tt=0
        for s in X[t]['steps']:
            for q in s['calls']:
                c=cmd(q)
                if q['kind']=='test':
                    tot['runs']+=1;tot['sec']+=q['dur'];tt+=q['dur'];T=targets(c)
                    if 'stash' in c or 'checkout' in c: tot['baseline_runs']+=1;tot['baseline_sec']+=q['dur']
                    elif T and all(x in seen and seen[x]==ver for x in T): tot['dup_runs']+=1;tot['dup_sec']+=q['dur'];ex.append((round(q['dur']),t[4:22],c[:130].replace('\n',';')))
                    for x in T: seen[x]=ver
                elif q['kind'] in('edit_src','edit_test','script'): ver+=1 if q['kind']!='script' else 0
        per.append(tt)
    per.sort();print(n,{k:round(v) for k,v in tot.items()},'test s per task: median %.0f, sum top3 %.0f, rest mean %.0f'%(S.median(per),sum(per[-3:]),S.mean(per[:-3])))
    for e in sorted(ex,reverse=True)[:8]: print('   dup',e)
m=sum(s['model_s'] for t in both for s in K[t]['steps']);w=sum(q['dur'] for t in both for s in K[t]['steps'] for q in s['calls']);print('KaroX model s',round(m),'tool s',round(w))
# what came after the final source state was first reached and its first passing test
a=collections.Counter()
for t in both:
    st=K[t]['steps'];e=[k for k,s in enumerate(st) if any(c['kind']=='edit_src' for c in s['calls'])]
    if not e: continue
    f=next((k for k in range(e[-1],len(st)) if any(c['kind']=='test' and re.search(r'\d+ passed',c['out']) and not re.search(r'\d+ failed',c['out']) for c in st[k]['calls'])),None)
    fe=next((k for k in range(e[0],len(st)) if any(c['kind']=='test' and re.search(r'\d+ passed',c['out']) and not re.search(r'\d+ failed',c['out']) for c in st[k]['calls'])),None)
    tm=lambda ss:sum(s['model_s']+sum(c['dur'] for c in s['calls']) for s in ss)
    a['all']+=tm(st)
    if f is not None: a['after green on final code']+=tm(st[f+1:]);a['steps after']+=len(st)-f-1;a['n']+=1
    if fe is not None: a['after FIRST green']+=tm(st[fe+1:]);a['src edited after first green']+=any(k>fe for k in e);a['nf']+=1
print({k:round(v) for k,v in a.items()})
