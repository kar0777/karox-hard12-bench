import json,random,sys
from pathlib import Path
rng=random.Random(261226); R=Path('D:/review-comp'); key={}
for n in range(10):
    f=Path(f'D:/early/comp/{n}.json')
    order=['full1','short','full2']; rng.shuffle(order)
    if not f.exists(): continue
    d=json.load(open(f,encoding='utf8'))
    if not all(k in d for k in order): continue
    q=R/f's{n}'; q.mkdir(parents=True,exist_ok=True); key[n]=dict(zip('ABC',order))
    for a,k in key[n].items(): (q/f'{a}.md').write_text(d[k]['text'],encoding='utf8')
    out=[]; c=0
    for l in open(d['path'],encoding='utf8'):
        r=json.loads(l)
        if r['kind']=='usage':
            if c==d['cut']: break
            c+=1
        elif r['kind']=='message':
            m=r['message']; out.append(f"\n### {m['role']}\n{m.get('content') or ''}")
            for t in m.get('tool_calls') or []: out.append(f"[call {t['name']}] {t['arguments']}")
    (q/'history.md').write_text('\n'.join(out),encoding='utf8')
Path('D:/early/comp/key.json').write_text(json.dumps(key)); print(key)
