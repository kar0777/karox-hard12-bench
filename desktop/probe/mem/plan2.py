# Thoughts before the first write: KaroX against Claude Code, every free desktop run at hand.
import json,sys,re
from pathlib import Path
sys.argv=["x"]
exec(open("D:/early/tok.py",encoding="utf-8").read().split("tot=defaultdict")[0])
def kx(d):
    fs=list(d.glob("sessions/**/*.jsonl"))
    if not fs: return
    f=max(fs,key=lambda p:p.stat().st_size); out=[]
    for e in ev(f):
        m=e.get("message") or {}
        if e.get("kind")=="message" and m.get("role")=="assistant":
            r=m.get("reasoning"); r=r if isinstance(r,str) else json.dumps(r) if r else ""
            cs=[t["name"] for t in m.get("tool_calls") or []]; out.append((r,cs,len(m.get("content") or "")))
            if "write" in cs: break
    return out
def cc(d):
    ms={};order=[]
    for e in ev(d/"events.jsonl"):
        if e.get("type")!="assistant" or e.get("parent_tool_use_id"): continue
        i=e["message"].get("id"); 
        if i not in ms: ms[i]=["",[],0]; order.append(i)
        for b in e["message"]["content"]:
            if b["type"]=="thinking": ms[i][0]+=b["thinking"]
            if b["type"]=="tool_use": ms[i][1].append(b["name"])
            if b["type"]=="text": ms[i][2]+=len(b["text"])
        if "Write" in ms[i][1]: break
    return [tuple(ms[i]) for i in order]
def grams(s): w=re.findall(r"\w+",s.lower()); return {tuple(w[i:i+3]) for i in range(len(w)-2)}
import statistics as st
R={}
for root in ("D:/desk9/art","D:/early/art","D:/desk7/art","D:/desk4/art"):
    p=Path(root)
    if not p.exists(): print("no",root); continue
    for d in sorted(p.iterdir()):
        try: o=(cc if (d/"events.jsonl").exists() and "claude" in d.name else kx)(d)
        except Exception as x: print(d.name,"ERR",repr(x)[:80]); continue
        if not o: continue
        k="cc" if "claude" in d.name else "karox"; tot=sum(len(x[0]) for x in o)
        big=sorted(o,key=lambda x:-len(x[0]))[:2]; ov=""
        if len(o)>1 and len(big[1][0])>5000:
            a,b=grams(big[0][0]),grams(big[1][0]); ov=f"shared 3-word {len(a&b)/min(len(a),len(b)):.2f}"
        R.setdefault((root[3:8],k),[]).append(tot)
        print(root[3:8],d.name[8:],f"{tot//1000}k"," | ".join(f"{len(x[0])//1000}k→{'+'.join(x[1]) or '-'}" for x in o),ov)
for k,v in R.items(): print(k,len(v),"mean",round(st.mean(v)/1000,1),"median",round(st.median(v)/1000,1))
