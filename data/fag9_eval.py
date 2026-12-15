"""fag9 primary per prereg: output-token ratio B/A (geo mean, bootstrap 10k seed 12), paired solves,
and where the finish notice fired. python fag9_eval.py fag9_run"""
import glob,json,math,os,random,re,sys
D=sys.argv[1]; T={}
for f in glob.glob(D+'/trial-*/jobs/**/result.json',recursive=True):
    j=json.load(open(f,encoding='utf8'))
    if 'task_name' not in j: continue
    arm=re.search(r'trial-c\d+-(\w+)',f).group(1); t=j['task_name'].split('/')[-1]
    a=j.get('agent_result') or {}
    T.setdefault(t,{})[arm]=dict(rew=(j['verifier_result']['rewards']['reward']),out=a.get('n_output_tokens') or 0,dir=os.path.dirname(f))
ts=sorted(t for t in T if len(T[t])==2); n=len(ts)
lr=[math.log(T[t]['karox6b']['out']/T[t]['karox6']['out']) for t in ts]
d=[T[t]['karox6b']['rew']-T[t]['karox6']['rew'] for t in ts]
rng=random.Random(12); br=[];bd=[]
for _ in range(10000):
    idx=[rng.randrange(n) for _ in range(n)]
    br.append(math.exp(sum(lr[i] for i in idx)/n)); bd.append(sum(d[i] for i in idx))
br.sort(); bd.sort()
print(f'tasks {n}; out-token ratio B/A {math.exp(sum(lr)/n):.3f} [{br[249]:.3f}, {br[9749]:.3f}]')
print(f'solves A {sum(T[t]["karox6"]["rew"] for t in ts):.0f}, B {sum(T[t]["karox6b"]["rew"] for t in ts):.0f}, diff {sum(d):+.0f} [{bd[249]:+.0f}, {bd[9749]:+.0f}]')
print('lost by B:',[t for t,x in zip(ts,d) if x<0],' gained:',[t for t,x in zip(ts,d) if x>0])
