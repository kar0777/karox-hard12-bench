import json,collections,statistics as st,glob
S=collections.defaultdict(list)
for r,k in (('review-comp','key.json'),('review-comp2','key2.json')):
    key=json.load(open('D:/early/comp/'+k))
    for h in 'ab':
        for l in open(f'D:/{r}-{h}/result.jsonl',encoding='utf8'):
            if l.strip(): o=json.loads(l); S[o['case'][1:],key[o['case'][1:]][o['note']]].append((o['score'],len(o['wrong']),len(o['missing']),o['wrong'],o['missing'],r))
for c in map(str,range(10)): print(c,{k:[x[:3] for x in S[c,k]] for k in ('full1','full2','short')})
for i,n in enumerate(('score','wrong','missing')):
    m={k:st.mean(x[i] for c in map(str,range(10)) for x in S[c,k]) for k in ('full1','full2','short')}
    d=[st.mean(x[i] for x in S[c,'short'])-st.mean(x[i] for k in('full1','full2') for x in S[c,k]) for c in map(str,range(10))]
    print(n,{k:round(v,2) for k,v in m.items()},'short - full',round(st.mean(d),2),'per case',[round(x,1) for x in d])
for c in map(str,range(10)):
    for x in S[c,'short']:
        for w in x[3]: print(c,'WRONG',str(w)[:420])
        for w in x[4]: print(c,'MISSING',str(w)[:420])
import re
print('\nARTEFACTS')
env=re.compile(r'windows|git bash|store placeholder|not a git repo|no git repo|D:\\\\?pt',re.I); con=re.compile(r'constraint|benchmark tests|not to search online|search online|official LDBC IC6 query|reported repro|actual repro|failure scenario|issue repro docstring',re.I)
for k in ('full1','full2','short'):
    X=[x for c in map(str,range(10)) for x in S[c,k]]
    print(k,'wrong/note',sum(x[1] for x in X)/20,'of it environment',sum(bool(env.search(str(w))) for x in X for w in x[3])/20,'| missing/note',sum(x[2] for x in X)/20,'of it task text',sum(bool(con.search(str(w))) for x in X for w in x[4])/20)
