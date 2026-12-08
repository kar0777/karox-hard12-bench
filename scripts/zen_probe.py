"""Probe OpenCode Zen free models without a personal key (anonymous / 'public').

    python3 zen_probe.py muse-ember-1.1-free
"""
import concurrent.futures as cf, json, sys, time, urllib.error, urllib.request
MODEL = sys.argv[1] if len(sys.argv) > 1 else "muse-ember-1.1-free"
BASE = "https://opencode.ai/zen/v1"


def call(body, auth):
    h = {"Content-Type": "application/json"}
    if auth:
        h["Authorization"] = f"Bearer {auth}"
    req = urllib.request.Request(BASE + "/chat/completions", data=json.dumps(body).encode(), headers=h)
    t = time.time()
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.status, dict(r.headers), json.loads(r.read() or b"{}"), time.time() - t
    except urllib.error.HTTPError as e:
        return e.code, dict(e.headers), {"error": e.read().decode("utf-8", "replace")[:300]}, time.time() - t
    except Exception as e:  # noqa: BLE001
        return 0, {}, {"error": repr(e)[:200]}, time.time() - t


def rl(h):
    return {k: v for k, v in h.items() if "limit" in k.lower() or k.lower() == "retry-after"}


tiny = {"model": MODEL, "max_tokens": 16, "messages": [{"role": "user", "content": "Reply OK"}]}
tool = {"model": MODEL, "max_tokens": 300, "messages": [{"role": "user", "content": "What is 17*23? Use the calc tool."}],
        "tools": [{"type": "function", "function": {"name": "calc", "description": "evaluate arithmetic",
                   "parameters": {"type": "object", "properties": {"expr": {"type": "string"}}, "required": ["expr"]}}}]}
for auth in (None, "public"):
    s, h, b, dt = call(tiny, auth)
    print("AUTH", auth, s, f"{dt:.1f}s", str(b.get("error", ""))[:200], rl(h), b.get("usage"))
    if s != 200:
        continue
    s, h, b, dt = call(tool, auth)
    msg = (b.get("choices") or [{}])[0].get("message", {})
    print("TOOL", s, f"{dt:.1f}s", json.dumps(msg.get("tool_calls"))[:160], str(b.get("error", ""))[:200])
    codes = [call(tiny, auth)[0] for _ in range(30)]
    print("SEQ30", {c: codes.count(c) for c in set(codes)})
    for n in (8, 16, 32):
        with cf.ThreadPoolExecutor(n) as ex:
            res = list(ex.map(lambda _: call(tiny, auth), range(n)))
        print(f"PAR{n}", sorted(r[0] for r in res), [str(r[2].get("error"))[:150] for r in res if r[0] != 200][:2])
    break
