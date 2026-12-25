# KaroX desk9 runs: thinking characters and seconds by phase and by the action the step makes.
import json,sys
from collections import defaultdict
sys.argv=["x"]
exec(open("D:/early/tok.py",encoding="utf-8").read().split("tot=defaultdict")[0])
def args(t):
    a=t.get("arguments")
    try: return json.loads(a) if isinstance(a,str) else a or {}
    except ValueError: return {}
def label(m):
    cs=m.get("tool_calls") or []
    if not cs: return "none (final/answer)"
    t=cs[0]; a=args(t); n=t["name"]
    if n=="browser": return "browser:"+str(a.get("action"))
    return n
allk=defaultdict(lambda:[0,0,0.0]); allp=defaultdict(lambda:[0,0,0.0]); N=0; top=[]
for d in sorted(A.glob("*karox36*")):
    N+=1; f=max(d.glob("sessions/**/*.jsonl"),key=lambda p:p.stat().st_size)
    phase="1 before first write"; lat=0; users=0; ph=defaultdict(lambda:[0,0,0.0])
    for e in ev(f):
        if e.get("kind")=="usage": lat=e.get("total_s") or e.get("latency_s") or 0; continue
        m=e.get("message") or {}
        if e.get("kind")!="message": continue
        if m.get("role")=="user":
            users+=1
            if users>1: phase=f"{users+1} after note {users-1}: "+(m["content"] if isinstance(m["content"],str) else str(m["content"]))[:60].replace("\n"," ")
        if m.get("role")=="assistant":
            r=m.get("reasoning"); r=len(r if isinstance(r,str) else json.dumps(r) if r else "")
            l=label(m)
            for t,k in ((allk,l),(allp,phase[:2]),(ph,phase)):
                t[k][0]+=1; t[k][1]+=r; t[k][2]+=lat
            top.append((r,d.name[8:],l,phase[:2])); lat=0
            if phase[0]=="1" and any(t["name"] in("write",) for t in m.get("tool_calls") or []): phase="2 own work"
    print("##",d.name[8:]); [print(f"   {k[:75]:75} steps {v[0]:4} think {v[1]//1000:4}k model {v[2]:6.0f}s") for k,v in ph.items()]
for t in (allp,allk):
    print("== mean per run")
    for k,v in sorted(t.items(),key=lambda x:-x[1][1]): print(f"  {k:26} steps {v[0]/N:6.1f} think {v[1]/N/1000:6.1f}k per step {v[1]/v[0]:6.0f} model {v[2]/N:6.0f}s")
top.sort(reverse=True); s=sum(x[0] for x in top); c=0
for q in (10,40,100,200,400): print("biggest",q,"thoughts of",len(top),"=",round(sum(x[0] for x in top[:q])/s,2))
print(top[:25])
