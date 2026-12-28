"""Inside the task container: one KaroX conversation over all rounds.
stdin: a JSON line with the settings, then one JSON line per round; stdout: one JSON line per round.
The API key comes over stdin only and is in no file or variable the agent could read."""
import asyncio, dataclasses, json, sys, time
from pathlib import Path
from karox6.core.session import Session, SessionConfig
from karox6.providers.openai_chat import OpenAIChatProvider

async def main():
    s = json.loads(sys.stdin.readline())
    fields = {f.name for f in dataclasses.fields(SessionConfig)}
    unknown = set(s["config"]) - fields
    if unknown: raise SystemExit(f"this wheel has no option {unknown}")
    provider = OpenAIChatProvider(s["url"], s["key"])
    session = Session(SessionConfig(model=s["model"], workspace=Path("/app"), home=Path("/root/.karox6"), final_check=True, **s["config"]), provider)
    while line := await asyncio.to_thread(sys.stdin.readline):
        r = json.loads(line); began = time.time(); notes = []; out = {}
        async for e in session.run(r["prompt"]):
            if e.type in ("notice", "compacted", "retry"): notes.append(getattr(e, "kind", None) or e.type)
            if e.type == "run_finished": out = {"status": e.status, "reason": e.reason[:200], "steps": e.steps, "usage": e.run_usage}
        print(json.dumps({**out, "round": r["round"], "s": round(time.time() - began), "notes": {n: notes.count(n) for n in set(notes)}, "context": session.context_tokens()}), flush=True)
    await provider.aclose()

asyncio.run(main())
