"""Fourth probe: a mark that says what it does instead of [[file:PATH]], used where the file was asked for and only there? Usage: python desktop/lineprobe/probe4.py OUT (key in LANE_KEY)"""
import asyncio, json, os, re, sys, tempfile, time
from pathlib import Path

from karox6.core.fileline import hint
from karox6.core.messages import Message
from karox6.core.session import Session, SessionConfig
from karox6.providers import make_provider

here = Path(__file__).parent; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
MARKS = dict(A="[[full text of PATH]]", B="[[paste the text of PATH here]]")
RULE = ("When the answer is to be the full text of a file you wrote, put {} in it on a line of its own (inside the code block, if one is asked for): KaroX puts the text of the file there. Do not write the file out a second time.")
TRIES = dict(sheet=10, invoice=12, gantt=4, glm=14)
OLD = re.compile(r"\[\[file:([^\[\]\n]+)\]\]")
plan = [(c, v) for n in range(14) for c in TRIES if n < TRIES[c] for v in MARKS]


async def one(conv, rule):
    ms = [Message.from_dict(m) for m in json.loads((here / "convs" / f"{conv}.json").read_text(encoding="utf-8"))]
    if conv == "glm":  # recorded before the hint stood in the result of `write`
        writes = {c.id for m in ms for c in m.tool_calls if c.name == "write"}
        for m in ms:
            if m.role == "tool" and m.tool_call_id in writes and "aquarium-test.html" in m.content: m.content = m.content.replace(hint("aquarium-test.html"), "") + hint("aquarium-test.html")
    for m in ms:
        if m.role == "tool": m.content = OLD.sub(lambda x: MARKS[rule].replace("PATH", x[1]), m.content)
    root = Path(tempfile.mkdtemp())
    provider = make_provider("openai-chat", base_url="https://freeinference.org/v1", api_key=os.environ["LANE_KEY"])
    session = Session(SessionConfig(model="glm-5.3-flash", workspace=root, home=root / "home", context_window=1000000, reasoning_effort="high"), provider, messages=ms, file_lines=False)
    session.system_prompt += "\n\n" + RULE.format(MARKS[rule])
    text, think, wrote = [], [], asyncio.Event()

    def on_delta(d):
        (text if d.kind == "text" else think).append(d.text)
        if len("".join(text).lower().partition("<!doctype")[2]) > 300: wrote.set()

    t = time.time(); note = ""
    work = asyncio.ensure_future(provider.complete(session._request(allow_tools=False), on_delta)); stop = asyncio.ensure_future(wrote.wait())
    await asyncio.wait({work, stop}, return_when=asyncio.FIRST_COMPLETED, timeout=300)
    if work.done():
        try: r = work.result(); note = f"calls {[c.name for c in r.message.tool_calls]} {r.finish_reason}"
        except Exception as e: note = f"error {e!r}"[:200]
    for x in (work, stop): x.cancel()
    await asyncio.gather(work, stop, return_exceptions=True)
    said = "".join(text)
    mark = r"\[\[(?:file:|full text of |paste the text of )[^\]\n]+\]\]"
    alone = bool(re.search(rf"^[ \t]*{mark}[ \t]*$", said, re.M))
    what = "own line" if alone else "in a sentence" if re.search(mark, said) else "wrote it out" if "<!doctype" in said.lower() else "no mark" if len(said) > 200 else "short"
    return dict(conv=conv, rule=rule, what=what, seconds=round(time.time() - t), thinking=len("".join(think)), said=said[:1500], note=note)


async def main():
    rows = []; start = time.time()
    for conv, rule in plan:
        if time.time() - start > 2500: print("time is up"); break
        for _ in range(3):
            row = await one(conv, rule)
            if not row["note"].startswith("error"): break
        rows.append(row)
        print(json.dumps({k: row[k] for k in ("conv", "rule", "what", "seconds", "thinking", "note")}), repr(row["said"][:130]), flush=True)
        (out / "rows.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")

asyncio.run(main())
