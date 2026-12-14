import json,collections,random,math,statistics as S
R=collections.defaultdict(dict)
for l in open('eff_probe.jsonl',encoding='utf8'):
    e=json.loads(l);t,p,s,c=e['k'];R[(t,p)].setdefault(c,[]).append(e)
R={k:v for k,v in R.items() if len(v)==4}
tasks=sorted({k[0] for k in R});print('states',len(R),'tasks',len(tasks))
for c in'ABCD':
    x=[e for v in R.values() for e in v[c]];print(c,'n',len(x),'mean out',round(S.mean(e['out'] for e in x)),'median',S.median(e['out'] for e in x),'mean sec',round(S.mean(e['sec'] for e in x),1),'reasoned',round(sum(e['reason']>0 for e in x)/len(x),2),'calls',round(S.mean(e['ncalls'] for e in x),2))
for c in'BCD':
    by=collections.defaultdict(lambda:[0,0,[]])
    for (t,p),v in R.items():
        a=S.mean(e['out'] for e in v['A']);b=S.mean(e['out'] for e in v[c]);by[t][0]+=a;by[t][1]+=b;by[t][2].append(math.log(b/a))
    rng=random.Random(12);bs=[];bt=[]
    for _ in range(10000):
        d=[by[x] for x in rng.choices(tasks,k=len(tasks))];l=[q for z in d for q in z[2]];bs.append(math.exp(sum(l)/len(l)));bt.append(sum(z[1] for z in d)/sum(z[0] for z in d))
    bs.sort();bt.sort();l=[q for z in by.values() for q in z[2]]
    print(c,'/A geo %.2f [%.2f,%.2f]'%(math.exp(sum(l)/len(l)),bs[249],bs[9749]),'total %.2f [%.2f,%.2f]'%(sum(z[1] for z in by.values())/sum(z[0] for z in by.values()),bt[249],bt[9749]))
