"""Inside the task container: plays the recorded tool calls of a KaroX session again, no model. Same protocol as drive.py;
config: {"session": path of session.jsonl in the container}. A recorded round ends with its `event` line."""
import asyncio, json, sys, time
from pathlib import Path
from karox6.core.session import Session, SessionConfig
from karox6.providers.scripted import ScriptedProvider, Turn

def rounds(path):
    out, turns = [], []
    for line in open(path, encoding="utf-8"):
        d = json.loads(line)
        if d["kind"] == "message" and d["message"]["role"] == "assistant":
            m = d["message"]
            turns.append(Turn(text=m.get("content") or "", calls=[(c["name"], c["arguments"]) for c in m.get("tool_calls") or []]))
        elif d["kind"] == "event": out.append(turns); turns = []
    return out

async def main():
    s = json.loads(sys.stdin.readline()); recorded = rounds(s["config"]["session"])
    provider = ScriptedProvider([])
    session = Session(SessionConfig(model="replay", workspace=Path("/app"), home=Path("/root/.karox6"), final_check=True, context_window=100_000_000, context_limit=100_000_000), provider)
    while line := await asyncio.to_thread(sys.stdin.readline):
        r = json.loads(line); began = time.time(); out = {}; errors = 0
        turns = recorded[r["round"] - 1]; provider.turns.extend(turns)
        async for e in session.run(r["prompt"]):
            if e.type == "tool_finished": errors += e.is_error
            if e.type == "run_finished": out = {"status": e.status, "reason": e.reason[:200], "steps": e.steps}
        print(json.dumps({**out, "usage": {}, "round": r["round"], "s": round(time.time() - began), "context": 0,
                          "notes": {"recorded steps": len(turns), "tool errors": errors, "left": len(provider.turns) - provider._index}}), flush=True)
asyncio.run(main())
