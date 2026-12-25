"""what the end stage buys: probe9 and check.py on the page before the read against the final one; own time against whole time"""
import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
B=Path('D:/mem1');(B/'pre').mkdir(exist_ok=True)
R=[('desk9','karox36-1'),('desk9','karox36-2'),('early','karox36-3'),('mem1','karox39-1'),('mem1','karox39-2')]
def rows(t):
    for r,n in R:
        d=Path(f'D:/{r}/art/desktop-{t}.{n}')
        if not (d/'info.json').exists():continue
        s=next((d/'sessions').iterdir());b=s/'before-fresh-read/index.html'
        yield n,d,b if b.exists() else None
def run(j):
    kind,t,n,f=j;o=B/f'pre/{kind}-{t}.{n}.json'
    if o.exists():return
    s={'p':'D:/desk9/probe9.py','c':'D:/проекты/bench-wt-codex/desktop/check.py'}[kind]
    r=subprocess.run([sys.executable,'-X','utf8',s,t,str(f)],capture_output=True,text=True,encoding='utf-8',stdin=subprocess.DEVNULL)
    l=[x for x in r.stdout.splitlines() if x.startswith('{')]
    if l:o.write_text(l[-1],encoding='utf-8')
    else:print(j,r.stderr[-200:])
def own(d):
    t0=None
    for l in (d/'events.jsonl').open(encoding='utf-8',errors='replace'):
        try:e=json.loads(l)
        except ValueError:continue
        if not e.get('ts'):continue
        t0=t0 or e['ts']
        if e['type']=='notice' and str(e.get('text')).startswith('a fresh read of'):return round(e['ts']-t0)
J=lambda p:json.loads(p.read_text(encoding='utf-8')) if p.exists() else None
for t in sys.argv[1:]:
    L=list(rows(t))
    with ThreadPoolExecutor(4) as x:list(x.map(run,[(k,t,n,b) for n,d,b in L if b for k in 'pc']))
    for n,d,b in L:
        w=J(d/'info.json')['seconds'];p0=J(B/f'pre/p-{t}.{n}.json');p1=J(B/f'prb/{t}.{n}.json');c0=J(B/f'pre/c-{t}.{n}.json')
        F=lambda p:{k for k,v in p['res'].items() if v is False}
        print(f'{t}.{n:10} own {own(d)} whole {w}',end=' ')
        if p0 and p1:print(f'| probes failed before {len(F(p0))} after {len(F(p1))} repaired {sorted(F(p0)-F(p1))} broken {sorted(F(p1)-F(p0))}',end=' ')
        if c0:print(f"| checks before {c0['passed']}/{c0['of']}",end='')
        print()
