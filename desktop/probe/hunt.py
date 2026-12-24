# blind fault hunt: python hunt.py prepare|run TASK
import json,random,shutil,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
B=Path('D:/desk7');H=B/'hunt';task=sys.argv[2]
if sys.argv[1]=='prepare':
    P=[(d.name[8:],d/'result.html') for d in sorted((B/'art').glob(f'desktop-{task}.*'))]
    P+=[(d.name[8:]+'.before',next(d.glob('sessions/*/before-fresh-read/**/index.html'))) for d in sorted((B/'art').glob(f'desktop-{task}.karox31-*')) if list(d.glob('sessions/*/before-fresh-read/**/index.html'))]
    random.SystemRandom().shuffle(P);key={}
    for i,(n,f) in enumerate(P):
        d=H/task/chr(65+i);d.mkdir(parents=True,exist_ok=False);shutil.copy(f,d/'index.html');shutil.copy(f'D:/проекты/bench-wt-codex/desktop/tasks/{task}.md',d/'TASK.md');key[chr(65+i)]=n
    (H/f'key-{task}.json').write_text(json.dumps(key));print(len(P),'pages')
else:
    def go(d):
        o=H/f'{task}-{d.name}.md'
        if o.exists() and o.stat().st_size>5: return f'{d.name} done before'
        r=subprocess.run([sys.executable,str(Path.home()/'.claude/skills/delegate/scripts/delegate.py'),'run','--cli','agy','--model','Gemini Neon','--effort','high','--cwd',str(d),'--prompt-file',str(B/'hunt-prompt.txt'),'--out',str(o),'--label',f'desk7 hunt {task} {d.name}','--timeout','900','--readonly'],capture_output=True,text=True,encoding='utf-8',stdin=subprocess.DEVNULL)
        return d.name+' '+(r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1]
    with ThreadPoolExecutor(3) as x:
        for l in x.map(go,sorted(p for p in (H/task).iterdir() if p.is_dir())): print(l,flush=True)
