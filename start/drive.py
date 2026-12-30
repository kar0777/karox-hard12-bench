"""Inside the task container: one KaroX session that ends with its first change to a file (or its answer).
stdin: one JSON line with the settings and the task; stdout: one JSON line. The key comes over stdin only."""
import asyncio, dataclasses, json, os, subprocess, sys, time
from pathlib import Path
from karox6.core.session import Session, SessionConfig
from karox6.providers.openai_chat import OpenAIChatProvider

ROOT = Path(os.environ.get("ROOT", "/testbed"))
def changed():
    out = subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=ROOT, text=True, capture_output=True).stdout
    return sorted({l[3:] for l in out.splitlines()})

async def main():
    s = json.loads(sys.stdin.readline())
    known = {f.name for f in dataclasses.fields(SessionConfig)}
    assert set(s["config"]) <= known, "this wheel lacks an option"
    before = set(changed()); began = time.time(); use = []; tools = []; status = "answered"
    provider = OpenAIChatProvider(s["url"], s["key"])
    session = Session(SessionConfig(model=s["model"], workspace=ROOT, home=Path.home() / ".karox6-start", max_steps=60, **s["config"]), provider)
    new = []
    async for e in session.run(s["prompt"]):
        if e.type == "usage": use.append(e.usage)
        if e.type == "assistant_message": tools += [[c.get("name"), str(c.get("arguments"))[:300]] for c in e.tool_calls]
        if e.type == "tool_finished" and (new := [p for p in changed() if p not in before and "__pycache__" not in p and not p.endswith((".pyc", ".log"))]):
            status = "changed"; break
        if e.type == "run_finished": status = e.status
    note = next((m.content for m in session.messages if m.meta.get("kind") == "files"), "")
    print(json.dumps({"status": status, "s": round(time.time() - began), "steps": len(use), "usage": use, "tools": tools, "changed": new, "note": note}), flush=True)
    os._exit(0)

asyncio.run(main())
