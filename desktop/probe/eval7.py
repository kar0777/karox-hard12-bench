"""The verdict of data/prereg/desk7.md: checks, looks (two judges, a run at the limit = 0), faults, time."""
import json,re,statistics as st
from pathlib import Path
B=Path('D:/desk7');J=lambda p:json.loads(p.read_text(encoding='utf-8'));T=('invoice','gantt','solitaire','snowglobe');A=('karox31','claude_code');looks={}
for t in T:
    k=B/f'blind/key-{t}.json';n=B/f'scores/neon-{t}.md'
    if not(k.exists() and n.exists()):print('no looks for',t);continue
    k=J(k);c=J(B/f'scores/claude-{t}.json');n=json.loads([l for l in n.read_text(encoding='utf-8').splitlines() if l.startswith('{')][-1])
    for l,r in k.items():looks[r.replace('desktop-','')]=(c[l],n[l])
S={a:dict(chk=0,of=0,before=0,look=[],raw=[],sec=[],fault=[],fbefore=[]) for a in A}
for t in T:
    h=J(B/f'hunt/key-{t}.json') if (B/f'hunt/key-{t}.json').exists() else {};F={r:sum(v is False for v in J(B/f'prb/{t}-{l}.json')['res'].values()) for l,r in h.items()}
    for a in A:
        for i in '12':
            r=f'{t}.{a}-{i}';p=B/f'art/desktop-{r}/info.json'
            if not p.exists():print(r,'missing');continue
            x=J(p);s=S[a];lim=x['exit']=='time limit';l=looks.get(r);s['sec'].append(x['seconds']);line=[r.ljust(24),f"{x['seconds']:5} s",'LIMIT' if lim else '     ']
            if l:m=st.mean(l);s['raw'].append(m);s['look'].append(0 if lim else m);line.append(f'looks {l[0]}/{l[1]}')
            q=B/f'chk/{r}.json'
            if q.exists():
                c=J(q);s['chk']+=c['passed'];s['of']+=c['of'];b=B/f'chk/{r}.before.json';bp=J(b)['passed'] if b.exists() else c['passed'];s['before']+=bp;line.append(f"checks {bp}->{c['passed']}/{c['of']}" if b.exists() else f"checks {c['passed']}/{c['of']}")
            if r in F:s['fault'].append(F[r]);b=F.get(r+'.before');s['fbefore'].append(b);line.append(f'faults {b}->{F[r]}' if b is not None else f'faults {F[r]}')
            print(*line,sep='  ')
for a,s in S.items():print(a,'checks',s['before'],'->',s['chk'],'/',s['of'],'| looks by rule',round(st.mean(s['look']),2),'pages',round(st.mean(s['raw']),2),'| faults',s['fbefore'] if a=='karox31' else '',s['fault'],sum(s['fault']),'| mean s',round(st.mean(s['sec'])))
