"""Unblind KaroX vs Codex blind review (kxc13 both-solved): python kxc13_unblind.py review.jsonl [...]"""
import json,sys,statistics as S,random,collections
import os;K=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kxc13_blind_key.json'),encoding='utf8'));win={}
for f in sys.argv[1:]:
    R=[json.loads(l) for l in open(f,encoding='utf8') if l.strip()];w=collections.Counter();d=[];m=collections.defaultdict(list)
    for r in R:
        k=K[r['task']];b=k[r['better']] if r['better'] in 'XY' else 'tie';w[b]+=1;win.setdefault(r['task'],[]).append(b)
        s={k['X']:r['mergeable_X'],k['Y']:r['mergeable_Y']};d.append(s['karox6']-s['codex']);m['karox6'].append(s['karox6']);m['codex'].append(s['codex'])
    rng=random.Random(12);b=sorted(S.mean(rng.choice(d) for _ in d) for _ in range(10000))
    print(f,'n',len(R),dict(w),'mergeable KaroX %.2f Codex %.2f diff %.2f [%.2f, %.2f]'%(S.mean(m['karox6']),S.mean(m['codex']),S.mean(d),b[249],b[9749]))
ag=[v[0] for v in win.values() if len(v)>1 and len(set(v))==1];print('agree',len(ag),'of',len(win),collections.Counter(ag))
