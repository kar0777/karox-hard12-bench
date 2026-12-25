# User messages KaroX puts into a running turn: how many, which kinds, and how much thinking stood before them.
import json,sys
from collections import defaultdict
sys.argv=["x"]
exec(open("D:/early/tok.py",encoding="utf-8").read().split("tot=defaultdict")[0])
from pathlib import Path
for root in ("D:/desk9/art","D:/early/art"):
  for d in sorted(Path(root).glob("*karox*")):
    f=max(d.glob("sessions/**/*.jsonl"),key=lambda p:p.stat().st_size); th=0;out=[];n=0
    for e in ev(f):
        m=e.get("message") or {}
        if e.get("kind")!="message": continue
        if m.get("role")=="assistant": th+=len(m.get("reasoning") or ""); n+=1
        if m.get("role")=="user" and n: out.append(f"step {n} after {th//4000}k tok: {(m.get('meta') or {}).get('kind')} {str(m.get('content'))[:45]!r}")
    print(d.name[8:],n,"steps",len(out),"notes"); [print("    ",x) for x in out[:6]]
