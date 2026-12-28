"""Inside the task container: one Claude Code conversation over all rounds; same protocol as drive.py.
Settings as in desktop/run.py (own defaults of the CLI, the lane's native Anthropic endpoint)."""
import json, os, signal, subprocess, sys, threading, time
s = json.loads(sys.stdin.readline()); model = s["model"]; limit = s["config"].pop("max_seconds")
site = s["url"].removesuffix("/v1")
env = {**os.environ, "PATH": "/opt/kx/node/bin:" + os.environ["PATH"], "IS_SANDBOX": "1", "HOME": "/root", "DISABLE_AUTOUPDATER": "1",
       "API_TIMEOUT_MS": "1800000", "ANTHROPIC_BASE_URL": site, "ANTHROPIC_AUTH_TOKEN": s["key"], "CLAUDE_CODE_MAX_OUTPUT_TOKENS": "64000"}
env |= {n: model for n in ("ANTHROPIC_MODEL", "ANTHROPIC_SMALL_FAST_MODEL", "ANTHROPIC_DEFAULT_HAIKU_MODEL", "ANTHROPIC_DEFAULT_SONNET_MODEL",
                           "ANTHROPIC_DEFAULT_OPUS_MODEL", "CLAUDE_CODE_SUBAGENT_MODEL")}
sid = None
os.makedirs("/root/.karox6/sessions", exist_ok=True)
while line := sys.stdin.readline():
    r = json.loads(line); began = time.time(); end = {}; notes = {}; status = "completed"; context = 0
    cmd = ["claude", "-p", "--dangerously-skip-permissions", "--output-format", "stream-json", "--verbose"] + (["--resume", sid] if sid else [])
    p = subprocess.Popen(cmd, cwd="/app", env=env, text=True, encoding="utf-8",
                         errors="replace", stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=sys.stderr, start_new_session=True)
    timer = threading.Timer(limit, lambda: os.killpg(p.pid, signal.SIGKILL)); timer.start()
    p.stdin.write(r["prompt"]); p.stdin.close()
    with open(f"/root/.karox6/sessions/round-{r['round']}.jsonl", "w", encoding="utf-8") as log:
        for text in p.stdout:
            log.write(text.replace(s["key"], "[key]"))
            try: e = json.loads(text)
            except ValueError: continue
            sid = e.get("session_id") or sid
            if e.get("subtype") == "compact_boundary": notes["compacted"] = notes.get("compacted", 0) + 1
            if e.get("type") == "assistant":
                u = (e.get("message") or {}).get("usage") or {}
                context = sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")) or context
            if e.get("type") == "result": end = e
    p.wait(); timer.cancel()
    if not end: status = "limit" if time.time() - began >= limit - 5 else f"exit {p.returncode}"
    elif end.get("is_error"): status = "error"
    u = end.get("usage") or {}
    usage = {"input_tokens": sum(u.get(k) or 0 for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")),
             "cached_tokens": u.get("cache_read_input_tokens") or 0, "output_tokens": u.get("output_tokens") or 0}
    print(json.dumps({"status": status, "reason": str(end.get("result") or "")[:200] if status != "completed" else "", "steps": end.get("num_turns"), "usage": usage,
                      "round": r["round"], "s": round(time.time() - began), "notes": notes, "context": context}), flush=True)
