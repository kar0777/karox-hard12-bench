"""haiku-pages1: time, cost, pages, checks. python -I -X utf8 hp1.py (reads D:/hp1/art/<task>.<arm>-<n>/, checks in D:/hp1/chk/*.json)"""
import json, math, re
from pathlib import Path
A, C = Path("D:/hp1/art"), Path("D:/hp1/chk")
rows = {}
def price(inp, cached, out):  # list price per request; cache writes 1.25x input, over 100K prompt tokens 5x
    k = 5 if inp > 100_000 else 1
    return k * ((inp - cached) * .125 + cached * .01 + out * .5) / 1e6
for d in sorted(A.iterdir()):
    if not (d / "info.json").is_file(): print("no info", d.name); continue
    task, rest = d.name.split(".", 1); arm = rest.rsplit("-", 1)[0]
    i = json.loads((d / "info.json").read_text(encoding="utf-8")); end = i["end"]
    if arm == "claude_code":
        cost = end.get("total_cost_usd"); out = (end.get("usage") or {}).get("output_tokens"); steps = end.get("num_turns")
    else:
        cost = out = steps = 0
        for l in (d / "events.jsonl").read_text(encoding="utf-8").splitlines():
            x = json.loads(l)
            if x.get("type") == "usage":
                u = x["usage"]; cost += price(u["input_tokens"], u["cached_tokens"], u["output_tokens"]); out += u["output_tokens"]; steps += 1
    page = bool(i["page_from"]); f = C / (d.name + ".json"); c = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None
    c = c or dict(passed=0, of=0, failed=[])
    rows.setdefault((task, arm), []).append(dict(n=d.name, sec=i["seconds"] if page else 3000, real=i["seconds"], page=page, cost=cost or 0, out=out, steps=steps, ok=c["passed"], of=c["of"], bad=c["failed"]))
for (t, a), rs in sorted(rows.items()):
    for r in rs: print(f"{r['n']:28} {r['real']:5}s page={r['page']!s:5} ${r['cost']:.3f} out={r['out']} steps={r['steps']} checks {r['ok']}/{r['of']} {r['bad']}")
mean = lambda v: sum(v) / len(v)
ratios = {t: mean([r["sec"] for r in rows[t, "karox"]]) / mean([r["sec"] for r in rows[t, "claude_code"]]) for t, a in rows if a == "karox" and (t, "claude_code") in rows}
print("time ratios", {t: round(v, 2) for t, v in ratios.items()}, "geo mean", round(math.exp(mean([math.log(v) for v in ratios.values()])), 2) if ratios else None)
for a in ("karox", "claude_code", "karoxlong"):
    rs = [r for (t, b), v in rows.items() if b == a for r in v]
    if rs: print(a, "runs", len(rs), "pages", sum(r["page"] for r in rs), "checks", sum(r["ok"] for r in rs), "/", sum(r["of"] for r in rs), "cost $%.2f" % sum(r["cost"] for r in rs))
aq = {a: [r["sec"] for r in rows.get(("aquarium", a), [])] for a in ("karox", "karoxlong", "claude_code")}
print("aquarium seconds", aq, {a: round(mean(v)) for a, v in aq.items() if v})
