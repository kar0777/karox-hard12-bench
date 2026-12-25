import json,subprocess,httpx,time
key=subprocess.run(['powershell','-NoProfile','-Command',"[Environment]::GetEnvironmentVariable('OPENROUTER_API_KEY','User')"],capture_output=True,text=True,stdin=subprocess.DEVNULL).stdout.strip()
src=open("D:/early/field.py",encoding="utf-8").read(); exec(src[src.index("th="):src.index("for fields")])
ms=[m for m in httpx.get("https://openrouter.ai/api/v1/models",timeout=20).json()["data"] if m["id"].endswith(":free") and "reasoning" in m.get("supported_parameters",[]) and "tools" in m.get("supported_parameters",[])]
print([m["id"] for m in ms]); T=time.time()
for m in ms[:4]:
    for fields in ((),("reasoning",),("reasoning_content",),("reasoning","reasoning_content")):
        if time.time()-T>80: break
        try:r=httpx.post("https://openrouter.ai/api/v1/chat/completions",json=dict(model=m["id"],max_tokens=300,messages=msgs(fields),tools=tools),headers={"authorization":"Bearer "+key},timeout=25)
        except Exception as x: print(m["id"],fields,type(x).__name__); break
        if r.status_code!=200: print(m["id"],fields,r.status_code,r.text[:160].replace(key,"***")); break
        j=r.json(); print(m["id"],fields,j.get("provider"),(j.get("usage") or {}).get("prompt_tokens"),repr(((j.get("choices") or [{}])[0].get("message",{}).get("content") or "")[:70]),flush=True)
