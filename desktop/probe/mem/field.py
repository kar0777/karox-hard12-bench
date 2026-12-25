"""Which field name does the free server read the earlier thinking from? Prompt tokens and recall of a secret word that stands only in the thinking."""
import json,subprocess,httpx,sys,time
key=subprocess.run(['powershell','-NoProfile','-Command',"[Environment]::GetEnvironmentVariable('FREEINFERENCE_API_KEY','User')"],capture_output=True,text=True,stdin=subprocess.DEVNULL).stdout.strip()
th="I plan the page. The code word I chose for the plan is MARZIPAN-47. "+"The header is blue, the grid has seven columns and the footer stays small. "*40
tools=[dict(type="function",function=dict(name="bash",description="Run a command",parameters=dict(type="object",properties=dict(command=dict(type="string")),required=["command"])))]
def msgs(fields):
    a=dict(role="assistant",content="",tool_calls=[dict(id="c1",type="function",function=dict(name="bash",arguments='{"command":"ls"}'))])
    for f in fields:a[f]=th
    return [dict(role="user",content="Pick a code word in your thinking, run ls, then tell me the code word you picked."),a,dict(role="tool",tool_call_id="c1",content="(empty folder)")]
for fields in ((),("reasoning",),("reasoning_content",),("reasoning","reasoning_content")):
    t=time.time()
    r=httpx.post("https://freeinference.org/v1/chat/completions",json=dict(model="glm-5.3-flash",reasoning_effort="low",max_tokens=1500,messages=msgs(fields),tools=tools),headers={"authorization":"Bearer "+key},timeout=60)
    if r.status_code!=200: print(fields,r.status_code,r.text[:300].replace(key,"***")); continue
    j=r.json(); m=j["choices"][0]["message"]
    print(fields,"prompt tokens",j["usage"]["prompt_tokens"],"answer",repr((m.get("content") or "")[:120]),"keys",[k for k in m if m[k]],round(time.time()-t),"s",flush=True)
