"""rt1 + rt1r pooled (prereg/rt1.md addendum): solves, time, cost, and Neon B-A. python -I rt1_pooled.py <rt1 reviews...> -- <rt1r reviews...>"""
import json,math,os,random,statistics as S,sys
H=os.path.dirname(os.path.abspath(__file__))
rows=[]
for n in ('rt1','rt1r'):
    E=json.load(open(H+f'/{n}_eval.json'));T=E['trials']
    rows+=[(T[t+'|karox6b'],T[t+'|karox6']) for t in E['valid']]
d=[b['solved']-a['solved'] for b,a in rows];random.seed(12);bs=sorted(sum(random.choices(d,k=len(d))) for _ in range(10000))
print(f'n={len(rows)} solves B {sum(b["solved"] for b,_ in rows)} A {sum(a["solved"] for _,a in rows)} diff {sum(d)} [{bs[250]}, {bs[9749]}]')
for m in ('sec','cost','calls'):
    r=[math.log(b[m]/a[m]) for b,a in rows if a[m] and b[m]];random.seed(12)
    g=sorted(math.exp(sum(random.choices(r,k=len(r)))/len(r)) for _ in range(10000));print(f'{m} B/A {math.exp(sum(r)/len(r)):.2f} [{g[250]:.2f}, {g[9749]:.2f}]')
args=sys.argv[1:];i=args.index('--') if '--' in args else len(args);sets=[('rt1',args[:i]),('rt1r',args[i+1:])]
q=[]
for n,files in sets:
    if not files: continue
    K=json.load(open(H+f'/{n}_blind_key.json',encoding='utf8'))
    for f in files:
        for l in open(f,encoding='utf8'):
            if l.strip():
                r=json.loads(l);k=K[r['task']];s={k['X']:r['mergeable_X'],k['Y']:r['mergeable_Y']};q.append(s['karox6b']-s['karox6'])
if q:
    rng=random.Random(12);b=sorted(S.mean(rng.choice(q) for _ in q) for _ in range(10000));print(f'neon pooled n={len(q)} B-A {S.mean(q):+.2f} [{b[249]:+.2f}, {b[9749]:+.2f}]')
