import json,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
E=Path('D:/early')
def go(f):
    o=E/'curve'/f'{f.parent.name}-{f.stem}.json'
    if o.exists():return
    try:r=subprocess.run([sys.executable,'-X','utf8','D:/проекты/bench-wt-codex/desktop/check.py',f.parent.name.split('.')[0],str(f)],capture_output=True,text=True,encoding='utf-8',stdin=subprocess.DEVNULL,timeout=400)
    except subprocess.TimeoutExpired:o.write_text('{"passed":-1,"of":0,"failed":["check timed out"]}');return
    l=[x for x in r.stdout.splitlines() if x.startswith('{')];o.write_text(l[-1] if l else json.dumps(dict(passed=0,of=0,failed=['check broke off: '+r.stderr.strip()[-150:]])),encoding='utf-8')
P=[f for t in('calendar','seats','sequencer') for d in sorted((E/'ver').glob(t+'*')) for f in sorted(d.glob('*.html'))]
READ={'calendar.karox36-1':847,'calendar.karox36-2':452,'seats.karox36-1':1167,'seats.karox36-2':1113,'sequencer.karox36-1':752,'sequencer.karox36-2':873}
Q=[]
for n,r in READ.items():
    l=[f for f in P if f.parent.name==n and int(f.stem.split('-')[1])<=r];Q+=[f for i,f in enumerate(l) if i%3==0 or i==len(l)-1]
if sys.argv[1:]!=['show']:
    P=Q;print(len(P),'versions',flush=True)
    with ThreadPoolExecutor(4) as x:list(x.map(go,P))
last=None
for f in P:
    o=E/'curve'/f'{f.parent.name}-{f.stem}.json'
    if not o.exists():continue
    x=json.loads(o.read_text(encoding='utf-8'));k=(f.parent.name,x['passed'])
    if k!=last:print(f.parent.name.ljust(22),f.stem.split('-')[1].rjust(5),'s',x['passed'],'/',x['of'],str(x['failed'])[:170] if len(x['failed'])<5 else '')
    last=k
