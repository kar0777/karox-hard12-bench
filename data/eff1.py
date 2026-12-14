import sys,collections;sys.path.insert(0,'.')
from eff_common import *
K,C=load();both=[t for t in K if K[t]['reward']==1 and C[t]['reward']==1];print(len(both))
for n,X in(('KaroX',K),('Codex',C)):
    print('==',n);ph=collections.defaultdict(collections.Counter);kd=collections.Counter();kc=collections.Counter();names=collections.Counter()
    for t in both:
        for k,ss in phases(X[t]['steps']).items():
            c=ph[k];c['steps']+=len(ss)
            for s in ss:
                c['out']+=s['out'];c['reason']+=s['reason'];c['model_s']+=s['model_s']
                for q in s['calls']: c['tools']+=1;c['tool_s']+=q['dur'];c['n_'+q['kind']]+=1;kd[q['kind']]+=q['dur'];kc[q['kind']]+=1;names[q['name']]+=1
    for k,c in ph.items(): print(k,{a:round(b/len(both),1) for a,b in c.items()})
    print('per task calls',{k:round(v/len(both),1) for k,v in kc.most_common()});print('per task sec',{k:round(v/len(both),1) for k,v in kd.most_common()});print(names.most_common(12))
