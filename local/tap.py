"""tap.py PORT OUT: a proxy before Ollama that writes one line per request: when, how long, what it cost."""
import http.server,json,sys,time,urllib.request,urllib.error
PORT,OUT=int(sys.argv[1]),sys.argv[2]; T0=time.time()
class H(http.server.BaseHTTPRequestHandler):
    protocol_version="HTTP/1.1"
    def log_message(s,*a): pass
    def go(s):
        n=int(s.headers.get("Content-Length") or 0); body=s.rfile.read(n); t=time.time()
        r=urllib.request.Request("http://127.0.0.1:11434"+s.path,body if n else None,{k:v for k,v in s.headers.items() if k.lower() in("content-type","authorization","accept")},method=s.command)
        try: a=urllib.request.urlopen(r,timeout=1800)
        except urllib.error.HTTPError as e: a=e
        s.send_response(a.status); s.send_header("Content-Type",a.headers.get("Content-Type","application/json")); s.send_header("Connection","close"); s.end_headers()
        first=None; all_=b""
        try:
            while True:
                c=a.readline() if "json" not in a.headers.get("Content-Type","") or "nd" in a.headers.get("Content-Type","") else a.read()
                if not c: break
                first=first or time.time(); all_+=c; s.wfile.write(c); s.wfile.flush()
        except OSError: pass
        s.close_connection=True
        row=dict(at=round(t-T0,1),path=s.path,first=round((first or t)-t,1),s=round(time.time()-t,1),status=a.status)
        try:
            b=json.loads(body or b"{}"); row["num_ctx"]=(b.get("options") or {}).get("num_ctx"); row["think"]=b.get("think",b.get("reasoning_effort"))
            L=[x.removeprefix(b"data: ") for x in all_.splitlines() if x.strip()]
            for x in reversed(L):
                try: d=json.loads(x)
                except ValueError: continue
                u=d.get("usage") or {}
                if "eval_count" in d: row.update(prompt=d.get("prompt_eval_count"),cached=d.get("prompt_eval_cached_count"),read_s=round(d.get("prompt_eval_duration",0)/1e9,1),out=d["eval_count"],write_s=round(d.get("eval_duration",0)/1e9,1),load_s=round(d.get("load_duration",0)/1e9,1)); break
                if u: row.update(prompt=u.get("prompt_tokens",u.get("input_tokens")),cached=(u.get("prompt_tokens_details") or {}).get("cached_tokens",u.get("cache_read_input_tokens")),out=u.get("completion_tokens",u.get("output_tokens"))); break
            if a.status>=400: row["error"]=all_[:200].decode()
        except Exception as e: row["x"]=repr(e)
        open(OUT,"a").write(json.dumps(row)+"\n")
    do_GET=do_POST=do_HEAD=go
http.server.ThreadingHTTPServer(("127.0.0.1",PORT),H).serve_forever()
