# Does the next request carry the thinking? prompt tokens step k+1 - step k against the output tokens of step k.
import json,sys
from pathlib import Path
sys.argv=["x"]
exec(open("D:/early/tok.py",encoding="utf-8").read().split("tot=defaultdict")[0])
for d in sorted(Path("D:/desk9/art").iterdir())+sorted(Path("D:/early/art").iterdir()):
    if "karox" not in d.name: continue
    f=max(d.glob("sessions/**/*.jsonl"),key=lambda p:p.stat().st_size); rows=[];u=None
    for e in ev(f):
        if e.get("kind")=="usage": u=e["usage"]; continue
        m=e.get("message") or {}
        if m.get("role")=="assistant" and u:
            r=m.get("reasoning") or ""; rows.append((u,len(r),sum(len(str(t.get("arguments"))) for t in m.get("tool_calls") or [])+len(m.get("content") or ""),(m.get("extra") or {}).get("reasoning_field"))); u=None
    if d.name.endswith("calendar.karox36-1"): print(rows[0][0])
    s=[]
    for (u,r,a,x),(v,*_) in list(zip(rows,rows[1:]))[:4]:
        g=lambda z:z.get("prompt_tokens",z.get("input_tokens",0)) or 0
        s.append(f"in {g(u)}→{g(v)} (+{g(v)-g(u)}) think~{r//4}tok args~{a//4}tok out {u.get('completion_tokens',u.get('output_tokens'))}")
    print(d.name[8:],x,"\n    "+"\n    ".join(s))
