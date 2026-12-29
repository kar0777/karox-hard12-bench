"""Random replies, cut into random pieces: every adapter must put the same reply together."""
import asyncio,json,random,sys,collections,time,httpx
from karox6.core.messages import Message
from karox6.providers.base import ModelRequest,ProviderError,ToolSpec
from karox6.providers.anthropic import AnthropicProvider
from karox6.providers.openai_chat import OpenAIChatProvider
from karox6.providers.openai_responses import OpenAIResponsesProvider
from karox6.providers.gemini import GeminiProvider
T=["Hello ","мир ","👋🏽","a\u2028b\u0085c","\n\n","data: x\n","[DONE]","\\n\"q\"","\r\n","x"*50,"<think>","```py\n"]
def cut(r,s):
    out=[]
    while s: n=r.randint(1,9); out.append(s[:n]); s=s[n:]
    return out
def openai(r,text,think,calls):
    D=[]; f=r.choice(["reasoning_content","reasoning"]); d=lambda x,**k: D.append({"id":"1","choices":[{"index":0,"delta":x,"finish_reason":None,**k}]})
    if r.random()<.5: d({"role":"assistant","content":None if r.random()<.5 else ""})
    for t in cut(r,think): d({f:t,"content":r.choice([None,""])})
    for t in cut(r,text): d({"content":t})
    parts=[]
    for i,(id_,n,a) in enumerate(calls):
        a=[""]+cut(r,a) if r.random()<.5 else cut(r,a); first=True; rep=r.random()<.3
        P=[]
        for x in a:
            q={"index":i,"function":{"arguments":x}}
            if first: q["id"]=id_; q["type"]="function"; q["function"]["name"]=n
            elif rep: q["function"]["name"]=n; q["id"]=id_
            elif r.random()<.2: q["id"]=None if r.random()<.5 else ""; q["function"]["name"]=None
            first=False; P.append(q)
        parts.append(P)
    if r.random()<.3 and len(parts)>1:
        while any(parts): k=r.choice([p for p in parts if p]); d({"tool_calls":[k.pop(0)]})
    else:
        for P in parts:
            for q in P: d({"tool_calls":[q]})
    d({},finish_reason=("tool_calls" if calls else "stop")); D.append({"id":"1","choices":[],"usage":{"prompt_tokens":10,"completion_tokens":3}})
    return ["data: "+json.dumps(x,ensure_ascii=r.random()<.5) for x in D]+["data: [DONE]"]
def claude(r,text,think,calls):
    E=[("message_start",{"message":{"model":"m","usage":{"input_tokens":9,"output_tokens":1}}})]; i=0
    def block(b,deltas):
        nonlocal i; E.append(("content_block_start",{"index":i,"content_block":b})); E.extend(("content_block_delta",{"index":i,"delta":d}) for d in deltas); E.append(("content_block_stop",{"index":i})); i+=1
        if r.random()<.2: E.append(("ping",{}))
    if think: block({"type":"thinking","thinking":"","signature":""},[{"type":"thinking_delta","thinking":t} for t in cut(r,think)]+[{"type":"signature_delta","signature":"sig"}])
    if text: block({"type":"text","text":""},[{"type":"text_delta","text":t} for t in cut(r,text)])
    for id_,n,a in calls: block({"type":"tool_use","id":id_,"name":n,"input":{}},[{"type":"input_json_delta","partial_json":x} for x in ([""] if r.random()<.5 else [])+([] if a=="{}" and r.random()<.5 else cut(r,a))])
    E.append(("message_delta",{"delta":{"stop_reason":"tool_use" if calls else "end_turn"},"usage":{"output_tokens":7}})); E.append(("message_stop",{}))
    return [f"event: {t}\ndata: "+json.dumps({"type":t,**x},ensure_ascii=r.random()<.5) for t,x in E]
class Body(httpx.AsyncByteStream):
    def __init__(s,p): s.p=p
    async def __aiter__(s):
        for x in s.p: yield x
async def one(seed):
    r=random.Random(seed); text="".join(r.choices(T,k=r.randint(0,6))); think="".join(r.choices(T,k=r.randint(0,4)))
    calls=[(f"call_{i}",r.choice(["bash","read"]),json.dumps(r.choice([{},{"command":"".join(r.choices(T,k=3))},{"file_path":"a","n":i}]),ensure_ascii=r.random()<.5)) for i in range(r.choice([0,0,1,2,4]))]
    if not text.strip() and not calls: text="ok"
    kind=r.choice(["openai","claude"]); ev=(openai if kind=="openai" else claude)(r,text,think,calls); eol=r.choice(["\n","\n","\r\n","\r"])
    s="".join(e.replace("\n",eol)+eol*2+(": keep"+eol*2 if r.random()<.1 else "") for e in ev).encode(); n=r.choice([1,3,50,5000]); parts=[]
    while s: k=r.randint(1,n); parts.append(s[:k]); s=s[k:]
    head={"content-type":r.choice(["text/event-stream","text/event-stream; charset=utf-8","application/octet-stream"])}
    p=(OpenAIChatProvider if kind=="openai" else AnthropicProvider)("https://x.test/v1","k"); p._client=httpx.AsyncClient(transport=httpx.MockTransport(lambda q: httpx.Response(200,headers=head,stream=Body(parts))))
    seen=[]
    try: out=await p.complete(ModelRequest("m","",[Message("user","x")],[ToolSpec("bash","",{}),ToolSpec("read","",{})]),seen.append)
    finally: await p.aclose()
    m=out.message; bad=[]
    if m.content!=text: bad.append(("text",text,m.content))
    if (m.reasoning or "")!=think and not (kind=="claude" and m.extra.get("anthropic_thinking")): bad.append(("thinking",think,m.reasoning))
    if "".join(d.text for d in seen if d.kind=="text")!=text: bad.append(("shown text",text))
    got=[(c.id,c.name,c.arguments) for c in m.tool_calls]
    if [(a,b,json.loads(c or "{}")) for a,b,c in got]!=[(a,b,json.loads(c)) for a,b,c in calls]: bad.append(("calls",calls,got))
    return [(kind,)+b for b in bad]
def main():
    C=collections.Counter(); ex={}; t=time.time(); s=int(sys.argv[1]); n=0
    while time.time()-t<30:
        s+=1; n+=1
        try: b=asyncio.run(one(s))
        except Exception as e: b=[("raised",repr(e)[:120])]
        for x in b: C[x[:2]]+=1; ex.setdefault(x[:2],(s,x))
    print(n,"replies"); 
    for k,c in C.most_common(8): print(c,repr(ex[k])[:500])
main()
