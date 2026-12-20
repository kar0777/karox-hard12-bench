"""rt1 quality (prereg/rt1hg.md): python -I rt1_unblind.py <review.jsonl>... -> Neon mean mergeable B-A (B = dev8 regression test)
with bootstrap CI (10,000, seed 12), wins, and patches with a test file per arm (all valid solved trials and review pairs)."""
import json,os,random,statistics as S,collections,sys
H=os.path.dirname(os.path.abspath(__file__));K=json.load(open(H+'/rt1hg_blind_key.json',encoding='utf8'))
E=json.load(open(H+'/rt1hg_eval.json',encoding='utf8'))
d=[];w=collections.Counter();seen=set()
for f in sys.argv[1:]:
    for l in open(f,encoding='utf8'):
        if not l.strip(): continue
        r=json.loads(l);k=K[r['task']];seen.add(r['task']);s={k['X']:r['mergeable_X'],k['Y']:r['mergeable_Y']}
        d.append(s['karox6b']-s['karox6']);w[k[r['better']] if r['better'] in 'XY' else 'tie']+=1
rng=random.Random(12);b=sorted(S.mean(rng.choice(d) for _ in d) for _ in range(10000));m,lo,hi=S.mean(d),b[249],b[9749]
print(f'neon: n={len(d)} of {len(K)} (missing {sorted(set(K)-seen)}) wins {dict(w)} B-A {m:+.2f} [{lo:+.2f}, {hi:+.2f}]')
def has_test(t,a):
    p=E['trials'][t+'|'+a]['dir']+'/verifier/agent.diff';p=p if os.path.exists(p) else H+'/'+p
    return os.path.exists(p) and any(l.startswith('+++ b/') and 'test' in l.lower() for l in open(p,encoding='utf8',errors='replace'))
for a in ('karox6','karox6b'):
    print(a,'review pairs with a test file:',sum(has_test(v['task'],a) for v in K.values()),'of',len(K),
          '| all solved trials:',sum(has_test(t,a) for t in E['valid'] if E['trials'][t+'|'+a]['solved']),'of',sum(E['trials'][t+'|'+a]['solved'] for t in E['valid']))
print('quality:','REJECT (upper < 0)' if hi<0 else 'meets ADOPT (mean >= +0.3, lower > 0)' if m>=0.3 and lo>0 else 'not enough for ADOPT')
