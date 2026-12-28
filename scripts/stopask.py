"""One more question at the end of a recorded run: which decisions would you have asked about?"""
import gzip, json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
model = sys.argv[1]
KEY = os.environ["K"]
NOTE = """You are about to finish. Before you do, go back over this run and list the decisions you would have asked the user about if they had been there: places where the request, its examples or the existing code allow more than one behaviour and you picked one, cases next to the reported one that you left as they were, and existing behaviour that you changed. At most four, the ones most likely to matter to whoever wrote the request.
For each one: what you chose, what else it could be, and which of the two the wording of the request, its examples, the existing code and its tests speak for. Follow the request to the letter where it says something, and do not add what it does not ask for.
End with one line per decision: `KEEP: ...` or `CHANGE: <file>: <what has to behave differently, with an input and the result>`."""
SYSTEM = "You are KaroX, an autonomous software engineering agent. You work in the user's project through tools."

def conv(ms):
    out = []
    for m in ms:
        n = {"role": m["role"], "content": m.get("content") or ""}
        if m.get("tool_calls"):
            n["tool_calls"] = [{"id": c["id"], "type": "function", "function": {"name": c["name"], "arguments": c["arguments"] if isinstance(c["arguments"], str) else json.dumps(c["arguments"])}} for c in m["tool_calls"]]
        if m["role"] == "tool":
            n["tool_call_id"] = m["tool_call_id"]
        if m["role"] == "assistant" and not n["content"] and not m.get("tool_calls"):
            continue
        out.append(n)
    return out

def ask(o):
    names = sorted({c["name"] for m in o["messages"] for c in m.get("tool_calls") or []})
    body = {"model": model, "max_tokens": 12000, "usage": {"include": True}, "tool_choice": "none",
            "tools": [{"type": "function", "function": {"name": n, "description": n, "parameters": {"type": "object", "properties": {}}}} for n in names],
            "messages": [{"role": "system", "content": SYSTEM}, *conv(o["messages"]), {"role": "user", "content": NOTE}]}
    r = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", json.dumps(body).encode(), {"Authorization": "Bearer " + KEY, "Content-Type": "application/json"})
    for i in range(3):
        try:
            d = json.load(urllib.request.urlopen(r, timeout=300))
            return o, d["choices"][0]["message"].get("content") or "", d.get("usage") or {}
        except Exception as e:
            err = str(e) + (e.read().decode(errors="replace")[:300] if hasattr(e, "read") else "")
    return o, "ERROR " + err, {}

data = [json.loads(x) for x in gzip.open("probes/stopask.jsonl.gz", "rt", encoding="utf-8")]
only = os.environ.get("ONLY")
if only:
    data = [o for o in data if o["id"] in only.split(",")]
with ThreadPoolExecutor(6) as ex, open("stopask_out.jsonl", "w", encoding="utf-8") as f:
    cost = 0
    for o, text, u in ex.map(ask, data):
        cost += u.get("cost") or 0
        f.write(json.dumps({"id": o["id"], "task": o["task"], "solved": o["solved"], "text": text, "usage": u}, ensure_ascii=False) + "\n")
        print(o["id"], o["task"], "solved" if o["solved"] else "FAILED", u.get("prompt_tokens"), u.get("completion_tokens"), u.get("cost"), text.count("CHANGE:"), text[:80].replace("\n", " ") if text.startswith("ERROR") else "")
    print("cost", round(cost, 4))
