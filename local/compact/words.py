"""words.py SESSION: does the model write the checkpoint when it is asked for inside the last
result (cached), and with which words? Every way several times on the same conversation."""
import asyncio, pathlib, shutil, sys, tempfile, time
from karox6.context.compaction import COMPACTION_INSTRUCTION, split_for_summary
from karox6.core.config import SessionConfig
from karox6.core.messages import Message
from karox6.core.session import Session
from karox6.core.store import resume_kwargs
from karox6.providers import make_provider
CUT = "[The result ends here. What follows is a message from the user, who stops the work for a moment.]\n\n"
END = "\n\nThe work stops here for now: call no tool, answer with the checkpoint and nothing else. Begin with \"## Primary Request and Intent\"."
WAYS = {"bare": ("", "", None), "apart": (CUT, END, None), "apart, no thinking": (CUT, END, "none"), "end": ("", END, None)}
async def main(name):
    home = pathlib.Path(tempfile.mkdtemp()); d = home / "sessions" / name; d.mkdir(parents=True)
    shutil.copy(pathlib.Path(__file__).parent / (name + ".jsonl"), d / "session.jsonl")
    p = make_provider("openai-chat", base_url="http://127.0.0.1:11434/v1", api_key=None, window=16384)
    s = Session(SessionConfig("qwen3.5:4b", home=home, workspace=home), p, **resume_kwargs(home, name))
    whole = s.messages[:-1]
    for i, m in enumerate(whole):
        if m.role == "tool" and (i + 1 == len(whole) or whole[i + 1].role != "tool"):
            s.messages[:] = whole[: i + 1]; r = s.requests.build(); r.max_output_tokens = 1
            try: await p.complete(r)
            except Exception as e: print("step", repr(e)[:200])
    head, _ = split_for_summary(whole, 2048)
    for n in range(3):
        for way, (before, after, effort) in WAYS.items():
            ask = Message("user", before + COMPACTION_INSTRUCTION + after, meta={"kind": "compaction_request"})
            r = s.requests.build(); r.messages = s.requests.wire([*head, ask]); r.reasoning_effort = effort; r.max_output_tokens = 2500
            t = time.time()
            try: a = await p.complete(r)
            except Exception as e: print("##", way, repr(e)[:200], flush=True); continue
            text = a.message.content; u = a.usage
            print(f"## {name} | {way} | {time.time()-t:.0f} s | read {u.input_tokens - u.cached_tokens} of {u.input_tokens} | wrote {u.output_tokens} | calls {len(a.message.tool_calls)} | sections {text.count(chr(10)+'## ') + text.startswith('## ')} | {a.finish_reason}", flush=True)
            if n == 0: print(text)
asyncio.run(main(sys.argv[1]))
