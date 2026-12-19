"""tw13 per prereg: per-task tool seconds (sum of tool_finished durations, +10 s) geo ratio B/A with a paired
bootstrap, paired solves, validity as kxc13, early returns, plugin load failures, reasoning_check.
python tw13_eval.py run_dir [rerun_dir ...]  (later dirs replace earlier trials of the same task)"""
import glob,json,math,os,random,sys,collections,datetime as dt
T={}
iso=lambda s:dt.datetime.fromisoformat(s.replace('Z','+00:00'))
for f in [f for d in sys.argv[1:] for f in sorted(glob.glob(d+'/trial-*/jobs/**/result.json',recursive=True))]:
    j=json.load(open(f,encoding='utf8'))
    if 'task_name' not in j: continue
    arm=j['agent_info']['name'].replace('-hard12','');t=j['task_name'].split('/')[-1];a=j.get('agent_result') or {}
    rew=((j.get('verifier_result') or {}).get('rewards') or {}).get('reward')
    exc=(j.get('exception_info') or {}).get('exception_type') if j.get('exception_info') else None
    log=os.path.dirname(f)+'/agent/karox6.jsonl';tool=0.0;calls=0;early=0;loadfail=0;model=0.0;err=None;tlimit=False
    if os.path.exists(log):
        for l in open(log,encoding='utf8'):
            try:e=json.loads(l)
            except ValueError: continue
            y=e.get('type')
            if y=='tool_finished':
                tool+=(e.get('duration_ms') or 0)/1e3;calls+=1;o=e.get('output') or ''
                if 'KaroX stopped waiting' in o: early+=1
                if 'could not load its pytest watcher' in o: loadfail+=1
            elif y=='usage': model+=e.get('total_s') or 0
            elif y in('error','run_failed') : err=str(e)[:200]
            elif y=='run_finished' and str(e.get('reason','')).startswith('time limit'): tlimit=True
    sec=(iso(j['agent_execution']['finished_at'])-iso(j['agent_execution']['started_at'])).total_seconds() if j.get('agent_execution') and j['agent_execution'].get('finished_at') else 0
    # validity (kxc13): no verifier result, or an exception/provider error without a solve; a run that ended on the
    # agent's time limit is valid even if Harbor recorded an exception afterwards (fixed 2026-12-19)
    void=rew is None or (bool(exc) and rew!=1 and not tlimit) or not os.path.exists(log)
    T.setdefault(t,{})[arm]=dict(rew=rew,exc=exc,void=void,tool=tool,model=model,sec=sec,calls=calls,early=early,loadfail=loadfail,
        out=a.get('n_output_tokens') or 0,cost=a.get('cost_usd') or 0)
A,B='karox6','karox6b'
VOID=sorted(t for t in T if len(T[t])<2 or any(v['void'] for v in T[t].values()))
ts=sorted(t for t in T if t not in VOID);n=len(ts)
print('tasks seen',len(T),'valid',n,'void:',[(t,{a:v['exc'] for a,v in T[t].items() if v['void']}) for t in VOID])
if not n: sys.exit()
def boot(xs,f):
    rng=random.Random(12);r=[]
    for _ in range(10000):
        idx=[rng.randrange(n) for _ in range(n)];r.append(f([xs[i] for i in idx]))
    r.sort();return r[249],r[9749]
gm=lambda v:math.exp(sum(v)/len(v))
for key in('tool','sec','model','out','calls'):
    lr=[math.log((T[t][B][key]+10)/(T[t][A][key]+10)) for t in ts];lo,hi=boot(lr,gm)
    print(f'{key:6s} B/A {gm(lr):.3f} [{lo:.3f}, {hi:.3f}]   sum A {sum(T[t][A][key] for t in ts):.0f} B {sum(T[t][B][key] for t in ts):.0f}')
d=[T[t][B]['rew']-T[t][A]['rew'] for t in ts];lo,hi=boot(d,sum)
print(f'solves A {sum(T[t][A]["rew"] for t in ts):.0f} B {sum(T[t][B]["rew"] for t in ts):.0f} diff {sum(d):+.0f} [{lo:+.0f}, {hi:+.0f}]')
print('lost by B',[t for t,x in zip(ts,d) if x<0],'gained',[t for t,x in zip(ts,d) if x>0])
for a in(A,B): print(a,'early returns',sum(T[t][a]['early'] for t in ts),'in tasks',[t for t in ts if T[t][a]['early']],'plugin load failures',sum(T[t][a]['loadfail'] for t in ts))
rc=collections.defaultdict(collections.Counter);rows=collections.Counter()
for f in [f for d in sys.argv[1:] for f in glob.glob(d+'/trial-*/audit-*.jsonl')]:
    for l in open(f,encoding='utf8'):
        try:r=json.loads(l)
        except ValueError: continue
        if r.get('task_id')=='preflight': continue
        h=r.get('requested_alias','?').replace('hard12-','');rows[h,r.get('status')]+=1
        for k,v in (r.get('reasoning_check') or {}).items(): rc[h][k]+=v
for h in sorted(rc):
    c=rc[h];tot=c['match']+c['mismatch']+c['missing'];print('reasoning_check',h,dict(c),'missing %.2f%%'%(100*c['missing']/tot if tot else 0))
print('gateway rows',dict(rows))
json.dump(T,open(sys.argv[1]+'/tw13_pairs.json','w'),indent=0)
