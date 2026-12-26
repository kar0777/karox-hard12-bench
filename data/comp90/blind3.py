import json,random
from pathlib import Path
for r,seed in ((1,31),(2,997)):
    rng=random.Random(seed); key={}
    for n in range(10):
        order=['full1','old','new']; rng.shuffle(order); d=json.load(open(f'D:/early/comp/v2/{n}.json',encoding='utf8'))
        q=Path(f"D:/review-c3-{r}{'a' if n<5 else 'b'}/s{n}"); q.mkdir(parents=True,exist_ok=True); key[n]=dict(zip('ABC',order))
        for a,k in key[n].items(): (q/f'{a}.md').write_text(d[k]['text'],encoding='utf8')
        out=[]; c=0
        for l in open(d['path'],encoding='utf8'):
            x=json.loads(l)
            if x['kind']=='usage':
                if c==d['cut']: break
                c+=1
            elif x['kind']=='message':
                m=x['message']; out.append(f"\n### {m['role']}\n{m.get('content') or ''}")
                for t in m.get('tool_calls') or []: out.append(f"[call {t['name']}] {t['arguments']}")
        (q/'history.md').write_text('\n'.join(out),encoding='utf8')
    Path(f'D:/early/comp/v2key{r}.json').write_text(json.dumps(key))
