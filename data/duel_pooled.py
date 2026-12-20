"""Pooled KaroX vs Claude Code over several duel eval jsons. python -I duel_pooled.py a.json b.json"""
import json,math,random,sys
rows=[]
for f in sys.argv[1:]:
    T=json.load(open(f))['trials']
    for k in sorted({k.split('|')[0] for k in T}):
        a,b=T.get(k+'|karox6'),T.get(k+'|claude-code')
        if a and b and not a.get('void') and not b.get('void'): rows.append((a,b))
n=len(rows);random.seed(12)
d=[a['solved']-b['solved'] for a,b in rows]
bs=sorted(sum(random.choices(d,k=n)) for _ in range(10000))
print(f'n={n} solves karox {sum(a["solved"] for a,_ in rows)} cc {sum(b["solved"] for _,b in rows)} diff {sum(d)} [{bs[250]}, {bs[9749]}]')
for m in ('sec','cost','calls'):
    r=[math.log(a[m]/b[m]) for a,b in rows if a[m] and b[m]]
    random.seed(12);g=sorted(math.exp(sum(random.choices(r,k=len(r)))/len(r)) for _ in range(10000))
    print(f'{m} karox/cc {math.exp(sum(r)/len(r)):.2f} [{g[250]:.2f}, {g[9749]:.2f}]')
