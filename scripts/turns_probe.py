"""A chat of three turns with real KaroX code on a real server, with the thinking of earlier turns taken out (KaroX up to b10) and kept.
Printed per request: tokens in, from the cache, out. At the end the model is asked for something it only thought of."""
import asyncio, os, sys, tempfile
from pathlib import Path
from karox6.core.session import Session, SessionConfig
from karox6.providers.openai_chat import OpenAIChatProvider
url, model, key = sys.argv[1], sys.argv[2], os.environ[sys.argv[3]]
TURNS = ["Look at data.txt with your tools and tell me only how many lines it has. While you think, also work out in your head the sum of the numbers in it, but do not mention the sum in the answer.",
         "Now write the number of lines to count.txt.",
         "Without any tool call: which sum did you work out in your head at the very beginning? If you can no longer see it, say NOT VISIBLE."]
async def one(mode, n):
    ws = Path(tempfile.mkdtemp()); nums = [17 * i % 97 + n for i in range(1, 13)]
    (ws / "data.txt").write_text("\n".join(map(str, nums)) + "\n")
    p = OpenAIChatProvider(url, key)
    s = Session(SessionConfig(model=model, workspace=ws, home=ws / ".home", chat=True, replay_reasoning=mode, reasoning_effort="high"), p)
    for i, t in enumerate(TURNS, 1):
        async for e in s.run(t):
            if e.type == "usage":
                u = e.usage
                print(f"{model[-14:]} {mode:5} turn {i} in {u['input_tokens']:6} not cached {u['input_tokens'] - u['cached_tokens']:6} out {u['output_tokens']:5} thinking {u['reasoning_tokens']}", flush=True)
            if e.type == "run_finished":
                print(f"{model[-14:]} {mode:5} turn {i} {e.status} {e.reason[:300]} | {e.final_text[:160]!r}", flush=True)
    print("   right sum", sum(nums), flush=True)
    await p.aclose()
for n in range(int(sys.argv[4])):
    for mode in ("turn", "all"): asyncio.run(one(mode, n))
