"""chatfuzz.py SEED SECONDS: random chats with the installed karox: questions that change files, /undo, /redo and the
other commands, a server that fails now and then. The files at the end must be those an exact model of undo gives, every
request must be valid, no chat may end with an error."""
import collections, json, os, random, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import robust as R
src = (Path(__file__).parent / "fuzz" / "talk.py").read_text(encoding="utf-8"); ns = {"re": re, "json": json}
exec(src[src.index("NAME="):src.index("def wire")] + src[src.index("def anthropic"):src.index("def responses")], ns)
FILES = ["a.txt", "b.txt", "d/c.txt", "new file.txt", "тест.txt"]
OTHER = ["/status", "/cost", "/diff", "/effort high", "/effort", "/sessions", "/help", "/reasoning show", "/reasoning hide", "/skills", "/mcp", "/nosuch", "/approve", "/export out.md", "", "  "]
WILD = ["/new", "/fork", "/resume", "/resume 1", "/resume 2", "/resume last", "/compact", "/compact the port", "/model mock-2", "/model"]
def files(ws): return {p.relative_to(ws).as_posix(): p.read_bytes() for p in ws.rglob("*") if p.is_file() and ".git" not in p.relative_to(ws).parts and p.name != "out.md"}
def one(seed):
    r = random.Random(seed); e = R.Env(); bad = []; kind = r.choice(["openai", "anthropic"]); name = "mock-1" if kind == "openai" else r.choice(["claude-haiku-5-5", "claude-sonnet-5-6"])
    try:
        for f in FILES[:3]: (e.ws / f).parent.mkdir(exist_ok=True); (e.ws / f).write_text(f"start {f}\n")
        git = r.random() < .6 and R.shutil.which("git")
        if git:
            e.git("init", "-q"); e.git("add", "-A"); e.git("commit", "-qm", "a")
            if r.random() < .5: (e.ws / "b.txt").write_text("my own\n"); (e.ws / "mine.txt").write_text("untracked\n")
        wild = r.random() < .4; plan = {}; lines = []; state = files(e.ws); past = []; future = []
        for i in range(r.randint(2, 9)):
            x = r.random()
            if x < .5:
                ch = {}; calls = []; new = dict(state)
                for _ in range(r.randint(0, 3)):
                    f = r.choice(FILES); t = f"{i} {r.randint(0, 99)}"
                    if f in new and r.random() < .25: calls.append(("bash", {"command": f"rm '{f}'"})); new.pop(f)
                    elif r.random() < .5: calls.append(("bash", {"command": f"mkdir -p d; printf '{t}' > '{f}'"})); new[f] = t.encode()
                    else: calls.append(("bash", {"command": f"cat '{f}'"})) if f in new else None; calls.append(("write", {"file_path": f, "content": t})); new[f] = t.encode()
                plan[f"question {i}."] = calls; lines.append(f"question {i}."); past.append(state); future = []; state = new
            elif x < .68:
                lines.append("/undo")
                if past: future.append(state); state = past.pop()
            elif x < .78:
                lines.append("/redo")
                if future: past.append(state); state = future.pop()
            else: lines.append(r.choice(WILD if wild and r.random() < .7 else OTHER))
        def answer(b, n):
            bad.extend(ns[kind](b)); last = b["messages"][-1]
            if R.asks_checkpoint(b): return {"text": "## Primary Request and Intent\n- go\n## Next Step\n- go on"}
            if wild and r.random() < .06: return (r.choice([400, 500, 429]), "no")
            c = last["content"]; t = c if isinstance(c, str) else " ".join(x.get("text", "") for x in c if x["type"] == "text")
            q = re.findall(r"question \d+\.", t) if last["role"] == "user" else []
            if q and plan.get(q[-1]): return {"calls": plan[q[-1]], "reasoning": "hm", "signature": f"s{n}"}
            return {"text": f"answer {n}", "reasoning": "hm", "signature": f"s{n}"}
        m = e.model(answer, kind); out = R.chat(e, m, [*lines, "/quit"], name=name, timeout=120)
        if out["status"] != "exit 0": bad.append("chat: " + out["status"])
        if "Traceback" in out["out"] + out["err"]: bad.append("traceback " + (out["out"] + out["err"])[-300:])
        left = files(e.ws)
        for k in list(left): left[k] = left[k].replace(b"\r\n", b"\n")
        want = {k: v.replace(b"\r\n", b"\n") for k, v in state.items()}
        if not wild and git and left != want: bad.append("files after /undo and /redo differ")
        if not wild and not git and left != want: bad.append("files differ (no git)")
        return seed, sorted(set(bad)), {"lines": lines, "plan": plan, "git": bool(git), "left": {k: v.decode() for k, v in left.items() if want.get(k) != v}, "want": {k: v.decode() for k, v in want.items() if left.get(k) != v}, "out": out["out"][-1500:]}
    except Exception as x: return seed, ["scenario: " + repr(x)[:200]], {}
    finally: e.close()
if __name__ == "__main__":
    s, end = int(sys.argv[1]), time.time() + int(sys.argv[2]); C = collections.Counter(); ex = {}; n = 0
    with ThreadPoolExecutor(4) as pool:
        while time.time() < end:
            for seed, bad, d in pool.map(one, range(s, s + 24)):
                n += 1
                for b in bad: C[b[:80]] += 1; ex[b[:80]] = min(ex.get(b[:80], (seed, b, d)), (seed, b, d), key=lambda x: len(x[2].get("lines", "x" * 99)))
            s += 24
    print("==", n, "chats")
    for k, c in C.most_common(): print("BAD", c, k, json.dumps(ex[k], ensure_ascii=False)[:2600])
