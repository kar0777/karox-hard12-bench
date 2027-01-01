"""measure.py SESSION: what KaroX's checkpoint of a recorded conversation costs on a local
model, after the same steps as in the recording; before and after the change of 2027-01-01."""
import asyncio, pathlib, shutil, sys, tempfile, time
from karox6.core.config import SessionConfig
from karox6.core.session import Session
from karox6.core.store import resume_kwargs
from karox6.providers import local, make_provider
joined = local._in_one_turn
async def main(name):
    for way in ("before", "after"):
        local._in_one_turn = joined if way == "after" else (lambda m: m)
        home = pathlib.Path(tempfile.mkdtemp()); d = home / "sessions" / name; d.mkdir(parents=True)
        shutil.copy(pathlib.Path(__file__).parent / (name + ".jsonl"), d / "session.jsonl")
        p = make_provider("openai-chat", base_url="http://127.0.0.1:11434/v1", api_key=None, window=16384)
        s = Session(SessionConfig("qwen3.5:4b", home=home, workspace=home), p, **resume_kwargs(home, name))
        whole = s.messages[:-1]; t = time.time(); steps = 0
        for i, m in enumerate(whole):
            if m.role == "tool" and (i + 1 == len(whole) or whole[i + 1].role != "tool"):
                s.messages[:] = whole[: i + 1]; r = s.requests.build(); r.max_output_tokens = 1; steps += 1
                try: a = await p.complete(r)
                except Exception as e: print("step", repr(e)[:200])
        u = a.usage; print(f"## {name} {way}: {steps} steps read in {time.time()-t:.0f} s, the last {u.input_tokens} (cached {u.cached_tokens})", flush=True)
        t = time.time(); s.context.threshold()
        ok = await s.context.summarize(u.input_tokens, lambda e: print("##", way, str(e)[:330], flush=True))
        print(f"## {name} {way}: checkpoint {time.time()-t:.0f} s, {ok}", flush=True)
        print(s.messages[1].content)
asyncio.run(main(sys.argv[1]))
