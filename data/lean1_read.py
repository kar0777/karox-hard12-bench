"""python read.py DIR: lean1 by its rule. DIR holds the trial-* artifacts."""
import json,glob,sys,collections,math,random,re
D=sys.argv[1];A={'karox6':'b10','karox6b':'new'};T=collections.defaultdict(dict)
for f in glob.glob(D+'/trial-*/jobs/*/*/result.json'):
    r=json.load(open(f,encoding='utf-8'))
    if 'verifier_result' not in r: continue
    arm=A['karox6b' if 'karox6b' in json.dumps(r.get('agent_info')) else 'karox6'];e=r.get('agent_execution') or {}
    t=lambda k:__import__('datetime').datetime.fromisoformat(e[k].replace('Z','+00:00')).timestamp()
    T[r['task_name'].split('/')[-1]].setdefault(arm,{}).update(solved=((r.get('verifier_result') or {}).get('rewards') or {}).get('reward'),exc=str(r.get('exception_info'))[:160],s=t('finished_at')-t('started_at') if e.get('finished_at') else None,version=(r.get('agent_info') or {}).get('version'),dir=f)
for f in glob.glob(D+'/trial-*/audit*.jsonl'):
    for l in open(f,encoding='utf-8'):
        r=json.loads(l);x=T[r['task_id']].setdefault(A[r['harness']],{});ok=r['status']=='success'
        x['calls']=x.get('calls',0)+1;x['out']=x.get('out',0)+(r.get('output_tokens') or 0);x['in']=x.get('in',0)+(r.get('input_tokens') or 0);x['bad']=x.get('bad',0)+(not ok)
P=[];sol=collections.Counter()
for t,v in sorted(T.items()):
    a,b=v.get('b10',{}),v.get('new',{});good=all((x.get('exc')=='None' or 'exit 3' in str(x.get('exc'))) and x.get('out') and x.get('solved') is not None for x in(a,b))
    print(t[:44].ljust(45),'ok ' if good else 'BAD',*(f"{n}: {x.get('solved')} {x.get('out')} out {x.get('calls')} calls {round(x.get('s') or 0)} s bad {x.get('bad')}" for n,x in(('b10',a),('new',b))),'' if a.get('exc')==b.get('exc')=='None' else (a.get('exc'),b.get('exc')))
    if good: P.append((b['out']/a['out'],b['s']/a['s'],b['calls']/a['calls']));sol['b10']+=a['solved']>0;sol['new']+=b['solved']>0
random.seed(12);g=lambda L:math.exp(sum(map(math.log,L))/len(L))
print('valid pairs',len(P),'solves',dict(sol),{x.get('version') for v in T.values() for x in v.values()})
for i,n in enumerate(('output','seconds','calls')):
    L=[p[i] for p in P];B=sorted(g(random.choices(L,k=len(L))) for _ in range(10000));print(n,'new/b10',round(g(L),3),[round(B[249],3),round(B[9749],3)])
