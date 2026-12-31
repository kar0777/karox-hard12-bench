"""Random conversations: whatever the model, the user and the network do, every request must be valid for all
four APIs, nothing may raise, and the saved session must equal the one in memory. talk.py FIRST COUNT"""
import asyncio, json, random, re, sys, tempfile, shutil, traceback, collections, time
from pathlib import Path
from karox6.core.session import Session, SessionConfig
from karox6.core.messages import Message, ToolCall, Usage
from karox6.core.store import resume_kwargs
from karox6.core.events import RunFinished
from karox6.providers.base import ModelResponse, ProviderError, json_post
from karox6.providers.retry import RetryPolicy
from karox6.providers.anthropic import AnthropicProvider
from karox6.providers.openai_chat import OpenAIChatProvider
from karox6.providers.openai_responses import OpenAIResponsesProvider
from karox6.providers.gemini import GeminiProvider
A=AnthropicProvider("https://api.anthropic.com","k"); O=OpenAIChatProvider("https://api.openai.com/v1","k"); R=OpenAIResponsesProvider("https://api.openai.com/v1","k"); G=GeminiProvider("https://generativelanguage.googleapis.com","k")
NAME=re.compile(r"[a-zA-Z0-9_-]{1,128}"); ID=re.compile(r"[a-zA-Z0-9_-]+")
def wire(b): json.dumps(b,ensure_ascii=False,allow_nan=False) if False else None; return json.loads(json_post(b,{})["content"])
def anthropic(b):
    ms=b["messages"]; bad=[]
    if ms[0]["role"]!="user": bad.append("claude: first message not user")
    if ms[-1]["role"]!="user": bad.append("claude: last message not user")
    open_=[]
    for m in ms:
        c=m["content"]; got=[x["tool_use_id"] for x in c if x["type"]=="tool_result"]
        if sorted(got)!=sorted(open_): bad.append(f"claude: calls and results differ")
        if len(set(got))!=len(got): bad.append("claude: two results for one id")
        k=0
        for x in c:
            if x["type"]=="tool_result":
                if k: bad.append("claude: result behind other content")
            else: k=1
            if x["type"]=="text" and not x["text"].strip(): bad.append(f"claude: empty text ({m['role']})")
            if x["type"]=="tool_use":
                if not ID.fullmatch(x["id"]): bad.append("claude: tool_use id pattern")
                if not NAME.fullmatch(x["name"]): bad.append("claude: tool name pattern")
                if not isinstance(x["input"],dict): bad.append("claude: input not an object")
        open_=[x["id"] for x in c if x["type"]=="tool_use"]
    if open_: bad.append("claude: open calls at the end")
    if json.dumps(b).count('"cache_control"')>4: bad.append("claude: too many cache marks")
    return bad
def openai(b):
    bad=[]; open_=[]
    for m in b["messages"]:
        if m["role"]=="tool":
            if m["tool_call_id"] not in open_: bad.append("openai: result without its call")
            else: open_.remove(m["tool_call_id"])
            continue
        if open_: bad.append("openai: call without a result"); open_=[]
        for c in m.get("tool_calls") or []:
            open_.append(c["id"]); f=c["function"]
            if not NAME.fullmatch(f["name"]): bad.append("openai: function name pattern")
            try: json.loads(f["arguments"])
            except ValueError: bad.append("openai: arguments are not JSON")
        if m["role"]=="assistant" and not m.get("tool_calls") and m.get("content") is None: bad.append("openai: content null")
        if len(set(open_))!=len(open_): bad.append("openai: one id twice")
    if open_: bad.append("openai: open calls at the end")
    if b["messages"][-1]["role"]=="assistant": bad.append("openai: ends with assistant")
    return bad
def responses(b):
    bad=[]; calls=[x["call_id"] for x in b["input"] if x.get("type")=="function_call"]; outs=[x["call_id"] for x in b["input"] if x.get("type")=="function_call_output"]
    if sorted(calls)!=sorted(outs): bad.append("responses: calls and outputs differ")
    if any(len(c)>64 or not c for c in calls) or len(set(calls))!=len(calls): bad.append("responses: call_id empty or over 64")
    return bad
def gemini(b):
    bad=[]; c=b["contents"]
    if c[0]["role"]!="user": bad.append("gemini: first not user")
    for i,m in enumerate(c):
        n=sum("functionCall" in p for p in m["parts"])
        if n and (i+1>=len(c) or sum("functionResponse" in p for p in c[i+1]["parts"])!=n): bad.append("gemini: calls and responses differ")
    return bad
TXT=["","ok"," \n","done it","привет 👋","\ud83d half","a\u2028b","x"*3000,"<tool_call>oops","\x00\x1b[31m"]
class Net:
    name="scripted"
    def __init__(s,r,log): s.r,s.log,s.n,s.bad=r,log,0,collections.Counter()
    def check(s,q):
        for mod,p,f in (("claude-sonnet-5-6",A,anthropic),("mock-1",O,openai),("gpt-6.2-sol",R,responses),("gemini-4-neon",G,gemini)):
            old=q.model; q.model=mod
            try: s.bad.update(set(f(wire(p.build_body(q)))))
            finally: q.model=old
    def args(s,name):
        r=s.r; f=r.choice(["a.txt","b.py","d/c.txt","nope.txt","../x","","d"])
        a={"read":{"file_path":f,"offset":r.choice([0,1,-3,99,"2"])},"write":{"file_path":f,"content":r.choice(TXT)},"edit":{"file_path":f,"old_string":r.choice(["a","","ok","zz"]),"new_string":r.choice(TXT)},"grep":{"pattern":r.choice(["a","(","",".*"]),"path":r.choice([".","d","nope"])},"glob":{"pattern":r.choice(["*","**/*.py","["])},"todo_write":{"todos":r.choice([[],[{"content":"x","status":"pending"}],"x",[1]])}}.get(name,{"x":1})
        if r.random()<.12: a={k:r.choice([None,1,[],{},"a",True,float("nan")]) for k in a}
        return a
    async def complete(s,q,on_delta=None):
        s.n+=1; s.check(q); r=s.r; x=r.random(); s.log.append(f"request {len(q.messages)}")
        await asyncio.sleep(0)
        if x<.05: raise ProviderError("server","boom",status=r.choice([500,503]))
        if x<.07: raise ProviderError("rate_limit","slow",status=429)
        if x<.10: raise ProviderError("context_window","maximum context length is 9000 tokens",status=400)
        if x<.11: raise ProviderError("bad_request","strange",status=400)
        if x<.13: raise ProviderError("empty_response","nothing")
        if x<.14: raise ProviderError("timeout","late")
        names=["read","write","edit","grep","glob","todo_write","nope","functions.read","multi tool","","read\n"]
        calls=[]
        if r.random()<.72 and q.tools or (not q.tools and r.random()<.1):
            for i in range(r.choice([1,1,1,2,3,7])):
                n=r.choice(names if r.random()<.25 else names[:6]); a=s.args(n); raw=json.dumps(a)
                if r.random()<.08: raw=r.choice(["","{","[1]","null",'"x"',raw+raw,raw[:-1],"```json\n"+raw+"\n```"])
                cid=r.choice([f"call_{s.n}_{i}"]*8+[f"functions.{n}:{i}",f"c{i}","","dup","x"*90,f"a b{s.n}{i}"]); calls.append(ToolCall(id=cid,name=n,arguments=raw))
        t=r.choice(TXT); fin=r.choice(["length","content_filter","other","stop"]) if r.random()<.12 else ("tool_calls" if calls else "stop")
        m=Message("assistant",t,tool_calls=calls,reasoning=r.choice([None,"hm","\n","x"*500]))
        if r.random()<.3: m.extra["anthropic_thinking"]=[{"type":"thinking","thinking":"h","signature":"s"}]
        return ModelResponse(message=m,usage=Usage(input_tokens=r.choice([0,1000,9000,30000]),output_tokens=20,requests=1),finish_reason=fin,model="m")
    async def aclose(s): pass
async def one(seed,root):
    r=random.Random(seed); ws=root/"ws"; (ws/"d").mkdir(parents=True); (ws/"a.txt").write_text("a\nb\n"*r.choice([1,900])); (ws/"b.py").write_text("ok = 1\n"); (ws/"d/c.txt").write_text("c")
    log=[]; net=Net(r,log); cfg=lambda: SessionConfig(model="test",workspace=ws,home=root/"home",max_steps=r.choice([None,3,12]) or 25,context_limit=r.choice([250000,20000,9000]),chat=r.random()<.5,retry=RetryPolicy(max_retries=2,initial_delay_s=0,max_delay_s=0,rate_limit_budget_s=0,unavailable_budget_s=0),replay_reasoning=r.choice(["all","turn","none"]))
    S=Session(cfg(),net); stash=[]
    for turn in range(r.randint(1,6)):
        act=r.random()
        if act<.12:
            log.append("compact")
            try: await S.context.compact(keep=r.choice(["","x"]))
            except ProviderError: log.append("compact failed")
        elif act<.2 and S.messages:
            users=[i for i,m in enumerate(S.messages) if m.role=="user" and not m.meta.get("kind")]
            if users: log.append("rewind"); stash=S.rewind(r.choice(users)); 
            if r.random()<.5: log.append("extend"); S.extend(stash)
        elif act<.35 and S.messages: log.append("resume"); S=Session(cfg(),net,**resume_kwargs(root/"home",S.session_id))
        elif act<.4: log.append("switch"); S.forget_model_state(provider_changed=True)
        prompt=r.choice(["do","привет","\ud83d","a"*9000,"line\u2028two"]); log.append("turn")
        async def go():
            last=None
            async for e in S.run(prompt): last=e
            return last
        t=asyncio.create_task(go())
        if r.random()<.2:
            for _ in range(r.randint(0,60)): await asyncio.sleep(0)
            log.append("cancel"); t.cancel()
        try:
            last=await asyncio.wait_for(t,20)
            if not isinstance(last,RunFinished): raise AssertionError("no RunFinished")
            log.append(last.status+" "+(last.reason or "")[:60])
            if "internal" in (last.reason or ""): net.bad["internal: "+last.reason[:150]]+=1
        except asyncio.CancelledError: pass
        except asyncio.TimeoutError: net.bad["a turn over 20 s"]+=1
        back=resume_kwargs(root/"home",S.session_id)["messages"] if S.messages else []
        from karox6.core.store import close_dangling_calls
        f=lambda L:[json.dumps(m.to_dict(),sort_keys=True,ensure_ascii=False).encode("utf-8","replace") for m in L]
        if f(close_dangling_calls(S.messages))!=f(back): net.bad["saved session differs"]+=1
    return net.bad,log
def main():
    first,count=int(sys.argv[1]),int(sys.argv[2]); T=collections.Counter(); ex={}; t=time.time(); done=0
    for seed in range(first,first+count):
        if time.time()-t>75: break
        root=Path(tempfile.mkdtemp(prefix="fz")); done+=1
        try: bad,log=asyncio.run(one(seed,root))
        except Exception as e: bad,log={"raised: "+repr(e)[:100]+" "+traceback.format_exc().strip().splitlines()[-3][:120]:1},[]
        finally: shutil.rmtree(root,ignore_errors=True)
        for k in bad: T[k]+=1; ex.setdefault(k,(seed,log[-6:]))
    print(done,"talks")
    for k,n in T.most_common(): print(n,k,"| seed",ex[k][0],ex[k][1])
main()
