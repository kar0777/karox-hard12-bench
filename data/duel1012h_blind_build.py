"""duel1012h blind review folders: karox6 vs claude-code on tasks both solved. python -I duel1012h_blind_build.py <out prefix> <first T>"""
import json,os,random,shutil,sys
H=os.path.dirname(os.path.abspath(__file__));E=json.load(open(H+'/duel1012h_eval.json',encoding='utf8'))
KEY=H+'/duel1012h_blind_key.json';key=json.load(open(KEY)) if os.path.exists(KEY) else {}
done={v['task'] for v in key.values()};OUT=sys.argv[1];n=int(sys.argv[2])-1;rng=random.Random(1012+n)
for t in E['valid']:
    a=E['trials'][t+'|karox6'];b=E['trials'][t+'|claude-code']
    if t in done or not(a['solved'] and b['solved']): continue
    da=a['dir']+'/verifier/agent.diff';db=b['dir']+'/verifier/agent.diff'
    if not(os.path.exists(da) and os.path.exists(db)): print('nodiff',t);continue
    n+=1;tid=f'T{n:02d}';flip=rng.random()<.5;X,Y=(db,da) if flip else (da,db)
    for sub in ('-neon',):
        o=OUT+sub+'/tasks/'+tid;os.makedirs(o,exist_ok=True)
        shutil.copy(H+'/../hard12_tasks/'+t+'/instruction.md',o+'/issue.md');shutil.copy(X,o+'/patch_X.diff');shutil.copy(Y,o+'/patch_Y.diff')
    key[tid]=dict(task=t,X='claude-code' if flip else 'karox6',Y='karox6' if flip else 'claude-code')
json.dump(key,open(KEY,'w'),indent=1);print('pairs now',len(key))
