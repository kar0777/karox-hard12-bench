"""fg2 (prereg/fg3h.md) quality part: python -I fg2_unblind.py -> per reviewer mean mergeable B-A (B = --finish-after-green v2)
with bootstrap CI (10,000, seed 12), wins, and tests present per arm. Speed and solves come from fg2_eval.py."""
import json,os,random,statistics as S,collections
H=os.path.dirname(os.path.abspath(__file__));K=json.load(open(H+'/fg3h_blind_key.json',encoding='utf8'))
E=json.load(open(H+'/fg3h_eval.json',encoding='utf8'))
def ci(d):
    rng=random.Random(12);b=sorted(S.mean(rng.choice(d) for _ in d) for _ in range(10000));return S.mean(d),b[249],b[9749]
ok=True;bad=False
for rv in ('codex','neon'):
    d=[];w=collections.Counter()
    for l in open(H+f'/fg3h_blind_{rv}.jsonl',encoding='utf8'):
        if not l.strip(): continue
        r=json.loads(l);k=K[r['task']];s={k['X']:r['mergeable_X'],k['Y']:r['mergeable_Y']}
        d.append(s['karox6b']-s['karox6']);w[k[r['better']] if r['better'] in 'XY' else 'tie']+=1
    m,lo,hi=ci(d);ok&=m>=-0.3 and lo>=-0.5;bad|=hi<0
    print(f'{rv}: n={len(d)} wins {dict(w)} B-A {m:+.2f} [{lo:+.2f}, {hi:+.2f}]')
def has_test(t,a):
    p=E['trials'][t+'|'+a]['dir']+'/verifier/agent.diff'
    p=p if os.path.exists(p) else H+'/'+p
    return any(l.startswith('+++ b/') and ('test' in l.lower()) for l in open(p,encoding='utf8',errors='replace'))
for a in ('karox6','karox6b'):
    print(a,'patches with a test file:',sum(has_test(v['task'],a) for v in K.values()),'of',len(K))
print('quality:', 'REJECT (upper < 0)' if bad else 'holds for DEFAULT CANDIDATE' if ok else 'not enough for candidate')
