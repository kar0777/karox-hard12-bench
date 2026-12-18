"""Build blind review folders for tw13: karox6b (--test-watch) vs karox6 on valid tasks both solved.
python -I tw13_blind_build.py <out prefix> <first T number> run_dir [rerun_dir ...]
(later dirs replace earlier trials of a task; appends to tw13_blind_key.json; skips tasks already keyed)"""
import glob,json,os,random,shutil,sys
H=os.path.dirname(os.path.abspath(__file__));KEY=H+'/tw13_blind_key.json'
key=json.load(open(KEY)) if os.path.exists(KEY) else {}
OUT=sys.argv[1];n=int(sys.argv[2])-1;rng=random.Random(1313+n);T={}
for d in sys.argv[3:]:
    for f in sorted(glob.glob(d+'/trial-*/jobs/**/result.json',recursive=True)):
        j=json.load(open(f,encoding='utf8'))
        if 'task_name' not in j: continue
        arm=j['agent_info']['name'].replace('-hard12','');t=j['task_name'].split('/')[-1]
        rew=((j.get('verifier_result') or {}).get('rewards') or {}).get('reward')
        exc=(j.get('exception_info') or {}).get('exception_type') if j.get('exception_info') else None
        void=rew is None or (bool(exc) and rew!=1) or not os.path.exists(os.path.dirname(f)+'/agent/karox6.jsonl')
        T.setdefault(t,{})[arm]=dict(dir=os.path.dirname(f),rew=rew,void=void)
done={v['task'] for v in key.values()}
for t in sorted(T):
    p=T[t]
    if t in done or len(p)<2 or any(v['void'] for v in p.values()) or not(p['karox6']['rew']==1 and p['karox6b']['rew']==1): continue
    da=p['karox6']['dir']+'/verifier/agent.diff';db=p['karox6b']['dir']+'/verifier/agent.diff'
    if not(os.path.exists(da) and os.path.exists(db)): print('nodiff',t);continue
    n+=1;tid=f'T{n:02d}';flip=rng.random()<.5;X,Y=(db,da) if flip else (da,db)
    for sub in ('-codex','-neon'):
        o=OUT+sub+'/tasks/'+tid;os.makedirs(o,exist_ok=True)
        shutil.copy(H+'/../hard12_tasks/'+t+'/instruction.md',o+'/issue.md');shutil.copy(X,o+'/patch_X.diff');shutil.copy(Y,o+'/patch_Y.diff')
    key[tid]=dict(task=t,X='karox6b' if flip else 'karox6',Y='karox6' if flip else 'karox6b')
json.dump(key,open(KEY,'w'),indent=1);print('pairs now',len(key))
