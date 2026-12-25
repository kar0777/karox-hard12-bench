# the second look over all runs that had one: seconds, claim or nothing, and did the page change after it
import json
from pathlib import Path
tot=0;N=0;C=0
for root in ("D:/desk9/art","D:/early/art","D:/mem1/art"):
  for d in sorted(Path(root).glob("*karox*")):
    t0=None;a=None;claim=None;ed=0;args={};first_end=None
    for l in (d/"events.jsonl").open(encoding="utf-8",errors="replace"):
        try:e=json.loads(l)
        except ValueError:continue
        if not e.get("ts"):continue
        t0=t0 or e["ts"];s=round(e["ts"]-t0);x=str(e.get("text"))
        if e["type"]=="notice" and x.startswith("a second look"):a=s
        if e["type"]=="notice" and x.startswith("Your last changes may"):claim=(s,x)
        if e["type"]=="tool_started":args[e["call_id"]]=e
        if claim and e["type"]=="tool_finished" and not e["is_error"] and args[e["call_id"]]["name"] in("edit","write"):ed+=1
    if a is None:continue
    N+=1;tot+=s-a;C+=claim is not None
    print(d.name[8:],"at",a,"end",s,"cost",s-a,"s |","edits after it",ed,"|",(claim[1][330:330+420].replace("\n"," ") if claim else "nothing worse"))
print("runs",N,"claims",C,"mean cost",round(tot/N))
