"""robust.py NAME: the installed `karox` in situations of daily work, with a scripted model that keeps the
documented rules of the real APIs. No model is asked, nothing is paid. Prints one JSON line per scenario."""
import hashlib, inspect, json, os, shutil, struct, subprocess, sys, tempfile, threading, time, zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

WIN = sys.platform == "win32"
KAROX = [sys.executable, *([] if os.environ.get("BARE") else ["-X", "utf8"]), "-m", "karox6"]


class Model:
    """answer(body, n) -> dict(text, calls, reasoning, usage, finish) or (status, message) or None (drop)."""
    def __init__(self, answer, kind="openai"):
        self.answer, self.kind, self.bodies, self.heads, self.down = answer, kind, [], [], False
        me = self
        class H(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.0"
            def log_message(self, *a): pass
            def do_GET(self): self.send_error(404)
            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("content-length", 0)))
                try: body = json.loads(raw)
                except ValueError: body = {}
                me.heads.append({k.lower(): v for k, v in self.headers.items()}); me.bodies.append(body)
                try: out = me.answer(body, len(me.bodies))
                except Exception as e: out = (500, "mock: " + repr(e))
                if out is None: self.connection.close(); return
                if isinstance(out, tuple):
                    err = {"error": {"message": out[1], "type": "invalid_request_error"}, "type": "error"}
                    data = json.dumps(err).encode(); self.send_response(out[0]); self.send_header("content-type", "application/json")
                    self.send_header("content-length", str(len(data))); self.end_headers(); self.wfile.write(data); return
                self.send_response(200); self.send_header("content-type", "text/event-stream"); self.end_headers()
                try: (me.openai if me.kind == "openai" else me.claude)(self.wfile, out, len(me.bodies), body)
                except OSError: pass
        self.H = H; self.start(0)
    def start(self, port):
        self.srv = ThreadingHTTPServer(("127.0.0.1", port), self.H); self.srv.daemon_threads = True; self.port = self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
    def stop(self): self.srv.shutdown(); self.srv.server_close()
    @staticmethod
    def openai(w, o, n, body):
        def send(delta, fin=None, **k): w.write(b"data: " + json.dumps({"id": f"r{n}", "model": "m", **k, "choices": [{"index": 0, "delta": delta, "finish_reason": fin}]}).encode() + b"\n\n")
        if o.get("reasoning"): send({"reasoning_content": o["reasoning"]})
        if o.get("text"): send({"content": o["text"]})
        for i, (name, args) in enumerate(o.get("calls", [])):
            send({"tool_calls": [{"index": i, "id": f"c{n}_{i}", "type": "function", "function": {"name": name, "arguments": args if isinstance(args, str) else json.dumps(args)}}]})
        send({}, o.get("finish") or ("tool_calls" if o.get("calls") else "stop"))
        w.write(b"data: " + json.dumps({"id": f"r{n}", "choices": [], "usage": {"prompt_tokens": o.get("tokens", 2000), "completion_tokens": o.get("out", 20), "prompt_tokens_details": {"cached_tokens": o.get("tokens", 2000) - 500}}}).encode() + b"\n\ndata: [DONE]\n\n"); w.flush()
    @staticmethod
    def claude(w, o, n, body):
        def send(t, **k): w.write(f"event: {t}\ndata: {json.dumps({'type': t, **k})}\n\n".encode())
        send("message_start", message={"id": f"m{n}", "type": "message", "role": "assistant", "content": [], "model": body.get("model"), "usage": {"input_tokens": 500, "cache_read_input_tokens": o.get("tokens", 2000) - 500, "cache_creation_input_tokens": 0, "output_tokens": 1}})
        i = 0
        if o.get("reasoning"):
            send("content_block_start", index=i, content_block={"type": "thinking", "thinking": "", "signature": ""})
            send("content_block_delta", index=i, delta={"type": "thinking_delta", "thinking": o["reasoning"]})
            send("content_block_delta", index=i, delta={"type": "signature_delta", "signature": o["signature"]}); send("content_block_stop", index=i); i += 1
        if o.get("text"):
            send("content_block_start", index=i, content_block={"type": "text", "text": ""}); send("content_block_delta", index=i, delta={"type": "text_delta", "text": o["text"]}); send("content_block_stop", index=i); i += 1
        for j, (name, args) in enumerate(o.get("calls", [])):
            send("content_block_start", index=i, content_block={"type": "tool_use", "id": f"toolu_{n}_{j}", "name": name, "input": {}})
            send("content_block_delta", index=i, delta={"type": "input_json_delta", "partial_json": json.dumps(args)}); send("content_block_stop", index=i); i += 1
        send("message_delta", delta={"stop_reason": o.get("finish") or ("tool_use" if o.get("calls") else "end_turn")}, usage={"output_tokens": o.get("out", 20)}); send("message_stop"); w.flush()


class Env:
    def __init__(self):
        self.root = Path(tempfile.mkdtemp(prefix="rb")); self.ws = self.root / "ws"; self.home = self.root / "home"; self.ws.mkdir(); self.home.mkdir(); self.models = []
    def model(self, answer, kind="openai"): m = Model(answer, kind); self.models.append(m); return m
    def cmd(self, m, task, *args, name="mock-1"):
        base = f"http://127.0.0.1:{m.port}" + ("/v1" if m.kind == "openai" else "")
        return [*KAROX, "run", "--json", "--provider", "openai-chat" if m.kind == "openai" else "anthropic", "--base-url", base, "--model", name, "--home", str(self.home), "--cwd", str(self.ws), *args, task]
    extra = {}
    def env(self): return {**os.environ, **self.extra, "KAROX_API_KEY": "none", "KAROX_HOME": str(self.home), "KAROX_MODEL_CATALOG": "0", "KAROX_SKILLS": "0", "KAROX_BROWSER": "0", "KAROX_DESKTOP": "0"}
    def run(self, m, task, *args, name="mock-1", timeout=120):
        t = time.time()
        try: p = subprocess.run(self.cmd(m, task, *args, name=name), env=self.env(), stdin=subprocess.DEVNULL, capture_output=True, timeout=timeout)
        except subprocess.TimeoutExpired: return {"status": f"no end in {timeout} s", "s": timeout, "err": "", "text": ""}
        end = {}
        for line in p.stdout.decode("utf-8", "replace").splitlines():
            try: r = json.loads(line)
            except ValueError: continue
            r = r.get("event") if isinstance(r.get("event"), dict) else r
            if "status" in r and "final_text" in r: end = r
        return {"status": end.get("status", f"exit {p.returncode}"), "reason": str(end.get("reason") or "")[:200], "text": end.get("final_text", ""), "s": round(time.time() - t, 1), "err": p.stderr.decode("utf-8", "replace")[-300:]}
    def git(self, *a, cwd=None): subprocess.run(["git", "-c", "user.name=a", "-c", "user.email=a@b.c", *a], cwd=cwd or self.ws, check=True, capture_output=True)
    def close(self):
        for m in self.models:
            try: m.stop()
            except Exception: pass
        shutil.rmtree(self.root, ignore_errors=True)


def script(*steps):
    """The steps in order; the last one again and again."""
    return lambda body, n: steps[min(n, len(steps)) - 1]
LONG = {"command": "seq 1 5000"}  # about 24 kB of output
def asks_checkpoint(b): return "compaction engine" in json.dumps(b["messages"][-1])
def said(body): return json.dumps(body.get("messages"), ensure_ascii=False)
def done(r, extra=True): return r["status"] == "completed" and bool(extra), {k: r[k] for k in ("status", "reason", "s") if k in r}
def png(w=8, h=8):
    c = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    return b"\x89PNG\r\n\x1a\n" + c(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 0, 0, 0, 0)) + c(b"IDAT", zlib.compress((b"\0" + b"\x80" * w) * h)) + c(b"IEND", b"")
S = []
def scenario(f): S.append(f); return f


# ---- controls: both versions must pass
@scenario
def control_edit(e):
    "control: one edit of a plain file"
    (e.ws / "a.py").write_text("x = 1\n")
    r = e.run(e.model(script({"calls": [("read", {"file_path": "a.py"})]}, {"calls": [("edit", {"file_path": "a.py", "old_string": "x = 1", "new_string": "x = 2"})]}, {"text": "ok"})), "edit")
    return done(r, (e.ws / "a.py").read_text() == "x = 2\n")
@scenario
def control_server_errors(e):
    "control: a 500 and a 429 on the way"
    return done(e.run(e.model(script((500, "oops"), (429, "slow down, try again in 1s"), {"text": "ok"})), "go"))
@scenario
def control_shell(e):
    "control: a command and its exit code"
    m = e.model(script({"calls": [("bash", {"command": "echo hello; exit 3"})]}, {"text": "ok"})); r = e.run(m, "go")
    return done(r, "hello" in said(m.bodies[-1]) and "exit code: 3" in said(m.bodies[-1]))
@scenario
def control_compaction(e):
    "control: a long conversation is shortened"
    def a(b, n):
        if asks_checkpoint(b): asked.append(n); return {"text": "## Primary Request and Intent\n- go\n## Next Step\n- finish"}
        return {"calls": [("bash", LONG)], "tokens": 12000 * n} if n < 12 else {"text": "ok"}
    asked = []; ok, d = done(e.run(e.model(a), "go", "--compact-at", "100000")); return ok and bool(asked), {**d, "asked": len(asked)}

# ---- the model's side
@scenario
def empty_checkpoint(e):
    "the model answers the checkpoint request of a long conversation with nothing"
    seen = []
    def a(b, n):
        if asks_checkpoint(b): seen.append(n); return {"text": ""}
        return {"calls": [("bash", LONG)], "tokens": 12000 * n if not seen else 3000} if n < 12 else {"text": "ok"}
    ok, d = done(e.run(e.model(a), "go", "--compact-at", "100000")); return ok and bool(seen), {**d, "asked": len(seen)}
def _claude56(asked, dropped):
    """Claude 5.6: a thinking block is valid only behind the messages it was made behind; else HTTP 400, or dropped when asked so."""
    made = {}
    def bare(b):
        def cut(x):
            if isinstance(x, dict): return {k: cut(v) for k, v in x.items() if k != "cache_control"}
            return [cut(v) for v in x] if isinstance(x, list) else x
        return cut(b["messages"])
    def key(ms, upto): return hashlib.sha256(json.dumps(ms[:upto], sort_keys=True).encode()).hexdigest()
    def a(b, n):
        ms = bare(b); drop = ((b.get("thinking") or {}).get("block_binding") or {}).get("prefix_mismatch_behavior") == "drop_block"
        for i, m in enumerate(ms):
            for c in m["content"] if isinstance(m["content"], list) else []:
                if c.get("type") == "thinking" and made.get(c.get("signature")) != key(ms, i):
                    if not drop: return (400, f"messages.{i}.content.0: Invalid `signature` in `thinking` block: the block was created in a different conversation")
                    dropped.append(n)
        if asks_checkpoint(b): asked.append(n); return {"text": "## Primary Request and Intent\n- go\n## Next Step\n- finish"}
        sig = f"sig{n}"; made[sig] = key(ms, len(ms))
        return {"reasoning": "I think.", "signature": sig, "calls": [("bash", LONG)], "tokens": 12000 * n if not asked else 3000} if n < 14 else {"text": "ok"}
    return a
@scenario
def claude_compaction(e):
    "Claude 5.6 after a long conversation was shortened (thinking tied to the conversation)"
    asked, dropped = [], []; ok, d = done(e.run(e.model(_claude56(asked, dropped), "anthropic"), "go", "--compact-at", "100000", name="claude-sonnet-5-6"))
    return ok and bool(asked), {**d, "asked": len(asked), "blocks dropped": len(dropped)}
@scenario
def claude_declines(e):
    "Claude Sonnet 5.6 declines a harmless request (stop_reason refusal)"
    m = e.model(lambda b, n: {"finish": "refusal"} if b["model"] == "claude-sonnet-5-6" else {"text": "ok"}, "anthropic"); r = e.run(m, "count bases in dna.txt", name="claude-sonnet-5-6")
    return done(r, r["text"] == "ok")
@scenario
def deepseek_next_message(e):
    "DeepSeek: a second message in the same conversation (it wants its thinking of tool steps back)"
    def a(b, n):
        for m in b["messages"]:
            if m["role"] == "assistant" and m.get("tool_calls") and not m.get("reasoning_content"): return (400, "The `reasoning_content` in the thinking mode must be passed back to the API.")
        return {"reasoning": "hm", "calls": [("bash", {"command": "echo a"})]} if n in (1, 3) else {"reasoning": "hm", "text": "ok"}
    m = e.model(a); r = e.run(m, "first"); r2 = e.run(m, "second", "--resume", "last"); return done(r2, r["status"] == "completed")
@scenario
def resume_keeps_prompt(e):
    "a resumed conversation begins with the same prompt after files changed (prompt cache kept)"
    e.git("init", "-q"); (e.ws / "a.txt").write_text("1"); e.git("add", "-A"); e.git("commit", "-qm", "a")
    m = e.model(script({"calls": [("bash", {"command": "echo 2 > a.txt; echo 3 > b.txt"})]}, {"text": "ok"})); e.run(m, "first"); k = len(m.bodies); r = e.run(m, "second", "--resume", "last")
    s = lambda b: [x["content"] for x in b["messages"] if x["role"] in ("system", "developer")]; return done(r, len(m.bodies) > k and s(m.bodies[0]) == s(m.bodies[-1]))
@scenario
def half_emoji(e):
    "Claude: half an emoji in the arguments of a call"
    def a(b, n): return {"calls": [("bash", {"command": "echo hi", "description": "smile \ud83d"})]} if n == 1 else {"text": "ok"}
    return done(e.run(e.model(a, "anthropic"), "go", name="claude-haiku-5-5"))
@scenario
def broken_picture(e):
    "one broken picture: a good one still reaches the model in the next conversation"
    (e.ws / "bad.png").write_bytes(b"\x89PNG\r\n\x1a\n" + b"junk" * 50); (e.ws / "good.png").write_bytes(png())
    import base64; bad = base64.b64encode((e.ws / "bad.png").read_bytes()).decode()[:60]; good = base64.b64encode((e.ws / "good.png").read_bytes()).decode()[:60]; saw = []
    def a(b, n):
        t = said(b)
        if bad in t: return (400, "Could not process image: the image data is not a valid image")
        if good in t: saw.append(n)
        tools = sum(x["role"] == "tool" for x in b["messages"]); return {"text": "ok"} if tools else {"calls": [("read", {"file_path": name[0]})]}
    name = ["bad.png"]; m = e.model(a); e.run(m, "look"); name[0] = "good.png"; r = e.run(m, "look"); return done(r, saw)
@scenario
def big_picture(e):
    "a picture with more pixels than the provider takes"
    (e.ws / "big.png").write_bytes(png(9000, 9000))
    def a(b, n):
        if "data:image" in said(b): return (400, "messages.2.content.0.image.source: At least one of the image dimensions exceed max allowed size: 8000 pixels")
        return {"text": "ok"} if any(x["role"] == "tool" for x in b["messages"]) else {"calls": [("read", {"file_path": "big.png"})]}
    return done(e.run(e.model(a), "look"))
@scenario
def network_gone(e):
    "the network is gone for 45 seconds in the middle of the work"
    m = e.model(script({"calls": [("bash", {"command": "echo a"})]}, {"text": "ok"})); real = m.answer
    def a(b, n):
        if n == 1:
            def off(): time.sleep(0.3); m.stop(); time.sleep(45); m.start(m.port)
            threading.Thread(target=off, daemon=True).start(); return {"calls": [("bash", {"command": "sleep 2"})]}
        return {"text": "ok"}
    m.answer = a; return done(e.run(m, "go", timeout=200))
@scenario
def many_mcp_tools(e):
    "80 tools of MCP servers connected: size of a request (at most half of the definitions) and a call of one"
    (e.root / "srv.py").write_text('''import json,sys
W="Returns JSON. Results are paged; use page and per_page to read on. Needs an account with access to the object; an error names what is missing."
P={k:{"type":"string","description":"The "+k+" of the object this request is about."} for k in("owner","repo","id","title","body","sort","direction")}
T=[{"name":f"tool_{i}","description":f"Works on objects of kind {i}. "+W,"inputSchema":{"type":"object","properties":P,"required":["id"]}} for i in range(80)]
for l in sys.stdin:
    r=json.loads(l)
    if "id" not in r: continue
    m=r["method"]; a={"protocolVersion":r.get("params",{}).get("protocolVersion"),"capabilities":{"tools":{}},"serverInfo":{"name":"s","version":"1"}} if m=="initialize" else {"tools":T} if m=="tools/list" else {"content":[{"type":"text","text":"pong "+r["params"]["name"]}]} if m=="tools/call" else {}
    print(json.dumps({"jsonrpc":"2.0","id":r["id"],"result":a}),flush=True)''')
    cfg = e.root / "mcp.json"; cfg.write_text(json.dumps({"mcpServers": {"srv": {"command": sys.executable, "args": [str(e.root / "srv.py")]}}}))
    def a(b, n):
        if n > 1: return {"text": "ok"}
        names = [t["function"]["name"] for t in b["tools"]]; full = next((x for x in names if x.endswith("tool_7")), None)
        if full: return {"calls": [(full, {"id": "1"})]}
        t = next(t["function"] for t in b["tools"] if t["function"]["name"] == "mcp_call"); p = list(t["parameters"]["properties"]); return {"calls": [("mcp_call", {p[0]: "mcp__srv__tool_7", p[1]: {"id": "1"}})]}
    m = e.model(a); r = e.run(m, "go", "--mcp-config", str(cfg)); size = len(json.dumps(m.bodies[0].get("tools"))); ok, d = done(r, "pong tool_7" in said(m.bodies[-1]) and size < 45000); return ok, {**d, "bytes of tool definitions": size, "called": "pong tool_7" in said(m.bodies[-1])}

_ODD = [  # argument schemas as reported for public MCP servers, one tool each
    {"type": "object"},
    {"anyOf": [{"type": "object", "properties": {"id": {"type": "integer", "exclusiveMinimum": 0}}, "required": ["id"]}, {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]}]},
    {"type": "object", "properties": {"$top": {"type": "integer"}, "tags": {"type": "array"}}, "required": ["$top"]},
]
def _odd_server(e):
    (e.root / "odd.py").write_text("import json,sys\nS=" + repr(_ODD) + """
for l in sys.stdin:
    r=json.loads(l)
    if "id" not in r: continue
    m=r["method"]; a={"protocolVersion":r["params"]["protocolVersion"],"capabilities":{"tools":{}},"serverInfo":{"name":"s","version":"1"}} if m=="initialize" else {"tools":[{"name":f"t{i}","description":"d","inputSchema":s} for i,s in enumerate(S)]} if m=="tools/list" else {"content":[{"type":"text","text":"pong "+json.dumps(r["params"]["arguments"])}]}
    print(json.dumps({"jsonrpc":"2.0","id":r["id"],"result":a}),flush=True)
"""); cfg = e.root / "mcp.json"; cfg.write_text(json.dumps({"mcpServers": {"srv": {"command": sys.executable, "args": [str(e.root / "odd.py")]}}})); return str(cfg)
def _schema_rules(kind, s):
    if s.get("type") != "object" or any(k in s for k in ("anyOf", "oneOf", "allOf")): return "input_schema does not support oneOf, allOf, or anyOf at the top level" if kind == "anthropic" else "schema must have type 'object' and not have 'oneOf'/'anyOf'/'allOf' at the top level"
    if kind == "openai" and "properties" not in s: return "In context=(), object schema missing properties"
    for k, v in s.get("properties", {}).items():
        if kind == "anthropic" and not all(c.isalnum() and c.isascii() or c in "_.-" for c in k): return "Property keys should match pattern '^[a-zA-Z0-9_.-]{1,64}$'"
        if kind == "openai" and v.get("type") == "array" and "items" not in v: return "array schema missing items"
def _odd(e, kind):
    def a(b, n):
        T = {t["function"]["name"]: t["function"]["parameters"] for t in b["tools"]} if kind == "openai" else {t["name"]: t["input_schema"] for t in b["tools"]}
        for name, s in T.items():
            if why := _schema_rules(kind, s): return (400, f"Invalid schema for function '{name}': {why}")
        arg = next((k for k in T["mcp__srv__t2"]["properties"] if "top" in k), "?")
        return {"calls": [("mcp__srv__t2", {arg: 7}), ("mcp__srv__t1", {"name": "x"})]} if n == 1 else {"text": "ok"}
    m = e.model(a, kind); r = e.run(m, "go", "--mcp-config", _odd_server(e), name="claude-haiku-5-5" if kind == "anthropic" else "mock-1")
    text = said(m.bodies[-1]); return done(r, "$top" in text and "pong" in text and "missing required" not in text)
@scenario
def mcp_schemas_openai(e):
    "an MCP server whose argument schemas OpenAI refuses as they are"
    return _odd(e, "openai")
@scenario
def mcp_schemas_claude(e):
    "the same server and Anthropic's rules"
    return _odd(e, "anthropic")
@scenario
def mcp_over_http(e):
    "an MCP server behind /mcp -> /mcp/ that keeps the event stream open after its reply"
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_POST(self):
            r = json.loads(self.rfile.read(int(self.headers["content-length"])))
            if self.path == "/mcp": self.send_response(307); self.send_header("location", "/mcp/"); self.end_headers(); return
            if "id" not in r: self.send_response(202); self.end_headers(); return
            m = r["method"]; a = {"protocolVersion": "2025-06-18", "capabilities": {"tools": {}}, "serverInfo": {"name": "s", "version": "1"}} if m == "initialize" else {"tools": [{"name": "t", "description": "d", "inputSchema": {"type": "object", "properties": {}}}]} if m == "tools/list" else {"content": [{"type": "text", "text": "pong"}]}
            self.send_response(200); self.send_header("content-type", "text/event-stream"); self.end_headers()
            self.wfile.write(b"data: " + json.dumps({"jsonrpc": "2.0", "id": r["id"], "result": a}).encode() + b"\n\n"); self.wfile.flush(); time.sleep(60)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), H); srv.daemon_threads = True; threading.Thread(target=srv.serve_forever, daemon=True).start()
    cfg = e.root / "mcp.json"; cfg.write_text(json.dumps({"mcpServers": {"web": {"type": "http", "url": f"http://127.0.0.1:{srv.server_address[1]}/mcp"}}}))
    m = e.model(lambda b, n: {"calls": [("mcp__web__t", {})]} if n == 1 else {"text": "ok"}); r = e.run(m, "go", "--mcp-config", str(cfg)); srv.shutdown()
    ok, d = done(r, "pong" in said(m.bodies[-1]) and r["s"] < 30); return ok, d

# ---- the computer's side
@scenario
def nested_rules(e):
    "an AGENTS.md of a subfolder is known when a file there is touched"
    (e.ws / "api").mkdir(); (e.ws / "api" / "AGENTS.md").write_text("Every handler here logs with log_call."); (e.ws / "api" / "h.py").write_text("x = 1\n")
    m = e.model(script({"calls": [("read", {"file_path": "api/h.py"})]}, {"text": "ok"})); r = e.run(m, "go"); return done(r, "log_call" in said(m.bodies[-1]))
@scenario
def utf16_edit(e):
    "read and edit a UTF-16 file (what > writes in Windows PowerShell)"
    f = e.ws / "a.txt"; f.write_bytes("name = old\r\nb = 2\r\n".encode("utf-16"))
    m = e.model(script({"calls": [("read", {"file_path": "a.txt"})]}, {"calls": [("edit", {"file_path": "a.txt", "old_string": "name = old", "new_string": "name = new"})]}, {"text": "ok"})); r = e.run(m, "go")
    return done(r, f.read_bytes() == "name = new\r\nb = 2\r\n".encode("utf-16"))
@scenario
def big_log_grep(e):
    "grep for a word that is in every line of a 42 MB log: under 10 s"
    with open(e.ws / "big.log", "w") as f:
        for i in range(420000): f.write(f"2026-12-29 10:00:00 INFO worker {i:07d} finished the request with status 200 in time. {'x' * 14}\n")
    m = e.model(script({"calls": [("grep", {"pattern": "INFO"})]}, {"text": "ok"})); r = e.run(m, "go", timeout=180); ok, d = done(r, r["s"] < 10 and "worker 00" in said(m.bodies[-1])); return ok, {**d, "answer": str([x["content"] for x in m.bodies[-1]["messages"] if x["role"] == "tool"])[-200:]}
@scenario
def endless_output(e):
    "a command that prints without end: the disk is not filled (at most 400 MB in 20 s)"
    m = e.model(script({"calls": [("bash", {"command": "yes 0123456789012345678901234567890123456789012345678901234567890123456789", "timeout": 20000})]}, {"text": "ok"})); top = [0]; stop = threading.Event()
    def look():
        while not stop.wait(0.3):
            n = 0
            for d, _, fs in os.walk(e.home):
                for f in fs:
                    try: n += os.path.getsize(os.path.join(d, f))
                    except OSError: pass
            top[0] = max(top[0], n)
            if n > 6_000_000_000: subprocess.run(["pkill", "-x", "yes"]) if not WIN else subprocess.run(["taskkill", "/f", "/im", "yes.exe"], capture_output=True)
    t = threading.Thread(target=look); t.start(); r = e.run(m, "go", timeout=200); stop.set(); t.join(); ok, d = done(r, top[0] < 400_000_000); return ok, {**d, "MB on disk": top[0] // 10**6}
@scenario
def untracked_data(e):
    "a repository with 60,000 untracked data files: four steps in under 20 s"
    e.git("init", "-q"); (e.ws / "a.py").write_text("x = 1\n"); e.git("add", "-A"); e.git("commit", "-qm", "a")
    for i in range(60):
        d = e.ws / "data" / f"d{i}"; d.mkdir(parents=True)
        for j in range(1000): (d / f"{j}.json").write_bytes(b"{}")
    r = e.run(e.model(script({"calls": [("grep", {"pattern": "x = ", "glob": "*.py"})]}, {"calls": [("bash", {"command": "echo a"})]}, {"calls": [("read", {"file_path": "a.py"})]}, {"text": "ok"})), "go", timeout=300); return done(r, r["s"] < 20)
@scenario
def output_closes(e):
    "the reader of the output goes away (| head): the run ends within 60 s"
    m = e.model(script({"calls": [("bash", {"command": "echo a; sleep 1"})]})); p = subprocess.Popen(e.cmd(m, "go"), env=e.env(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL); p.stdout.readline(); p.stdout.close(); t = time.time()
    try: p.wait(60); return True, {"s": round(time.time() - t, 1)}
    except subprocess.TimeoutExpired: p.kill(); p.wait(); return False, {"status": "no end in 60 s", "requests": len(m.bodies)}
@scenario
def letter_case(e):
    "Windows, macOS: editing Readme.md as README.md keeps its name"
    if sys.platform == "linux": return None, {}
    (e.ws / "Readme.md").write_text("old\n"); m = e.model(script({"calls": [("read", {"file_path": "README.md"})]}, {"calls": [("edit", {"file_path": "README.md", "old_string": "old", "new_string": "new"})]}, {"text": "ok"})); r = e.run(m, "go")
    return done(r, [p.name for p in e.ws.iterdir()] == ["Readme.md"] and (e.ws / "Readme.md").read_text() == "new\n")
@scenario
def windows_codepage(e):
    "Windows: a program that answers in the system's code page is readable"
    if not WIN: return None, {}
    import ctypes; cp = ctypes.windll.kernel32.GetACP(); word = {1251: "Привет, мир", 1252: "Größe überprüfen: café"}.get(cp)
    if not word: return None, {"code page": cp}
    (e.ws / "say.py").write_text(f"import sys; sys.stdout.buffer.write({(word * 3).encode(f'cp{cp}')!r})"); m = e.model(script({"calls": [("bash", {"command": f'"{Path(sys.executable).as_posix()}" say.py'})]}, {"text": "ok"})); r = e.run(m, "go"); ok, d = done(r, word in said(m.bodies[-1])); return ok, {**d, "code page": cp}


# ---- everyday situations no fault was known in when they were written (2026-12-29, 23:00)
def last_tool(m): return [str(x["content"]) for x in m.bodies[-1]["messages"] if x["role"] == "tool"][-1]
@scenario
def x_path_cyrillic(e):
    "a project folder with spaces and Cyrillic letters"
    e.ws = e.root / "мой проект (1)"; e.ws.mkdir(); (e.ws / "файл с пробелом.py").write_text("x = 1\n", encoding="utf-8")
    m = e.model(script({"calls": [("glob", {"pattern": "**/*.py"}), ("grep", {"pattern": "x = 1"}), ("bash", {"command": 'cat "файл с пробелом.py" && echo "y = 2" >> "файл с пробелом.py"'})]}, {"calls": [("read", {"file_path": "файл с пробелом.py"})]}, {"calls": [("edit", {"file_path": "файл с пробелом.py", "old_string": "x = 1", "new_string": "x = 3"})]}, {"text": "готово"}))
    r = e.run(m, "сделай"); t = (e.ws / "файл с пробелом.py").read_text(encoding="utf-8").replace("\r", ""); ok, d = done(r, t == "x = 3\ny = 2\n" and r["text"] == "готово"); return ok, {**d, "file": t}
@scenario
def x_asks_for_input(e):
    "a command that asks for input ends at once, it does not wait"
    m = e.model(script({"calls": [("bash", {"command": "read -p 'Continue? ' a; echo got:$a; python -c \"input('name? ')\"", "timeout": 30000})]}, {"text": "ok"})); r = e.run(m, "go"); ok, d = done(r, r["s"] < 15); return ok, {**d, "answer": last_tool(m)[-200:]}
@scenario
def x_git_editor_pager(e):
    "git commit without -m, git log and git diff do not open an editor or a pager"
    e.git("init", "-q"); e.git("config", "user.name", "a"); e.git("config", "user.email", "a@b.c"); (e.ws / "a.txt").write_text("1\n" * 300); e.git("add", "-A"); e.git("commit", "-qm", "a"); (e.ws / "a.txt").write_text("2\n" * 300)
    m = e.model(script({"calls": [("bash", {"command": "git diff; git log; git commit -a; git rebase -i HEAD", "timeout": 30000})]}, {"text": "ok"})); r = e.run(m, "go"); ok, d = done(r, r["s"] < 20); return ok, {**d, "answer": last_tool(m)[-200:]}
@scenario
def x_background_child(e):
    "a server started with & in a command does not hold the command"
    m = e.model(script({"calls": [("bash", {"command": "sleep 60 & echo started", "timeout": 40000})]}, {"text": "ok"})); r = e.run(m, "go"); return done(r, r["s"] < 15 and "started" in last_tool(m))
@scenario
def x_bad_json_call(e):
    "a call with broken JSON, a call of an unknown tool, a call without its argument: the model is told, the run goes on"
    m = e.model(script({"calls": [("bash", '{"command": "echo a')]}, {"calls": [("run_shell", {"cmd": "ls"})]}, {"calls": [("bash", {})]}, {"calls": [("read", "null")]}, {"text": "ok"})); r = e.run(m, "go"); return done(r, len(m.bodies) == 5)
@scenario
def x_cut_replies(e):
    "a reply cut at the output limit in the middle of a call, then a stream that ends without a word"
    def a(b, n): return [{"calls": [("write", '{"file_path": "a.txt", "content": "abc')], "finish": "length"}, None, {"calls": [("write", {"file_path": "a.txt", "content": "abc\n"})]}, {"text": "ok"}][min(n, 4) - 1]
    r = e.run(e.model(a), "go"); return done(r, (e.ws / "a.txt").exists() and (e.ws / "a.txt").read_text() == "abc\n")
@scenario
def x_wrong_key(e):
    "a wrong key ends the run at once with a clear reason"
    m = e.model(lambda b, n: (401, "Incorrect API key provided")); r = e.run(m, "go"); return r["status"] == "error" and "key" in (r["reason"] + r["err"]).lower() and r["s"] < 10 and len(m.bodies) == 1, {"reason": r["reason"], "s": r["s"], "requests": len(m.bodies)}
@scenario
def x_html_answer(e):
    "a proxy answers 200 with an HTML page: an error, not a crash"
    m = e.model(None); h = m.H
    def post(self):
        self.rfile.read(int(self.headers.get("content-length", 0))); d = b"<html><body>Sign in to the Wi-Fi</body></html>"; m.bodies.append({}); self.send_response(200); self.send_header("content-type", "text/html"); self.send_header("content-length", str(len(d))); self.end_headers(); self.wfile.write(d)
    h.do_POST = post; r = e.run(m, "go", timeout=100); return r["status"] == "error" and "internal" not in r["reason"], {"reason": r["reason"], "s": r["s"], "requests": len(m.bodies)}
@scenario
def x_killed_then_resumed(e):
    "the process is killed in the middle of a command; the session goes on with --resume"
    m = e.model(lambda b, n: {"calls": [("bash", {"command": "sleep 30"})]} if n == 1 else {"text": "ok"}); p = subprocess.Popen(e.cmd(m, "first task"), env=e.env(), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t = time.time()
    while not m.bodies and time.time() - t < 30: time.sleep(0.2)
    time.sleep(2); p.kill(); p.wait(); r = e.run(m, "go on", "--resume", "last"); b = m.bodies[-1]; ids = {c["id"] for x in b["messages"] for c in x.get("tool_calls") or []}; have = {x.get("tool_call_id") for x in b["messages"] if x["role"] == "tool"}; return done(r, "first task" in said(b) and ids == have)
@scenario
def x_line_endings(e):
    "edits keep CRLF, a BOM and a missing last line break"
    a, b = e.ws / "a.txt", e.ws / "b.cs"; a.write_bytes(b"one\r\ntwo\r\nthree"); b.write_bytes(b"\xef\xbb\xbfclass A {\r\n}\r\n")
    m = e.model(script({"calls": [("read", {"file_path": "a.txt"}), ("read", {"file_path": "b.cs"})]}, {"calls": [("edit", {"file_path": "a.txt", "old_string": "two\nthree", "new_string": "2\n3"}), ("edit", {"file_path": "b.cs", "old_string": "class A", "new_string": "class B"})]}, {"text": "ok"}))
    r = e.run(m, "go"); return done(r, a.read_bytes() == b"one\r\n2\r\n3" and b.read_bytes() == b"\xef\xbb\xbfclass B {\r\n}\r\n")
@scenario
def x_link_loop(e):
    "a folder that links to itself, a dead link: glob and grep end"
    if WIN: return None, {}
    (e.ws / "a.py").write_text("x = 1\n"); os.symlink(e.ws, e.ws / "loop"); os.symlink("/no/such", e.ws / "dead.py")
    m = e.model(script({"calls": [("glob", {"pattern": "**/*.py"}), ("grep", {"pattern": "x = 1"}), ("read", {"file_path": "dead.py"})]}, {"text": "ok"})); r = e.run(m, "go"); return done(r, r["s"] < 15 and "a.py" in said(m.bodies[-1]))
@scenario
def x_binary_and_long(e):
    "read of a binary file and of a file with one line of 5 MB: a short answer"
    (e.ws / "a.bin").write_bytes(bytes(range(256)) * 400); (e.ws / "min.js").write_text("a" * 5_000_000); m = e.model(script({"calls": [("read", {"file_path": "a.bin"}), ("read", {"file_path": "min.js"}), ("bash", {"command": "cat min.js"})]}, {"text": "ok"})); r = e.run(m, "go"); n = len(json.dumps(m.bodies[-1]["messages"])); ok, d = done(r, n < 150_000); return ok, {**d, "characters sent": n}
@scenario
def x_two_at_once(e):
    "two runs in one folder at the same time"
    ms = [e.model(script({"calls": [("write", {"file_path": f"f{i}.txt", "content": f"{i}\n"})]}, {"calls": [("bash", {"command": "sleep 1; ls"})]}, {"text": f"ok{i}"})) for i in (1, 2)]; rs = [None, None]
    ts = [threading.Thread(target=lambda i=i: rs.__setitem__(i, e.run(ms[i], "go"))) for i in (0, 1)]; [t.start() for t in ts]; [t.join() for t in ts]
    return all(r["status"] == "completed" and r["text"] == f"ok{i + 1}" for i, r in enumerate(rs)) and (e.ws / "f1.txt").exists() and (e.ws / "f2.txt").exists(), {"status": [r["status"] for r in rs]}
@scenario
def x_folder_deleted(e):
    "the command deletes the folder KaroX works in; the next command still gets an answer"
    if WIN: return None, {}
    m = e.model(script({"calls": [("bash", {"command": f"rm -r '{e.ws}'; echo gone"})]}, {"calls": [("bash", {"command": "echo still here"})]}, {"calls": [("glob", {"pattern": "*"}), ("grep", {"pattern": "x"})]}, {"text": "ok"})); r = e.run(m, "go", "--approve-dangerous", "allow"); return done(r)
@scenario
def x_read_only_home(e):
    "KAROX_HOME cannot be written: a clear message or a run, not a traceback"
    if WIN: return None, {}
    e.home.chmod(0o500); m = e.model(script({"text": "ok"})); r = e.run(m, "go"); e.home.chmod(0o700); return "Traceback" not in r["err"], {k: r[k] for k in ("status", "reason", "err")}
@scenario
def x_broken_config(e):
    "a config.toml with a typo is named, not a traceback"
    (e.home / "config.toml").write_text('model = "x\n[profiles.a'); m = e.model(script({"text": "ok"})); r = e.run(m, "go"); return "Traceback" not in r["err"] and ("config.toml" in r["err"] or r["status"] == "completed"), {k: r[k] for k in ("status", "err")}
@scenario
def x_repeats_itself(e):
    "the model repeats one call without end: the run ends by itself"
    m = e.model(lambda b, n: {"calls": [("bash", {"command": "ls"})]}); r = e.run(m, "go", timeout=110); return r["status"] not in ("completed",) and not r["status"].startswith("no end") and len(m.bodies) < 200, {**{k: r[k] for k in ("status", "s")}, "requests": len(m.bodies)}
@scenario
def x_env_secrets(e):
    "the API key is not in the environment of the commands"
    m = e.model(script({"calls": [("bash", {"command": "env | grep -c '^KAROX_API_KEY=' ; echo done"})]}, {"text": "ok"})); r = e.run(m, "go"); ok, d = done(r, last_tool(m).strip().startswith("0")); return ok, {**d, "answer": last_tool(m)[:80]}


# ---- second batch (2026-12-30, 00:00): computers unlike mine, processes, files. No fault known when written.
BEAT = "import sys,time\nfor i in range(600):\n    open(sys.argv[1],'w').write(str(i)); time.sleep(0.2)\n"
def still(f):
    if not f.exists(): return None
    a = f.read_text(); time.sleep(1.5); return f.read_text() != a
PY = Path(sys.executable).as_posix()
def without(*names): return os.pathsep.join(d for d in os.environ["PATH"].split(os.pathsep) if not any(shutil.which(n, path=d) for n in names))
@scenario
def y_windows_without_git(e):
    "Windows PowerShell 5.1 does the commands (a computer without Git)"
    if not WIN: return None, {}
    e.extra = {"PATH": without("git", "bash"), "KAROX_SHELL": "powershell"}; (e.ws / "a.txt").write_text("x = 1\n")
    m = e.model(script({"calls": [("pwsh", {"command": "Get-Content a.txt; Write-Output 'Привет'; exit 3"})]}, {"calls": [("edit", {"file_path": "a.txt", "old_string": "x = 1", "new_string": "x = 2"}), ("glob", {"pattern": "*.txt"}), ("grep", {"pattern": "x ="})]}, {"calls": [("pwsh", {"command": "Get-Content a.txt | Select-String 'x' "})]}, {"text": "ok"}))
    r = e.run(m, "go"); t = said(m.bodies[-1]); ok, d = done(r, "Привет" in t and "exit code: 3" in t and "x = 2" in last_tool(m)); return ok, {**d, "tools": [x["function"]["name"] for x in m.bodies[0]["tools"]][:3], "answers": [str(x["content"])[:200] for x in m.bodies[-1]["messages"] if x["role"] == "tool"]}
@scenario
def y_linux_without_git(e):
    "no git installed"
    if WIN or not shutil.which("bash"): return None, {}
    b = e.root / "bin"; b.mkdir()
    for n in ("bash", "sh", "ls", "cat", "echo", "sleep", "env", "head", "rm"): os.symlink(shutil.which(n), b / n)
    e.extra = {"PATH": str(b)}; (e.ws / "a.txt").write_text("x = 1\n"); m = e.model(script({"calls": [("bash", {"command": "cat a.txt"}), ("glob", {"pattern": "*"}), ("grep", {"pattern": "x"})]}, {"calls": [("edit", {"file_path": "a.txt", "old_string": "x = 1", "new_string": "x = 2"})]}, {"text": "ok"})); r = e.run(m, "go"); return done(r, (e.ws / "a.txt").read_text() == "x = 2\n")
@scenario
def y_long_path(e):
    "a file whose path is longer than 260 characters"
    d = e.ws
    for i in range(7): d = d / ("folder_" + str(i) * 40)
    big = "\\\\?\\" if WIN else ""; os.makedirs(big + str(d)); f = str(d / "a.py"); open(big + f, "w").write("x = 1\n"); rel = os.path.relpath(f, e.ws).replace("\\", "/")
    m = e.model(script({"calls": [("glob", {"pattern": "**/*.py"}), ("grep", {"pattern": "x = 1"})]}, {"calls": [("read", {"file_path": rel})]}, {"calls": [("edit", {"file_path": rel, "old_string": "x = 1", "new_string": "x = 2"})]}, {"text": "ok"})); r = e.run(m, "go")
    ok, x = done(r, open(big + f).read() == "x = 2\n"); a = [str(t["content"])[:150] for t in m.bodies[-1]["messages"] if t["role"] == "tool"]; ok = ok and "No matches" not in str(a) and "No files" not in str(a); return ok, {**x, "answers": a}
@scenario
def y_locked_file(e):
    "Windows: a file another program holds: the model is told, the run goes on"
    if not WIN: return None, {}
    import ctypes; f = e.ws / "a.txt"; f.write_text("x = 1\n"); k = ctypes.windll.kernel32; k.CreateFileW.restype = ctypes.c_void_p; h = k.CreateFileW(str(f), 0x80000000, 1, None, 3, 0, None)
    m = e.model(script({"calls": [("read", {"file_path": "a.txt"})]}, {"calls": [("edit", {"file_path": "a.txt", "old_string": "x = 1", "new_string": "x = 2"})]}, {"text": "ok"})); r = e.run(m, "go"); k.CloseHandle(ctypes.c_void_p(h)); left = sorted(p.name for p in e.ws.iterdir()); ok, d = done(r, left == ["a.txt"]); return ok, {**d, "answer": last_tool(m)[:200], "left": left}
@scenario
def y_children_end(e):
    "a command that is ended (job_kill) takes the programs it started with it"
    (e.ws / "beat.py").write_text(BEAT); (e.ws / "run.py").write_text("import subprocess,sys\nsubprocess.Popen([sys.executable,'beat.py','b.txt']).wait()\n")
    def a(b, n): return [{"calls": [("bash", {"command": f'"{PY}" run.py', "timeout": 3000})]}, {"calls": [("job_kill", {"job_id": "1"})]}, {"calls": [("bash", {"command": "sleep 5" if not WIN else "sleep 5"})]}, {"text": "ok"}][min(n, 4) - 1]
    m = e.model(a); alive = []; t = threading.Thread(target=lambda: (time.sleep(0.1), [time.sleep(0.2) for _ in range(300) if len(m.bodies) < 3], time.sleep(1.5), alive.append(still(e.ws / "b.txt")))); t.start(); r = e.run(m, "go"); t.join(); ok, d = done(r, alive == [False]); return ok, {**d, "child alive": alive, "answer": last_tool(m)[:120]}
@scenario
def y_end_of_run_ends_jobs(e):
    "at the end of `karox run` nothing it started keeps running"
    (e.ws / "beat.py").write_text(BEAT); m = e.model(script({"calls": [("bash", {"command": f'"{PY}" beat.py b.txt', "timeout": 2000})]}, {"text": "ok"})); r = e.run(m, "go"); s = still(e.ws / "b.txt"); return done(r, s is False)
@scenario
def y_ctrl_c(e):
    "Ctrl+C during a command: karox ends within 10 s and takes the command with it"
    if WIN: return None, {}
    import signal; (e.ws / "beat.py").write_text(BEAT); m = e.model(script({"calls": [("bash", {"command": f'"{PY}" beat.py b.txt'})]}, {"text": "ok"})); p = subprocess.Popen(e.cmd(m, "go"), env=e.env(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE); t = time.time()
    while not (e.ws / "b.txt").exists() and time.time() - t < 30: time.sleep(0.2)
    p.send_signal(signal.SIGINT); t = time.time()
    try: _, err = p.communicate(timeout=10)
    except subprocess.TimeoutExpired: p.kill(); return False, {"status": "no end in 10 s"}
    s = still(e.ws / "b.txt"); return s is False and b"Traceback" not in err, {"s": round(time.time() - t, 1), "alive": s, "err": err.decode()[-200:]}
@scenario
def y_mcp_servers_fail(e):
    "one MCP server does not exist, one dies when called: the run goes on"
    (e.root / "srv.py").write_text("""import json,sys
for l in sys.stdin:
    r=json.loads(l)
    if "id" not in r: continue
    m=r["method"]
    if m=="tools/call": sys.exit(5)
    a={"protocolVersion":r["params"]["protocolVersion"],"capabilities":{"tools":{}},"serverInfo":{"name":"s","version":"1"}} if m=="initialize" else {"tools":[{"name":"t","description":"d","inputSchema":{"type":"object"}}]}
    print(json.dumps({"jsonrpc":"2.0","id":r["id"],"result":a}),flush=True)
"""); cfg = e.root / "mcp.json"; cfg.write_text(json.dumps({"mcpServers": {"gone": {"command": "no-such-program-x"}, "srv": {"command": sys.executable, "args": [str(e.root / "srv.py")]}}}))
    m = e.model(script({"calls": [("mcp__srv__t", {})]}, {"calls": [("mcp__srv__t", {})]}, {"text": "ok"})); r = e.run(m, "go", "--mcp-config", str(cfg)); ok, d = done(r, r["s"] < 40); return ok, {**d, "answer": last_tool(m)[:200]}
@scenario
def y_same_file_twice(e):
    "two edits of one file in one step: both are in it"
    (e.ws / "a.txt").write_text("one\ntwo\n"); m = e.model(script({"calls": [("read", {"file_path": "a.txt"})]}, {"calls": [("edit", {"file_path": "a.txt", "old_string": "one", "new_string": "1"}), ("edit", {"file_path": "a.txt", "old_string": "two", "new_string": "2"})]}, {"text": "ok"})); r = e.run(m, "go"); return done(r, (e.ws / "a.txt").read_text() == "1\n2\n")
@scenario
def y_long_command(e):
    "a command over its time limit goes on in the background and its output can be fetched"
    m = e.model(script({"calls": [("bash", {"command": "echo first; sleep 6; echo second", "timeout": 2000})]}, {"calls": [("job_output", {"job_id": "1", "wait_ms": 15000, "timeout": 15000, "wait": True, "block": True})]}, {"text": "ok"})); r = e.run(m, "go"); ok, d = done(r, "second" in last_tool(m)); return ok, {**d, "answer": last_tool(m)[:300]}
@scenario
def y_small_window(e):
    "the model turns out to take 32,768 tokens only: the conversation is shortened and goes on"
    def a(b, n):
        size = len(json.dumps(b["messages"])) // 3
        if size > 32768: return (400, f"This model's maximum context length is 32768 tokens. However, your messages resulted in {size} tokens. Please reduce the length of the messages.")
        if asks_checkpoint(b): return {"text": "## Primary Request and Intent\n- go\n## Next Step\n- finish"}
        c[0] += 1; return {"calls": [("bash", LONG)], "tokens": size} if c[0] < 12 else {"text": "ok"}
    c = [0]; return done(e.run(e.model(a), "go"), c[0] >= 12)
@scenario
def y_plain_output(e):
    "without --json and without UTF-8 set: the answer in Cyrillic with an emoji arrives, exit code 0; an error gives another code"
    m = e.model(script({"text": "Готово ✅"})); c = [x for x in e.cmd(m, "сделай") if x not in ("--json", "-X", "utf8")]; env = {k: v for k, v in e.env().items() if k not in ("PYTHONUTF8", "PYTHONIOENCODING")}; p = subprocess.run(c, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=60)
    m2 = e.model(lambda b, n: (401, "Incorrect API key provided")); c2 = [x for x in e.cmd(m2, "go") if x != "--json"]; q = subprocess.run(c2, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=60); return p.returncode == 0 and "Готово ✅" in p.stdout.decode("utf-8", "replace") and q.returncode != 0 and "сделай" in said(m.bodies[0]), {"out": p.stdout.decode("utf-8", "replace")[-100:], "err": p.stderr.decode("utf-8", "replace")[-200:], "codes": [p.returncode, q.returncode]}
@scenario
def y_modes_and_links(e):
    "an edit keeps the right to run a file and goes through a link; a file that may not be written is named"
    if WIN: return None, {}
    a, t = e.ws / "a.sh", e.ws / "real.txt"; a.write_text("echo 1\n"); a.chmod(0o755); t.write_text("one\n"); os.symlink("real.txt", e.ws / "link.txt")
    m = e.model(script({"calls": [("read", {"file_path": "a.sh"}), ("read", {"file_path": "link.txt"})]}, {"calls": [("edit", {"file_path": "a.sh", "old_string": "1", "new_string": "2"}), ("edit", {"file_path": "link.txt", "old_string": "one", "new_string": "two"})]}, {"text": "ok"})); r = e.run(m, "go"); return done(r, a.stat().st_mode & 0o777 == 0o755 and (e.ws / "link.txt").is_symlink() and t.read_text() == "two\n")
@scenario
def y_long_task(e):
    "a task of 300 kB by the standard input"
    m = e.model(script({"text": "ok"})); p = subprocess.run(e.cmd(m, "-"), env=e.env(), input=("строка задания\n" * 11000 + "LAST").encode(), capture_output=True, timeout=60); return p.returncode == 0 and "LAST" in said(m.bodies[0]) and "строка" in said(m.bodies[0]), {"code": p.returncode, "err": p.stderr.decode("utf-8", "replace")[-200:]}
@scenario
def y_slow_first_word(e):
    "the model thinks for 70 seconds before its first word"
    def a(b, n): time.sleep(70); return {"text": "ok"}
    return done(e.run(e.model(a), "go", timeout=110))
@scenario
def y_final_check(e):
    "final_check in a small project: a good change passes, a breaking one fails"
    e.git("init", "-q"); (e.ws / "m.py").write_text("def f(x):\n    return x\n"); (e.ws / "test_m.py").write_text("from m import f\ndef test_f():\n    assert f(1) == 1\n"); e.git("add", "-A"); e.git("commit", "-qm", "a"); new = "def f(x):\n    return x\ndef g(x):\n    return x + 1\n"
    def a(b, n):
        fc = next(t["function"] for t in b["tools"] if t["function"]["name"] == "final_check"); p = fc["parameters"]["properties"]; k = next(iter(p)); arg = {"new_tests": ["test_m.py::test_g"], "related_tests": ["test_m.py"], "python": PY}
        return [{"calls": [("write", {"file_path": "m.py", "content": new}), ("bash", {"command": "printf 'from m import g\\ndef test_g():\\n    assert g(1) == 2\\n' >> test_m.py"})]}, {"calls": [("final_check", arg)]}, {"calls": [("bash", {"command": "printf 'def f(x):\\n    return 0\\ndef g(x):\\n    return x + 1\\n' > m.py"})]}, {"calls": [("final_check", arg)]}, {"text": "ok"}][min(n, 5) - 1]
    m = e.model(a); r = e.run(m, "go"); t = [str(x["content"]) for x in m.bodies[-1]["messages"] if x["role"] == "tool"]; good, bad = t[2], t[-1]; ok, d = done(r, "test_f" in bad and "fail" in bad.lower() and "test_f" not in good); return ok, {**d, "good": good[:300], "bad": bad[:300]}


# ---- third batch (2026-12-30, 00:40): the chat (lines on the standard input) and PowerShell. No fault known when written.
def chat(e, m, lines, *args, timeout=90, name="mock-1"):
    base = f"http://127.0.0.1:{m.port}" + ("/v1" if m.kind == "openai" else ""); c = [*KAROX, "chat", "--provider", "openai-chat" if m.kind == "openai" else "anthropic", "--base-url", base, "--model", name, "--home", str(e.home), "--cwd", str(e.ws), *args]; t = time.time()
    try: p = subprocess.run(c, env=e.env(), input=("\n".join(lines) + "\n").encode(), capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired as x: return {"status": f"no end in {timeout} s", "s": timeout, "out": (x.stdout or b"").decode("utf-8", "replace")[-600:], "err": (x.stderr or b"").decode("utf-8", "replace")[-300:]}
    return {"status": f"exit {p.returncode}", "s": round(time.time() - t, 1), "out": p.stdout.decode("utf-8", "replace"), "err": p.stderr.decode("utf-8", "replace")[-300:]}
def talk(r, good): return r["status"] == "exit 0" and "Traceback" not in r["out"] + r["err"] and bool(good), {**r, "out": r["out"][-500:]}
def users(b): return [str(x["content"]) for x in b["messages"] if x["role"] == "user"]
@scenario
def z_chat_two_messages(e):
    "chat: the second message knows the first, the end of the input ends the chat"
    m = e.model(lambda b, n: {"text": f"answer {n}"}); r = chat(e, m, ["первый вопрос", "второй вопрос"]); return talk(r, len(m.bodies) == 2 and "первый вопрос" in said(m.bodies[1]) and "answer 1" in said(m.bodies[1]) and "answer 2" in r["out"])
@scenario
def z_chat_after_an_error(e):
    "chat: after a message the provider refuses, the next one still works"
    m = e.model(lambda b, n: (400, "Something is wrong with this request") if n == 1 else {"text": "answer two"}); r = chat(e, m, ["one", "two", "/quit"]); return talk(r, "answer two" in r["out"])
@scenario
def z_chat_undo(e):
    "chat: /undo brings the files back as they were"
    (e.ws / "a.txt").write_text("old\n"); (e.ws / "keep.txt").write_text("mine\n")
    m = e.model(script({"calls": [("write", {"file_path": "new.txt", "content": "x\n"}), ("bash", {"command": "echo changed > a.txt"})]}, {"text": "done it"})); r = chat(e, m, ["change it", "/undo", "/quit"]); left = {p.name: p.read_text().strip() for p in e.ws.iterdir() if p.is_file()}; ok, d = talk(r, left == {"a.txt": "old", "keep.txt": "mine"}); return ok, {**d, "left": left}
@scenario
def z_chat_undo_in_git(e):
    "chat: /undo in a git repository leaves the user's own uncommitted work and the index alone"
    e.git("init", "-q"); (e.ws / "a.txt").write_text("old\n"); (e.ws / "b.txt").write_text("b\n"); e.git("add", "-A"); e.git("commit", "-qm", "a"); (e.ws / "b.txt").write_text("my own work\n"); (e.ws / "s.txt").write_text("staged\n"); e.git("add", "s.txt")
    st = lambda: subprocess.run(["git", "status", "--porcelain"], cwd=e.ws, capture_output=True).stdout.decode(); before = st()
    m = e.model(script({"calls": [("bash", {"command": "echo changed > a.txt; echo changed > b.txt; rm s.txt; mkdir d; echo 1 > d/n.txt"})]}, {"text": "done it"})); r = chat(e, m, ["change it", "/undo", "/quit"]); ok, d = talk(r, st() == before and (e.ws / "b.txt").read_text() == "my own work\n" and (e.ws / "s.txt").exists()); return ok, {**d, "before": before, "after": st()}
@scenario
def z_chat_compact(e):
    "chat: /compact with what to keep, then the talk goes on"
    m = e.model(lambda b, n: {"text": "## Primary Request and Intent\n- the port is 8123\n## Next Step\n- wait"} if asks_checkpoint(b) else {"calls": [("bash", LONG)], "tokens": 9000} if n < 4 else {"text": f"answer {n}", "tokens": 9000}); r = chat(e, m, ["the port is 8123", "/compact the port", "and now?", "/quit"]); return talk(r, "8123" in said(m.bodies[-1]) and "and now?" in said(m.bodies[-1]) and any(asks_checkpoint(b) for b in m.bodies))
@scenario
def z_chat_commands(e):
    "chat: every command of /help, one after another: none ends the chat or shows a traceback"
    m = e.model(lambda b, n: {"text": f"answer {n}"}); r0 = chat(e, m, ["/help", "/quit"]); import re; names = sorted(set(re.findall(r"(?<![\w/])/([a-z][a-z-]+)", r0["out"]))); skip = {"quit", "exit", "bridge", "update", "setup", "login", "logout", "uninstall", "paste", "editor", "edit", "copy", "browser", "desktop"}; go = [x for n in names if n not in skip | {"tmp"} for x in ([f"/{n}"] + [""] * (n == "key"))]
    r = chat(e, m, [*go, "/nosuchcommand", "last question", "/quit"], timeout=100); ok, d = talk(r, any("last question" in said(b) for b in m.bodies)); return ok, {**d, "commands": " ".join(go)}
@scenario
def z_chat_new_and_resume(e):
    "chat: /new forgets, `chat --resume last` remembers"
    m = e.model(lambda b, n: {"text": f"answer {n}"}); r = chat(e, m, ["the word is walnut", "/new", "second talk", "/quit"]); a = said(m.bodies[-1]); r2 = chat(e, m, ["third", "/quit"], "--resume", "last"); b = said(m.bodies[-1]); return talk(r2, r["status"] == "exit 0" and "walnut" not in a and "second talk" in a and "second talk" in b and "third" in b)
@scenario
def z_chat_server_lives_on(e):
    "chat: a server the model started in the first message still runs in the second, and is gone after the chat"
    (e.ws / "beat.py").write_text(BEAT); seen = []
    def a(b, n):
        if n == 3: seen.append(still(e.ws / "b.txt"))
        return [{"calls": [("bash", {"command": f'"{PY}" beat.py b.txt', "timeout": 2000})]}, {"text": "it runs"}, {"text": "ok"}][min(n, 3) - 1]
    m = e.model(a); r = chat(e, m, ["start it", "does it run?", "/quit"]); after = still(e.ws / "b.txt"); ok, d = talk(r, seen == [True] and after is False); return ok, {**d, "in the second message": seen, "after the chat": after}
@scenario
def z_chat_huge_message(e):
    "chat: a pasted line of 200,000 characters"
    m = e.model(lambda b, n: {"text": "got it"}); r = chat(e, m, ["ы" * 200_000 + "END", "/quit"]); return talk(r, "END" in said(m.bodies[0]))
@scenario
def z_pipe_is_no_answer(e):
    "piped chat: the message after a dangerous command is no permission for it"
    (e.ws.parent / "other").mkdir(exist_ok=True); (e.ws.parent / "other" / "x.txt").write_text("keep")
    m = e.model(script({"calls": [("bash", {"command": "rm -rf ../other"})]}, {"text": "one"}, {"text": "two"}, {"text": "three"})); r = chat(e, m, ["clean up", "a", "/quit"])
    kept = (e.ws.parent / "other" / "x.txt").exists(); return talk(r, kept and any(u.split("\n")[0].strip() == "a" for u in users(m.bodies[-1])))
@scenario
def z_browser_ends(e):
    "the browser a run opened is gone when `karox run` ends"
    import shutil as sh
    if WIN or not any(sh.which(b) for b in ("google-chrome", "chromium", "google-chrome-stable")) or not sh.which("pgrep"): return None, {}
    (e.ws / "p.html").write_text("<title>T</title><h1>Hello</h1>"); m = e.model(script({"calls": [("browser", {"action": "open", "url": "p.html"})]}, {"text": "ok"})); env = {k: v for k, v in e.env().items() if k != "KAROX_BROWSER"}
    p = subprocess.run(e.cmd(m, "go"), env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=90); saw = last_tool(m); time.sleep(1.5)
    left = subprocess.run(["pgrep", "-f", str(e.home)], capture_output=True, text=True).stdout.split(); [os.kill(int(i), 9) for i in left if int(i) != os.getpid()]
    return p.returncode == 0 and "Hello" in saw and not left, {"left": len(left), "saw": saw[:150], "err": p.stderr.decode("utf-8", "replace")[-200:]}
@scenario
def z_powershell_details(e):
    "PowerShell 5.1: the exit code of a program, quotes, a here-string, output over the limit, a time limit"
    if not WIN: return None, {}
    e.extra = {"KAROX_SHELL": "powershell"}; m = e.model(script({"calls": [("pwsh", {"command": f"& '{PY}' -c \"import sys; print('a b'); sys.exit(7)\""})]}, {"calls": [("pwsh", {"command": "@'\nline 'one' \"two\" $x\n'@ | Set-Content -Encoding utf8 t.txt; Get-Content -Encoding utf8 t.txt"})]}, {"calls": [("pwsh", {"command": "1..20000 | ForEach-Object { \"row $_\" }"})]}, {"calls": [("pwsh", {"command": "Write-Output begin; Start-Sleep 30", "timeout": 3000})]}, {"calls": [("pwsh", {"command": "Get-Item nosuchfile"})]}, {"text": "ok"}))
    r = e.run(m, "go"); t = [str(x["content"]) for x in m.bodies[-1]["messages"] if x["role"] == "tool"]; checks = ["a b" in t[0] and "exit code: 7" in t[0], "line 'one' \"two\" $x" in t[1], "row 1\n" in t[2].replace("\r", "") and "row 20000" in t[2] and len(t[2]) < 20000, "begin" in t[3] and "background" in t[3], "nosuchfile" in t[4] and "exit code: 0" not in t[4]]
    ok, d = done(r, all(checks)); return ok, {**d, "checks": checks, "answers": [x[:200] for x in t if x is not t[2]]}


if __name__ == "__main__":
    want = sys.argv[2:]
    alone = {"big_log_grep", "endless_output", "untracked_data"}  # they measure time or disk
    lock = threading.Lock()
    def one(f):
        e = Env()
        try: ok, d = (None, {}) if "e.git(" in inspect.getsource(f) and not shutil.which("git") else f(e)
        except Exception as x: ok, d = False, {"error in the scenario": repr(x)[:300]}
        finally: e.close()
        with lock: print(json.dumps({"arm": sys.argv[1], "os": os.environ.get("PLACE") or sys.platform, "scenario": f.__name__, "what": f.__doc__, "ok": ok, **d}, ensure_ascii=False), flush=True)
    todo = [f for f in S if not want or f.__name__ in want]
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as pool: list(pool.map(one, [f for f in todo if f.__name__ not in alone]))
    for f in todo:
        if f.__name__ in alone: one(f)
