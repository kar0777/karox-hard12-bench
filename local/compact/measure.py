"""measure.py SESSION think|plain: what a checkpoint of a recorded conversation costs on a local model."""
import asyncio, pathlib, shutil, sys, tempfile, time
from karox6.context.compaction import COMPACTION_INSTRUCTION
from karox6.core.config import SessionConfig
from karox6.core.messages import Message
from karox6.core.session import Session
from karox6.core.store import resume_kwargs
from karox6.providers import make_provider
async def main(name, way):
    home = pathlib.Path(tempfile.mkdtemp()); d = home / "sessions" / name; d.mkdir(parents=True)
    shutil.copy(pathlib.Path(__file__).parent / (name + ".jsonl"), d / "session.jsonl")
    p = make_provider("openai-chat", base_url="http://127.0.0.1:11434/v1", api_key=None)
    s = Session(SessionConfig("qwen3.5:4b", home=home, workspace=home), p, **resume_kwargs(home, name))
    s.messages[:] = s.messages[:-1]  # as it is in the middle of the work
    async def ask(what, r):
        t = time.time(); a = await p.complete(r); u = a.usage
        print(f"## {name} {way} {what}: {time.time()-t:.0f} s, read {u.input_tokens} (cached {u.cached_tokens}), wrote {u.output_tokens}, reply {len(a.message.content)} characters, {a.finish_reason}", flush=True); return a
    r = s.requests.build(); r.max_output_tokens = 1
    try: await ask("warm", r)
    except Exception as e: print("warm", e)
    r = s.requests.build(); r.messages = s.requests.wire([*s.messages, Message("user", COMPACTION_INSTRUCTION, meta={"kind": "compaction_request"})])
    if way == "plain": r.reasoning_effort = "none"
    print((await ask("checkpoint", r)).message.content)
asyncio.run(main(*sys.argv[1:]))
