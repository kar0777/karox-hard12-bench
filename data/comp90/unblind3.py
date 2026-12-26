import json,collections,statistics as st
S=collections.defaultdict(list); K=('full1','old','new')
for r in (1,2):
    key=json.load(open(f'D:/early/comp/v2key{r}.json'))
    for h in 'ab':
        for l in open(f'D:/review-c3-{r}{h}/result.jsonl',encoding='utf8'):
            if l.strip(): o=json.loads(l); c=o['case'][1:]; S[c,key[c][o['note']]].append((o['score'],len(o['wrong']),len(o['missing']),o['wrong'],o['missing']))
C=list(map(str,range(10)))
for c in C: print(c,{k:[x[:3] for x in S[c,k]] for k in K})
for i,n in enumerate(('score','wrong','missing')):
    v={k:[st.mean(x[i] for x in S[c,k]) for c in C] for k in K}
    print(n,{k:round(st.mean(x),2) for k,x in v.items()},'new-old',[round(a-b,1) for a,b in zip(v['new'],v['old'])],round(st.mean(a-b for a,b in zip(v['new'],v['old'])),2),'new-full',round(st.mean(a-b for a,b in zip(v['new'],v['full1'])),2))
print('\nNEW: missing/wrong')
for c in C:
    for x in S[c,'new']:
        for w in x[4]: print(c,'MISSING',str(w)[:260])
        for w in x[3]: print(c,'WRONG',str(w)[:260])
