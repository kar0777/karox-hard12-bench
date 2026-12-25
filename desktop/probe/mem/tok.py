"""Characters the model wrote per run, by kind: thinking, prose, tool arguments per tool. KaroX and Claude Code of desk9."""
import json,sys
from collections import Counter,defaultdict
from pathlib import Path
A=Path("D:/desk9/art")
def ev(p):
    for l in p.read_text(encoding="utf-8",errors="replace").splitlines():
        try: yield json.loads(l)
        except ValueError: pass
def karox(d):
    c=Counter();n=Counter()
    main=[f for f in d.glob("sessions/**/*.jsonl")]
    f=max(main,key=lambda p:p.stat().st_size)
    for e in ev(f):
        m=e.get("message") or {}
        if e.get("kind")=="message" and m.get("role")=="assistant":
            r=m.get("reasoning"); r=r if isinstance(r,str) else json.dumps(r,ensure_ascii=False) if r else ""
            c["think"]+=len(r); c["text"]+=len(m.get("content") or ""); n["steps"]+=1
            for t in m.get("tool_calls") or []:
                a=t.get("arguments"); a=a if isinstance(a,str) else json.dumps(a); c["arg:"+t["name"]]+=len(a); n[t["name"]]+=1
    return c,n
def cc(d):
    c=Counter();n=Counter();seen=set()
    for e in ev(d/"events.jsonl"):
        if e.get("type")!="assistant": continue
        for b in e["message"].get("content") or []:
            k=(e["message"].get("id"),b.get("type"),b.get("id") or (b.get("text") or b.get("thinking") or "")[:80])
            if k in seen: continue
            seen.add(k)
            if b["type"]=="thinking": c["think"]+=len(b.get("thinking") or "")
            elif b["type"]=="text": c["text"]+=len(b["text"])
            elif b["type"]=="tool_use": c["arg:"+b["name"]]+=len(json.dumps(b["input"],ensure_ascii=False)); n[b["name"]]+=1
        n["steps"]=len({k[0] for k in seen})
    return c,n
tot=defaultdict(list)
for d in sorted(A.iterdir()):
    k="cc" if "claude" in d.name else "karox"; c,n=(cc if k=="cc" else karox)(d); tot[k].append((c,n))
    print(d.name[8:],sum(c.values())//1000,"k chars |"," ".join(f"{x} {v//1000}k" for x,v in c.most_common(7)),"|",dict(n.most_common(7)))
for k,l in tot.items():
    s=sum((c for c,_ in l),Counter()); m=sum((n for _,n in l),Counter()); print(k,{x:round(v/len(l)/1000,1) for x,v in s.most_common(10)},{x:round(v/len(l),1) for x,v in m.most_common(9)})
