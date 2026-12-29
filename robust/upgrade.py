"""upgrade.py OLD_PYTHON NEW_PYTHON: conversations, settings and files of one version in the other, both ways."""
import json, sys
from pathlib import Path
import robust as R
old, new = sys.argv[1:3]
def use(py): R.KAROX = [py, "-X", "utf8", "-m", "karox6"]
def two(e, a, b, kind, name):
    def ans(body, n):
        for m in body["messages"]:
            if kind == "openai" and m["role"] == "assistant" and m.get("tool_calls") and not m.get("reasoning_content"): return (400, "The `reasoning_content` in the thinking mode must be passed back to the API.")
        x = [{"reasoning": "hm", "signature": "s1", "text": "I look.", "calls": [("bash", {"command": "echo one > a.txt; echo привет"}), ("write", {"file_path": "b.txt", "content": "b\n"})]}, {"reasoning": "hm", "signature": "s2", "calls": [("read", {"file_path": "good.png"})]}, {"reasoning": "hm", "signature": "s3", "text": "done"}]
        return x[min(n, 3) - 1]
    (e.ws / "good.png").write_bytes(R.png()); m = e.model(ans, kind); use(a); r = e.run(m, "the word is walnut", name=name); k = len(m.bodies); use(b); r2 = e.run(m, "second", "--resume", "last", name=name); t = R.said(m.bodies[-1])
    return r["status"] == r2["status"] == "completed" and "walnut" in t and "second" in t and "привет" in t and len(m.bodies) > k, {"first": r["status"], "second": r2["status"], "reason": r2["reason"], "err": r2["err"][-200:]}
def chats(e, a, b):
    m = e.model(lambda body, n: {"calls": [("bash", {"command": "echo changed > a.txt"})]} if n == 1 else {"text": f"answer {n}"}); (e.ws / "a.txt").write_text("old\n"); use(a); r = R.chat(e, m, ["the word is walnut", "/effort high", "/quit"]); use(b); r2 = R.chat(e, m, ["/sessions", "/undo", "/status", "go on", "/quit"], "--resume", "last"); return R.talk(r2, r["status"] == r2["status"] == "exit 0" and "nothing to undo (only turns of this chat" in r2["out"] and "answer 3" in r2["out"] and (e.ws / "a.txt").read_text() == "changed\n")
def rows():
    for label, a, b in (("old then new", old, new), ("new then old", new, old), ("control, old then old", old, old), ("control, new then new", new, new)):
        for kind, name in (("openai", "mock-1"), ("anthropic", "claude-haiku-5-5"), ("anthropic", "claude-sonnet-5-6")): yield f"{label}: run, {name}", lambda e, a=a, b=b, kind=kind, name=name: two(e, a, b, kind, name)
        yield f"{label}: chat: /undo says it can not take back a turn of another chat, the talk goes on", lambda e, a=a, b=b: chats(e, a, b)
for label, f in rows():
    e = R.Env()
    try: ok, d = f(e)
    except Exception as x: ok, d = False, {"error in the scenario": repr(x)[:300]}
    finally: e.close()
    print("ok  " if ok else "FAIL", label, "" if ok else json.dumps(d, ensure_ascii=False)[:1500], flush=True)
