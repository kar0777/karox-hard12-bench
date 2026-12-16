"""Unblind fag9r blind review: python blind_unblind.py <review.jsonl> [...]"""
import json,sys,statistics as S,random
K=json.load(open('fag9r_blind_key.json',encoding='utf8'))
for f in sys.argv[1:]:
    R=[json.loads(l) for l in open(f,encoding='utf8') if l.strip()];w={'karox6':0,'karox6b':0,'tie':0};m={'karox6':[],'karox6b':[]};d=[]
    for r in R:
        k=K[r['task']];w[k[r['better']] if r['better'] in 'XY' else 'tie']+=1
        for L in 'XY': m[k[L]].append(r['mergeable_'+L])
        d.append({'karox6':r['mergeable_'+('X' if k['X']=='karox6' else 'Y')],'karox6b':r['mergeable_'+('X' if k['X']=='karox6b' else 'Y')]})
    diffs=[x['karox6b']-x['karox6'] for x in d];rng=random.Random(12);bs=sorted(S.mean(rng.choice(diffs) for _ in diffs) for _ in range(10000))
    print(f,'n',len(R),'better:',w,'| mergeable A %.2f B %.2f, B-A %.2f [%.2f, %.2f]'%(S.mean(m['karox6']),S.mean(m['karox6b']),S.mean(diffs),bs[249],bs[9749]))
