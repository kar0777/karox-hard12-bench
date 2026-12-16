"""eff6 primary (prereg/eff6.md): per state mean reasoning tokens per condition; geo-mean ratios B/A, C/A over states, bootstrap 10k seed 12."""
import json,sys,math,random,collections,statistics as S
R=collections.defaultdict(lambda:collections.defaultdict(list))
rows=[json.loads(l) for l in open(sys.argv[1],encoding='utf8')]
for r in rows:
    v=r['reason_tokens'] if r['reason_tokens'] is not None else r['reason_chars']//4
    R[r['k'][0]][r['k'][2]].append(v)
print('rows',len(rows),'states',len(R),'max reasoning',max(r['reason_tokens'] or 0 for r in rows),'finish',collections.Counter(r['finish'] for r in rows))
for c in 'ABC':
    x=[v for s in R.values() for v in s[c]];print(c,'n',len(x),'mean %.0f median %.0f'%(S.mean(x),S.median(x)),'huge>=5k share %.2f'%(sum(v>=5000 for v in x)/len(x)),'zero %d'%sum(v==0 for v in x))
for c in 'BC':
    st=[s for s in R if R[s]['A'] and R[s][c]];lr=[math.log((S.mean(R[s][c])+50)/(S.mean(R[s]['A'])+50)) for s in st];n=len(st)
    rng=random.Random(12);b=sorted(math.exp(sum(lr[rng.randrange(n)] for _ in range(n))/n) for _ in range(10000))
    print(f'{c}/A states {n}: {math.exp(sum(lr)/n):.2f} [{b[249]:.2f}, {b[9749]:.2f}]')
# variance: within-state spread for A
sp=[(min(v),max(v)) for s in R.values() for v in [s['A']] if len(v)>=2]
print('A within-state min..max examples',sp[:8])
