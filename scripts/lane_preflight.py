"""Does a provider pass on everything a coding agent sends? Run before any result of a new lane is believed (KaroX DECISIONS D-029, data/prereg/mem1.md).
Usage: LANE_KEY=... python scripts/lane_preflight.py SITE/v1 MODEL [EFFORT] [--long]   Exit 1 when the thinking or a tool result does not reach the model."""
import base64, json, os, struct, sys, time, urllib.error, urllib.request, zlib
from concurrent.futures import ThreadPoolExecutor

BASE, MODEL = sys.argv[1].rstrip("/"), sys.argv[2]
KEY = os.environ["LANE_KEY"]
EFFORT = next((a for a in sys.argv[3:] if not a.startswith("-")), "")  # the effort the runs use: some models think only when asked to
BASH = [{"type": "function", "function": {"name": "bash", "description": "Run a command", "parameters": {
    "type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]}}}]


def ask(messages, tools=None, tokens=3000, **extra):
    """One streamed request: text, thinking, the names the thinking came under, usage, seconds to the first piece and in all."""
    body = {"model": MODEL, "messages": messages, "stream": True, "stream_options": {"include_usage": True}, "max_tokens": tokens, **({"reasoning_effort": EFFORT} if EFFORT else {}), **extra}
    if tools: body["tools"] = tools
    r = urllib.request.Request(BASE + "/chat/completions", json.dumps(body).encode(), {"content-type": "application/json", "authorization": "Bearer " + KEY, "user-agent": "lane-check/1"})
    out = {"text": "", "think": "", "names": set(), "usage": {}, "calls": 0, "finish": None, "first": None, "error": ""}
    t = time.time()
    try:
        with urllib.request.urlopen(r, timeout=240) as s:
            for raw in s:
                line = raw.decode("utf-8", "replace").strip()
                if not line.startswith("data:") or line == "data: [DONE]": continue
                e = json.loads(line[5:])
                out["usage"] = e.get("usage") or out["usage"]
                for c in e.get("choices") or []:
                    d = c.get("delta") or {}
                    out["first"] = out["first"] or time.time() - t
                    out["text"] += d.get("content") or ""
                    out["calls"] += bool(d.get("tool_calls"))
                    out["finish"] = c.get("finish_reason") or out["finish"]
                    for n in ("reasoning_content", "reasoning", "reasoning_text"):
                        if d.get(n): out["names"].add(n)
                    out["think"] += d.get("reasoning_content") or d.get("reasoning") or d.get("reasoning_text") or ""
    except urllib.error.HTTPError as e: out["error"] = f"HTTP {e.code} " + e.read().decode("utf-8", "replace")[:250]
    except Exception as e: out["error"] = repr(e)[:250]
    out["error"] = out["error"].replace(KEY, "***")
    out["s"] = round(time.time() - t, 1)
    return out


def red_square():
    row = b"\0" + b"\xe0\x10\x10" * 64
    chunk = lambda k, d: struct.pack(">I", len(d)) + k + d + struct.pack(">I", zlib.crc32(k + d))
    return base64.b64encode(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 64, 64, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(row * 64)) + chunk(b"IEND", b"")).decode()


bad = []
say = lambda *a: print(*a, flush=True)
into = lambda a: a["usage"].get("prompt_tokens")
plan = "I plan the page. The code word I chose for the plan is MARZIPAN-47. " + "The header is blue, the grid has seven columns and the footer stays small. " * 40


def history(names, result="(empty folder)"):
    turn = {"role": "assistant", "content": "", "tool_calls": [{"id": "c1", "type": "function", "function": {"name": "bash", "arguments": '{"command":"ls"}'}}], **{n: plan for n in names}}
    return [{"role": "user", "content": "Pick a code word in your thinking, run ls, then tell me the code word you picked and what ls printed."}, turn, {"role": "tool", "tool_call_id": "c1", "content": result}]


def tries(messages, word, times=3):
    """The same question a few times: a router may send each to another server."""
    with ThreadPoolExecutor(1 if "--one" in sys.argv else 2) as e: l = list(e.map(lambda _: ask(messages, BASH, 6000), range(times)))
    hits = sum(word in a["text"] for a in l)
    return hits, [into(a) or 0 for a in l], f"told {hits} of {times} | input {[into(a) for a in l]} | " + " / ".join(a["error"] or repr(a["text"][:70]) + (" +call" if a["calls"] else "") for a in l)


say("== the model's own thinking of the step before (KaroX sends both names)")
_, empty, line = tries(history(()), "MARZIPAN-47"); say("  not sent:", line)
for names in (("reasoning",), ("reasoning_content",), ("reasoning_content", "reasoning")):
    _, size, line = tries(history(names), "MARZIPAN-47")
    # by the input, not by the answer: a small model sees the word and still names another
    arrived = sum(n - max(empty) > len(plan) / 8 for n in size)
    say("  sent as", "+".join(names), f": arrived {arrived} of 3 |", line)
if arrived < 3: bad.append("thinking lost")
a = ask([{"role": "user", "content": "What is 17 * 23? Think first."}])
say("== the thinking comes as", sorted(a["names"]) or "nothing", len(a["think"]), "characters", a["error"])
hits, _, line = tries(history((), "secret-file-8841.txt"), "8841")
say("== a tool result arrives:", line); hits >= 2 or bad.append("tool result lost")
a = ask([{"role": "user", "content": [{"type": "text", "text": "Which colour fills this picture? One word."}, {"type": "image_url", "image_url": {"url": "data:image/png;base64," + red_square()}}]}])
say("== a picture arrives:", "red" in a["text"].lower(), repr(a["text"][:80]), a["error"])
riddle = [{"role": "user", "content": "How many integers from 1 to 1000 are divisible by 3 or 5 but not by 7? Only the number."}]
for level in ("low", "high", "max"):
    a = ask(riddle, tokens=12000, reasoning_effort=level); say(f"== effort {level}: thinking", len(a["think"]), "characters, output", a["usage"].get("completion_tokens"), a["finish"], a["text"][:20], a["error"])
story = [{"role": "user", "content": "Write the numbers from 1 to 250 in words, one per line. No thinking."}]
one = ask(story); t = time.time()
with ThreadPoolExecutor(2) as e: two = list(e.map(lambda _: ask(story), range(2)))
wall = time.time() - t
say("== one request", one["s"], "s; two at once", round(wall, 1), "s, first piece after", [x["first"] and round(x["first"], 1) for x in two], [x["error"] for x in two], "->", "side by side" if wall < 1.6 * one["s"] and not any(x["error"] for x in two) else "ONE AFTER ANOTHER OR REFUSED")
if "--long" in sys.argv:
    a = ask([{"role": "user", "content": "Write the numbers from 1 to 3000 in words, one per line, all of them, nothing else."}], tokens=32000)
    say("== long reply: output", a["usage"].get("completion_tokens"), a["finish"], a["s"], "s", a["error"])
say("RESULT:", "; ".join(bad) or "everything the agent needs reaches the model")
sys.exit(bool(bad))
