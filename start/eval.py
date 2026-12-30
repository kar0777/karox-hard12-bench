"""start1: python eval.py <result.jsonl>. Prices per 1M: Haiku 5.5 list 0.10/0.01/0.50 (writes 0.125), GLM-5.3-Flash as FreeInference counts it."""
import collections, json, math, re, statistics as st, sys
from pathlib import Path
R = collections.defaultdict(dict)
for l in open(sys.argv[1], encoding="utf-8"):
    o = json.loads(l); R[o["task"]][o["arm"]] = o
def gold(t): return set(re.findall(r"^diff --git a/(\S+)", Path(f"hard12_tasks/{t}/tests/test_patch.diff").read_text(encoding="utf-8", errors="replace"), re.M))
try: G = json.load(open("start/gold.json", encoding="utf-8"))
except OSError: G = {}
def usd(o):
    s = 0
    for u in o["usage"]: s += (u["input_tokens"] - u["cached_tokens"]) * .125 + u["cached_tokens"] * .01 + u["output_tokens"] * .5
    return s / 1e6
P = [(t, a["a_plain"], a["b_start"]) for t, a in R.items() if len(a) == 2]
print(len(P), "pairs of", len(R)); f = lambda k: (sum(k(a) for _, a, _ in P), sum(k(b) for _, _, b in P))
for n, k in (("price $", usd), ("steps", lambda o: o["steps"]), ("seconds", lambda o: o["s"]), ("output", lambda o: sum(u["output_tokens"] for u in o["usage"])), ("new input", lambda o: sum(u["input_tokens"] - u["cached_tokens"] for u in o["usage"])), ("cached", lambda o: sum(u["cached_tokens"] for u in o["usage"]))):
    a, b = f(k); r = [math.log(max(k(y), 1e-9) / max(k(x), 1e-9)) for _, x, y in P]; se = st.stdev(r) / len(r) ** .5
    print(f"{n:10} {a:.4g} -> {b:.4g} ratio {b/a:.3f}; lower in {sum(k(y) < k(x) for _, x, y in P)}/{len(P)}; geometric mean {math.exp(st.mean(r)):.2f} [{math.exp(st.mean(r)-1.96*se):.2f}, {math.exp(st.mean(r)+1.96*se):.2f}]")
for i, n in ((1, "plain"), (2, "start")):
    src = sum(bool(set(p[i]["changed"]) & (set(G.get(p[0], [])) | gold(p[0]))) for p in P)
    print(n, "first change in a file of the real solution or its tests:", src, "status", dict(collections.Counter(p[i]["status"] for p in P)))
for t, a, b in P: print(f"{t[4:40]:36} {a['steps']:3} {b['steps']:3} ${usd(a)*100:.2f}c ${usd(b)*100:.2f}c {a['changed'][:2]} | {b['changed'][:2]}")
