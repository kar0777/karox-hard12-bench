import json,glob,pathlib
B0="D:/проекты/bench-wt-codex/"
key=json.load(open(B0+"data/fint2_key.json",encoding="utf-8"))
ids=[l.strip().split('/')[-1] for l in open(B0+"data/sets/fint2.txt") if l.strip()]
R=B=RR=BB=0
for n,k in enumerate(ids,1):
    rs=glob.glob(f"t{n}/jobs/*/*__*/result.json")
    if not rs: print("no result",n,k,"before",key[k]["solved_before"],key[k].get("p_correct")); continue
    d=pathlib.Path(rs[0]).parent; assert k.startswith(d.name.split("__")[0][:20]) or k in open(rs[0],encoding="utf-8").read(),(n,k,d.name)
    f=d/"verifier/reward.txt"; rw=float(f.read_text()); b=key[k]["solved_before"]; p=key[k].get("p_correct")
    if not b and rw==1: R+=1; RR+=p<80; print("repaired",k,p)
    if b and rw!=1: B+=1; BB+=p<80; print("broken",k,p)
print(R,B,RR,BB,"G",round(.3*R/19-.7*B/20,3),"below 80:",round(.3*RR/19-.7*BB/20,3))
