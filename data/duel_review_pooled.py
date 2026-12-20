"""Pooled Neon review KaroX-CC over duel13h + duel1012h. python -I duel_review_pooled.py"""
import json,os,random,statistics as S
H=os.path.dirname(os.path.abspath(__file__))
sets=[('duel13h',['D:/review-duel13h-neon/review.jsonl','D:/review-duel13h-neon2/review.jsonl']),
      ('duel1012h',['D:/review-d1012-neon/review.jsonl','D:/review-d1012b-neon/review.jsonl'])]
d=[]
for name,files in sets:
    K=json.load(open(H+f'/{name}_blind_key.json',encoding='utf8'))
    for f in files:
        for l in open(f,encoding='utf8'):
            if l.strip():
                r=json.loads(l);k=K[r['task']];s={k['X']:r['mergeable_X'],k['Y']:r['mergeable_Y']};d.append(s['karox6']-s['claude-code'])
rng=random.Random(12);b=sorted(S.mean(rng.choice(d) for _ in d) for _ in range(10000))
print(f'pooled n={len(d)} KaroX-CC {S.mean(d):+.2f} [{b[249]:+.2f}, {b[9749]:+.2f}]; KaroX better {sum(x>0 for x in d)}, CC better {sum(x<0 for x in d)}, equal {sum(x==0 for x in d)}')
