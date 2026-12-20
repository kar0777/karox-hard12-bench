"""duel1012h quality: python -I duel1012h_unblind.py D:/review-duel1012h-neon/review.jsonl D:/review-duel1012h-neon2/review.jsonl
Gemini Neon only (user's choice). Mean mergeable KaroX - Claude Code with bootstrap CI (10,000, seed 12), wins,
and patches with a test file per arm."""
import json,os,random,statistics as S,collections,sys
H=os.path.dirname(os.path.abspath(__file__));K=json.load(open(H+'/duel1012h_blind_key.json',encoding='utf8'))
E=json.load(open(H+'/duel1012h_eval.json',encoding='utf8'))
d=[];w=collections.Counter();seen=set()
for f in sys.argv[1:]:
    for l in open(f,encoding='utf8'):
        if not l.strip(): continue
        r=json.loads(l);k=K[r['task']];seen.add(r['task']);s={k['X']:r['mergeable_X'],k['Y']:r['mergeable_Y']}
        d.append(s['karox6']-s['claude-code']);w[k[r['better']] if r['better'] in 'XY' else 'tie']+=1
rng=random.Random(12);b=sorted(S.mean(rng.choice(d) for _ in d) for _ in range(10000))
print(f'neon: n={len(d)} of {len(K)} (missing {sorted(set(K)-seen)}) wins {dict(w)} KaroX-CC {S.mean(d):+.2f} [{b[249]:+.2f}, {b[9749]:+.2f}]')
def has_test(t,a):
    p=E['trials'][t+'|'+a]['dir']+'/verifier/agent.diff';p=p if os.path.exists(p) else H+'/'+p
    return any(l.startswith('+++ b/') and 'test' in l.lower() for l in open(p,encoding='utf8',errors='replace'))
for a in ('karox6','claude-code'): print(a,'patches with a test file:',sum(has_test(v['task'],a) for v in K.values()),'of',len(K))
