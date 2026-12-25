import json,re,statistics as st
from pathlib import Path
C=json.loads(Path('scores/claude.json').read_text());A={}
for t in('calendar','seats','sequencer','carousel'):
    k=json.loads(Path(f'blind/key-{t}.json').read_text());V=[C[t]]
    for j in('n1','n2'):V.append(json.loads(re.findall(r'\{[^{}]*\}',Path(f'scores/{j}-{t}.md').read_text(encoding='utf-8'))[-1]))
    for l,n in sorted(k.items(),key=lambda x:x[1]):
        n=n.split('.')[1];s=[v[l] for v in V];print(t,n,s);a=n[:-2]+('-new' if n=='claude_code-3' else '')
        A.setdefault(a,{}).setdefault(t,[]).append((s[0],(s[1]+s[2])/2))
for a,d in A.items():
    c=st.mean(st.mean(x[0] for x in v) for v in d.values());n=st.mean(st.mean(x[1] for x in v) for v in d.values());print(a,'claude',round(c,2),'neon',round(n,2),'both',round((c+n)/2,2),{t:round(st.mean((x[0]+x[1])/2 for x in v),1) for t,v in d.items()})
