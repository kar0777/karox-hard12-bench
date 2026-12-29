"""Random MCP messages and HTTP requests (in process, no port): always a proper answer, never an internal error."""
import asyncio,json,random,sys,time,collections,tempfile,shutil,traceback
from pathlib import Path
from karox6.mcp.direct import DirectTools
from karox6.mcp.protocol import McpServer
from karox6.mcp.transport import _read_head,_read_body,_BadRequest
J=[None,0,1,-1,1.5,1e400,True,"","a","привет","\ud83d","../..","C:/Windows",[],[1],{},{"a":1},"x"*5000,10**400,float("nan")]
ARG=["file_path","path","content","old_string","new_string","pattern","include","offset","limit","file_paths","output","context","literal","job_id","wait_ms","replace_all","timeout_ms"]
def msg(r):
    m={"jsonrpc":"2.0","id":r.choice([1,"a",None,1.5,[],{}]),"method":r.choice(["tools/call"]*8+["initialize","ping","tools/list","resources/list","nope","","notifications/cancelled",None,5]),"params":None}
    t=r.choice(["read","write","edit","grep","glob","job_output","job_list","job_kill","nope",None,7]); a={k:r.choice(J) for k in r.sample(ARG,r.randint(0,5))}
    if r.random()<.6: a.update({"read":{"file_path":"a.txt"},"write":{"file_path":"n.txt","content":r.choice(["","é"])},"edit":{"file_path":"a.txt","old_string":"a","new_string":"b"},"grep":{"pattern":r.choice(["a","("])},"glob":{"pattern":"*"}}.get(t,{}))
    m["params"]=r.choice([{"name":t,"arguments":a}]*9+J)
    if r.random()<.05: m.pop(r.choice(list(m)))
    return r.choice([m]*20+J)
async def http(r):
    n=r.choice([5,0,"x",-1,"5, 5","٣"]); raw=f"{r.choice(['POST','GET','','A B'])} {r.choice(['/mcp','/','//x?y','%zz'])} HTTP/1.1\r\nHost: h\r\nContent-Length: {n}\r\n{r.choice(['','Transfer-Encoding: chunked'+chr(13)+chr(10),'broken'+chr(13)+chr(10),': x'+chr(13)+chr(10)])}\r\n".encode()+r.choice([b"hello",b"5\r\nhello\r\n0\r\n\r\n",b"zz\r\n",b"-5\r\n",b""])
    if r.random()<.5: i=r.randrange(len(raw)); raw=raw[:i]+bytes([r.randrange(256)])+raw[i+r.randint(0,3):]
    s=asyncio.StreamReader(limit=65536); s.feed_data(raw); s.feed_eof()
    try:
        h=await _read_head(s)
        if h: await _read_body(s,h[2],10_000)
    except (_BadRequest,asyncio.IncompleteReadError,ConnectionError): pass
async def main():
    C=collections.Counter(); ran=collections.Counter(); ex={}; t=time.time(); s=int(sys.argv[1]); n=0
    def bad(k,*v): C[k]+=1; ex.setdefault(k,v)
    root=Path(tempfile.mkdtemp(prefix="fm")); (root/"root").mkdir(); (root/"root/a.txt").write_text("a\nb\n"); direct=DirectTools(root/"root",home=root/"home"); server=McpServer(direct=direct)
    while time.time()-t<30:
        s+=1; n+=1; r=random.Random(s); m=msg(r)
        try:
            a=await asyncio.wait_for(server.handle(m),10)
            if a is not None: json.dumps(a).encode("utf-8")
            e=(a or {}).get("error") or {}
            if e.get("code")==-32603: bad("internal error "+e["message"][:80],str(m)[:300])
            t0=((a or {}).get("result") or {}).get("content") or [{}]
            if ((a or {}).get("result") or {}).get("content"): ran[m["params"]["name"],bool(a["result"].get("isError"))]+=1
            if " failed: " in str(t0[0].get("text")): bad("tool failed "+t0[0]["text"][:100],str(m)[:300])
            if isinstance(m,dict) and "id" in m and isinstance(m.get("method"),str) and m.get("jsonrpc") and a is None: bad("no answer",str(m)[:200])
        except Exception as e: bad("raised "+repr(e)[:80],str(m)[:300],traceback.format_exc()[-300:])
        for _ in range(5):
            try: await http(r)
            except Exception as e: bad("http raised "+repr(e)[:80],traceback.format_exc()[-250:])
    out=[p for p in root.iterdir() if p.name not in("root","home")]
    if out: bad("files outside the root",str(out))
    await direct.shutdown(); shutil.rmtree(root,ignore_errors=True); print(n,"messages",dict(ran))
    for k,c in C.most_common(20): print(c,k,ex[k])
asyncio.run(main())
