"""probe9 on every page of the tasks: dev36 (desk9, early1), dev39, Claude Code (desk9, now). new pages only"""
import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
B=Path('D:/mem1')
def pages(t):
    for r,ns in (('early/art','karox36-3'),('desk9/art','karox36-1 karox36-2 claude_code-1 claude_code-2'),('mem1/art','karox39-1 karox39-2 claude_code-3')):
        for n in ns.split():
            f=Path(f'D:/{r}/desktop-{t}.{n}/result.html')
            if f.exists():yield n,f
def go(j):
    t,n,f=j;o=B/f'prb/{t}.{n}.json'
    if o.exists():return
    r=subprocess.run([sys.executable,'-X','utf8','D:/desk9/probe9.py',t,str(f)],capture_output=True,text=True,encoding='utf-8',stdin=subprocess.DEVNULL)
    if r.stdout.strip():o.write_text(r.stdout.strip().splitlines()[-1],encoding='utf-8')
    else:print(t,n,r.stderr[-300:])
J=[(t,n,f) for t in sys.argv[1:] for n,f in pages(t)]
with ThreadPoolExecutor(4) as x:list(x.map(go,J))
O=['karox36-1','karox36-2','karox36-3','karox39-1','karox39-2','claude_code-1','claude_code-2','claude_code-3']
for t in sys.argv[1:]:
    X={n:json.loads((B/f'prb/{t}.{n}.json').read_text(encoding='utf-8')) for n in O if (B/f'prb/{t}.{n}.json').exists()}
    print(t.ljust(62),*(n.replace('claude_code','cc').replace('karox','k').ljust(4) for n in X))
    for n in next(iter(X.values()))['res']:print('  '+n[:60].ljust(60),*({True:'.',False:'X',None:'-'}[X[l]['res'].get(n)].ljust(4) for l in X))
    print('  faults'.ljust(62),*(str(sum(v is False for v in X[l]['res'].values())).ljust(4) for l in X))
