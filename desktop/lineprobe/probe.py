"""Does the model put [[file:PATH]] in its answer instead of writing the page a second time? The last step of a recorded aquarium session is asked again, with the hint in different places.
Each reply is stopped as soon as it is clear. Usage: python desktop/lineprobe/probe.py OUT (key in LANE_KEY)"""
import asyncio, json, os, sys, tempfile, time
from pathlib import Path

from karox6.core.fileline import hint
from karox6.core.messages import Message
from karox6.core.session import Session, SessionConfig
from karox6.providers import make_provider

here = Path(__file__).parent; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
PAGE = "aquarium-test.html"; HINT = hint(PAGE)
SYS = ("\n\nWhen the answer is to be the full text of a file you wrote, put [[file:PATH]] in it on a line of its own (inside the code block, if one is asked for): "
       "KaroX puts the text of the file there. Do not write the file out a second time.")
V4 = ("write", "write+system", "write+edit", "write+system+edit")
plan = []  # conversation, places of the hint, whether tools are offered (without them the model has to answer now)
for r in range(8):
    plan += [("glm", v, False) for v in (*V4, "write+read", "write+read+readhint")]
    plan += [(c, v, False) for c in ("haiku1", "haiku3") for v in V4[:2]]
    plan += [("glm", v, True) for v in V4]


async def one(conv, variant, tools):
    ms = [Message.from_dict(m) for m in json.loads((here / "convs" / f"{conv}.json").read_text(encoding="utf-8"))]
    names = {c.id: c.name for m in ms for c in m.tool_calls}
    results = [m for m in ms if m.role == "tool"]
    for m in results: m.content = m.content.replace(HINT, "")
    for m in results:
        if names.get(m.tool_call_id) == "write" and PAGE in m.content: m.content += HINT
    edits = [m for m in results if names.get(m.tool_call_id) == "edit"]
    if "edit" in variant and edits: edits[-1].content += HINT
    if "+read" in variant:  # it reads the finished page to copy it (seen in the first probe)
        lines = (here / "convs" / f"{conv}.html").read_text(encoding="utf-8").splitlines()
        ms.append(Message.from_dict(dict(role="assistant", content="", tool_calls=[dict(id="r1", name="read", arguments=json.dumps({"file_path": PAGE}))])))
        ms.append(Message.from_dict(dict(role="tool", tool_call_id="r1", content="\n".join(f"{n}\t{l}" for n, l in enumerate(lines, 1)) + HINT * ("readhint" in variant))))
    root = Path(tempfile.mkdtemp())
    provider = make_provider("openai-chat", base_url="https://freeinference.org/v1", api_key=os.environ["LANE_KEY"])
    session = Session(SessionConfig(model="glm-5.3-flash", workspace=root, home=root / "home", context_window=1000000, reasoning_effort="high"), provider, messages=ms)
    if "system" in variant: session.system_prompt += SYS
    text, think, seen = [], [], asyncio.Event()

    def on_delta(d):
        (text if d.kind == "text" else think).append(d.text)
        said = "".join(text)
        if "]]" in said.split("[[file:")[-1] and "[[file:" in said or len(said.lower().partition("<!doctype")[2]) > 300: seen.set()

    t = time.time()
    work = asyncio.ensure_future(provider.complete(session._request(allow_tools=tools), on_delta)); stop = asyncio.ensure_future(seen.wait())
    await asyncio.wait({work, stop}, return_when=asyncio.FIRST_COMPLETED, timeout=400)
    said, note = "".join(text), ""
    if work.done():
        try: r = work.result(); note = f"calls {[c.name for c in r.message.tool_calls]} {r.finish_reason}"
        except Exception as e:
            if os.environ.get("TB"): import traceback; traceback.print_exception(e)
            note = f"error {e!r}"[:200]
    for x in (work, stop): x.cancel()
    await asyncio.gather(work, stop, return_exceptions=True)
    what = "line" if "[[file:" in said else "wrote it out" if "<!doctype" in said.lower() else "other"
    return dict(conv=conv, variant=variant, tools=tools, what=what, seconds=round(time.time() - t), thinking=len("".join(think)), said=said[-300:] if what == "line" else said[:300], thought="".join(think)[-400:], note=note)


async def main():
    rows = []
    start = time.time()
    for conv, variant, tools in plan:
        if time.time() - start > 2400: print("time is up"); break
        row = await one(conv, variant, tools); rows.append(row)
        print(json.dumps({k: row[k] for k in ("conv", "variant", "tools", "what", "seconds", "thinking", "note")}), repr(row["said"][:160]), flush=True)
        (out / "rows.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")

asyncio.run(main())
