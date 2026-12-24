import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
B=Path('D:/desk7');J=[(t,d.name) for t in sys.argv[1:] for d in sorted((B/'hunt'/t).iterdir()) if d.is_dir()]
def go(j):
    t,l=j;o=B/f'prb/{t}-{l}.json'
    if o.exists():return
    r=subprocess.run([sys.executable,'-X','utf8',str(B/'probe.py'),t,str(B/'hunt'/t/l/'index.html')],capture_output=True,text=True,encoding='utf-8',stdin=subprocess.DEVNULL)
    if r.stdout.strip():o.write_text(r.stdout.strip().splitlines()[-1],encoding='utf-8')
    else:print(j,r.stderr[-300:])
with ThreadPoolExecutor(4) as x:list(x.map(go,J))
for t in sys.argv[1:]:
    X={l:json.loads((B/f'prb/{t}-{l}.json').read_text(encoding='utf-8')) for q,l in J if q==t};names=list(next(iter(X.values()))['res'])
    print(t.ljust(62),*X)
    for n in names:print('  '+n.ljust(60),*({True:'.',False:'X',None:'-'}[X[l]['res'].get(n)] for l in X))
    print('  faults'.ljust(62),*(sum(v is False for v in X[l]['res'].values()) for l in X))
