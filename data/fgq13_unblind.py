"""fgq13 (prereg/fgq13.md): python -I fgq13_unblind.py  -> per reviewer B-A (B = --finish-after-green) on kxc13, and pooled with fag9r."""
import json,os,random,statistics as S,collections
H=os.path.dirname(os.path.abspath(__file__))
def diffs(review,keyf):
    K=json.load(open(keyf,encoding='utf8'));out=[];w=collections.Counter()
    for l in open(review,encoding='utf8'):
        if not l.strip(): continue
        r=json.loads(l);k=K[r['task']];s={k['X']:r['mergeable_X'],k['Y']:r['mergeable_Y']}
        out.append(s['karox6b']-s['karox6']);w[k[r['better']] if r['better'] in 'XY' else 'tie']+=1
    return out,w
def ci(d):
    rng=random.Random(12);b=sorted(S.mean(rng.choice(d) for _ in d) for _ in range(10000));return S.mean(d),b[249],b[9749]
ok=True;worse=False
for rv,old in (('codex','D:/review-fag9r-codex/review.jsonl'),('neon','D:/review-fag9r-neon/review.jsonl')):
    d,w=diffs(H+f'/fgq13_blind_{rv}.jsonl',H+'/fgq13_blind_key.json');m,lo,hi=ci(d)
    p,_=diffs(old,H+'/fag9r_blind_key.json');pm,plo,phi=ci(d+p)
    print(f'{rv}: kxc13 n={len(d)} wins {dict(w)} B-A {m:+.2f} [{lo:+.2f}, {hi:+.2f}] | pooled with fag9r n={len(d)+len(p)} {pm:+.2f} [{plo:+.2f}, {phi:+.2f}]')
    ok&=lo>=-0.5 and pm>=-0.3;worse|=hi<0
print('decision:','WORSE' if worse else 'ACCEPTABLE' if ok else 'UNCLEAR')
