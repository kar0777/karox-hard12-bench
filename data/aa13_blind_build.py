"""A/A check of the blind review guard: karox6 (b8.dev2, kxc13 run) vs karox6 (b8.dev2, tw13 run), same tasks, lane, wheel, flags.
python -I aa13_blind_build.py <out prefix>  (reads kxc13_eval.json and tw13_run; writes aa13_blind_key.json)"""
import glob,json,os,random,shutil,sys
H=os.path.dirname(os.path.abspath(__file__));E=json.load(open(H+'/kxc13_eval.json',encoding='utf8'));TW={}
for f in glob.glob(H+'/tw13_run/trial-*/jobs/**/result.json',recursive=True):
    j=json.load(open(f,encoding='utf8'))
    if 'task_name' not in j or j['agent_info']['name'].replace('-hard12','')!='karox6': continue
    rew=((j.get('verifier_result') or {}).get('rewards') or {}).get('reward')
    if rew==1 and not j.get('exception_info'): TW[j['task_name'].split('/')[-1]]=os.path.dirname(f)
key={};n=0;rng=random.Random(1414)
for t in sorted(E['valid']):
    a=E['trials'][t+'|karox6']
    if not a['solved'] or t not in TW: continue
    da=a['dir']+'/verifier/agent.diff';db=TW[t]+'/verifier/agent.diff'
    if not os.path.exists(da): da=H+'/'+da
    if not(os.path.exists(da) and os.path.exists(db)): print('nodiff',t);continue
    n+=1;tid=f'T{n:02d}';flip=rng.random()<.5;X,Y=(db,da) if flip else (da,db)
    for sub in ('-codex','-neon'):
        o=sys.argv[1]+sub+'/tasks/'+tid;os.makedirs(o,exist_ok=True)
        shutil.copy(H+'/../hard12_tasks/'+t+'/instruction.md',o+'/issue.md');shutil.copy(X,o+'/patch_X.diff');shutil.copy(Y,o+'/patch_Y.diff')
    key[tid]=dict(task=t,X='tw' if flip else 'kxc',Y='kxc' if flip else 'tw')
json.dump(key,open(H+'/aa13_blind_key.json','w'),indent=1);print('pairs',len(key))
