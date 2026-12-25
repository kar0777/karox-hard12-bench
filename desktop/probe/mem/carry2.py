# Share of the thinking that shows up in the next request's input, per run set and field. Least squares: growth-args = a*think.
import json,sys,os,time
from collections import defaultdict
from pathlib import Path
T=time.time(); G=defaultdict(lambda:[0,0.0,0.0,0]); 
def one(f,tag):
    u=None;prev=None;ms="";n=0
    for l in f.open(encoding="utf-8",errors="replace"):
        try:e=json.loads(l)
        except ValueError:continue
        if e.get("kind")=="meta": ms=f"{e.get('provider')}/{e.get('model')}"
        if e.get("kind")=="usage": u=e["usage"]; continue
        m=e.get("message") or {}
        if e.get("kind")!="message": continue
        if m.get("role")=="assistant" and u:
            i=u.get("input_tokens") or 0
            if prev and prev[1]>=1500 and prev[3]=="ok" and i>prev[0]:
                g=G[(tag,ms,prev[2])]; g[0]+=1; g[1]+=min(max(i-prev[0]-prev[4],0),prev[1]*1.5); g[2]+=prev[1]
            r=m.get("reasoning") or ""; a=sum(len(str(t.get("arguments"))) for t in m.get("tool_calls") or [])+len(m.get("content") or "")
            out=u.get("output_tokens") or 0; th=out*len(r)/max(len(r)+a,1)
            prev=[i,th,(m.get("extra") or {}).get("reasoning_field") or "reasoning_content","ok",out-th]; u=None
        elif prev and m.get("role")=="tool": prev[4]+=len(str(m.get("content")))/3.6
        elif prev and m.get("role")=="user": prev[3]="user"
roots=[Path(p) for p in ("D:/desk4/art","D:/desk7/art","D:/desk9/art","D:/early/art")]
for r in roots:
    for f in r.glob("*karox*/sessions/**/*.jsonl"): one(f,r.parts[1])
D=Path("D:/проекты/bench-wt-codex/data")
for r in sorted(D.iterdir()):
    if not r.is_dir() or not any(x in r.name for x in sys.argv[1:]): continue
    k=0
    for dp,dn,fn in os.walk(r):
        if "sessions" in dp:
            for x in fn:
                if x.endswith(".jsonl") and k<6: one(Path(dp)/x,r.name); k+=1
        if k>=6 or time.time()-T>70: break
for k,g in sorted(G.items()): print(*k,"steps",g[0],"seen/written",round(g[1]/g[2],2))
print(round(time.time()-T),"s")
