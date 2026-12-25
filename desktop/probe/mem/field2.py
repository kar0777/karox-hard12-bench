"""Is the thinking of the running turn still seen once a user message (a harness note) follows it?"""
import json,subprocess,httpx,time
src=open("D:/early/field.py",encoding="utf-8").read(); exec(src[src.index("key="):src.index("for fields")])
def ask(name,ms,**kw):
    r=httpx.post("https://freeinference.org/v1/chat/completions",json=dict(model="glm-5.3-flash",reasoning_effort="low",max_tokens=600,messages=ms,tools=tools,**kw),headers={"authorization":"Bearer "+key},timeout=40)
    if r.status_code!=200: print(name,r.status_code,r.text[:200].replace(key,"***")); return
    j=r.json(); print(name,j["usage"]["prompt_tokens"],repr((j["choices"][0]["message"].get("content") or "")[:90]),flush=True)
b=msgs(("reasoning_content",)); n="[note] The background job ended. Go on: which code word did you pick?"
ask("no note",b)
ask("note as user message",b+[dict(role="user",content=n)])
ask("note as user, clear_thinking false",b+[dict(role="user",content=n)],chat_template_kwargs=dict(clear_thinking=False))
ask("note as user, thinking.clear_thinking false",b+[dict(role="user",content=n)],thinking=dict(type="enabled",clear_thinking=False))
ask("note inside the tool result",b[:-1]+[dict(b[-1],content=b[-1]["content"]+"\n\n"+n)])
ask("note as system message",b+[dict(role="system",content=n)])
