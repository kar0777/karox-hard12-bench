"""tw13 (prereg/tw13.md) patch-quality guard: python -I tw13_unblind.py -> per reviewer mergeable B-A (B = --test-watch).
Guard fails if either reviewer's 95% CI is entirely below 0."""
import json,os,random,statistics as S,collections
H=os.path.dirname(os.path.abspath(__file__));K=json.load(open(H+'/tw13_blind_key.json',encoding='utf8'))
def ci(d):
    rng=random.Random(12);b=sorted(S.mean(rng.choice(d) for _ in d) for _ in range(10000));return S.mean(d),b[249],b[9749]
fail=False
for rv in ('codex','neon'):
    d=[];w=collections.Counter()
    for l in open(H+f'/tw13_blind_{rv}.jsonl',encoding='utf8'):
        if not l.strip(): continue
        r=json.loads(l);k=K[r['task']];s={k['X']:r['mergeable_X'],k['Y']:r['mergeable_Y']}
        d.append(s['karox6b']-s['karox6']);w[k[r['better']] if r['better'] in 'XY' else 'tie']+=1
    m,lo,hi=ci(d);fail|=hi<0
    print(f'{rv}: n={len(d)} wins {dict(w)} B-A {m:+.2f} [{lo:+.2f}, {hi:+.2f}]')
print('quality guard:','FAIL' if fail else 'HOLDS')
