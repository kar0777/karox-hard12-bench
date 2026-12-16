"""fag9r per prereg: arm from agent_info (side-by-side jobs), token ratio B/A, paired solves, notices,
reasoning_check per arm from the gateway audit. python fag9r_eval.py fag9r_run [rerun_dir ...]
Later dirs replace earlier trials of the same task; a task with an exception in either arm (void) is excluded."""
import glob,json,math,os,random,sys,collections
D=sys.argv[1];T={};X=collections.Counter()
for f in [f for d in sys.argv[1:] for f in sorted(glob.glob(d+'/trial-*/jobs/**/result.json',recursive=True))]:
    j=json.load(open(f,encoding='utf8'))
    if 'task_name' not in j: continue
    arm=j['agent_info']['name'].replace('-hard12','');t=j['task_name'].split('/')[-1];a=j.get('agent_result') or {}
    exc=bool(j.get('exception_info'))
    log=os.path.dirname(f)+'/agent/karox6.jsonl';nt=0
    if os.path.exists(log):
        for l in open(log,encoding='utf8'):
            if '"notice"' in l and 'finish_after_green' in l: nt+=1
    T.setdefault(t,{})[arm]=dict(exc=exc,rew=((j.get('verifier_result') or {}).get('rewards') or {}).get('reward'),out=a.get('n_output_tokens') or 0,cost=a.get('cost_usd') or 0,notice=nt,
        sec=(lambda s,e:(__import__('datetime').datetime.fromisoformat(e.replace('Z','+00:00'))-__import__('datetime').datetime.fromisoformat(s.replace('Z','+00:00'))).total_seconds())(j['agent_execution']['started_at'],j['agent_execution']['finished_at']) if j.get('agent_execution') else 0)
VOID=sorted(t for t in T if any(v['exc'] for v in T[t].values()))
print('tasks seen',len(T),'complete pairs',sum(len(v)==2 for v in T.values()),'void (excluded):',VOID)
ts=sorted(t for t in T if t not in VOID and len(T[t])==2 and all(T[t][a]['rew'] is not None and T[t][a]['out'] for a in('karox6','karox6b')));n=len(ts)
lr=[math.log(T[t]['karox6b']['out']/T[t]['karox6']['out']) for t in ts];d=[T[t]['karox6b']['rew']-T[t]['karox6']['rew'] for t in ts]
rng=random.Random(12);br=[];bd=[]
for _ in range(10000):
    idx=[rng.randrange(n) for _ in range(n)];br.append(math.exp(sum(lr[i] for i in idx)/n));bd.append(sum(d[i] for i in idx))
br.sort();bd.sort()
print(f'valid {n}; out-token ratio B/A {math.exp(sum(lr)/n):.3f} [{br[249]:.3f}, {br[9749]:.3f}]')
print(f'solves A {sum(T[t]["karox6"]["rew"] for t in ts):.0f}, B {sum(T[t]["karox6b"]["rew"] for t in ts):.0f}, diff {sum(d):+.0f} [{bd[249]:+.0f}, {bd[9749]:+.0f}]')
print('lost by B:',[t for t,x in zip(ts,d) if x<0],' gained:',[t for t,x in zip(ts,d) if x>0])
for a in('karox6','karox6b'):
    print(a,'notice tasks',sum(T[t][a]['notice']>0 for t in ts),'agent min %.0f'%(sum(T[t][a]['sec'] for t in ts)/60),'cost $%.2f'%sum(T[t][a]['cost'] for t in ts),'out tok',sum(T[t][a]['out'] for t in ts))
rc=collections.defaultdict(collections.Counter);rows=collections.Counter()
for f in [f for d in sys.argv[1:] for f in glob.glob(d+'/trial-*/audit-*.jsonl')]:
    for l in open(f,encoding='utf8'):
        try:r=json.loads(l)
        except ValueError: continue
        if r.get('task_id')=='preflight': continue
        h=r.get('requested_alias','?').replace('hard12-','');rows[h,r.get('status')]+=1
        for k,v in (r.get('reasoning_check') or {}).items(): rc[h][k]+=v
for h in sorted(rc): 
    c=rc[h];tot=c['match']+c['mismatch']+c['missing']
    print('reasoning_check',h,dict(c),'missing share %.2f%%'%(100*c['missing']/tot if tot else 0))
print('gateway rows',dict(rows))
json.dump({t:T[t] for t in T},open(D+'/fag9r_pairs.json','w'),indent=0)
