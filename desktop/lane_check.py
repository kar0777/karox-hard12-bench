"""Does the lane give KaroX's model its own thinking back? Usage: python desktop/lane_check.py SESSIONS_FOLDER...
For each step with 1,500 tokens of thinking or more: how much longer the next input is than the step's calls and results explain, as a share of the thinking.
About 1.0 is right. Far below: the server drops what it is sent, and the run says nothing about KaroX (mem1.md). Run it on every new lane before any result is believed."""
import json, sys
from pathlib import Path


def seen_share(folder):
    seen = written = 0.0
    steps = 0
    for f in Path(folder).rglob("*.jsonl"):
        usage = prev = None
        for line in f.open(encoding="utf-8", errors="replace"):
            try: e = json.loads(line)
            except ValueError: continue
            if not isinstance(e, dict): continue
            if e.get("kind") == "usage": usage = e.get("usage")
            if e.get("kind") != "message": continue
            m = e.get("message") or {}
            text = len(str(m.get("content") or ""))
            if m.get("role") == "tool" and prev: prev[2] += text / 3.6
            elif m.get("role") == "user": prev = None
            elif m.get("role") == "assistant":
                now = (usage or {}).get("input_tokens") or 0
                if prev and prev[1] >= 1500 and now > prev[0]:
                    steps += 1
                    seen += min(max(now - prev[0] - prev[2], 0), 1.5 * prev[1])
                    written += prev[1]
                think = len(m.get("reasoning") or "")
                rest = text + sum(len(str(c.get("arguments"))) for c in m.get("tool_calls") or [])
                out = (usage or {}).get("output_tokens") or 0
                share = out * think / max(think + rest, 1)
                prev, usage = ([now, share, out - share] if now else None), None
    return steps, round(seen / written, 2) if written else None


if __name__ == "__main__":
    bad = False
    for folder in sys.argv[1:]:
        steps, share = seen_share(folder)
        low = share is not None and share < 0.8
        bad |= low
        print(folder, "steps", steps, "thinking seen", share, "LOST: DO NOT USE THIS RUN" if low else "" if steps else "nothing to measure")
    sys.exit(bad)
