"""python fold1_eval.py DIR: fold1 by its rule. DIR holds the trial-* artifacts."""
import collections, glob, json, math, random, re, sys
W, O = 1.0, 4.0
def load(f):
    s = dict(req=[], folds=0, again=0, chars=0); gone = 0; spill = re.compile(r"[/\\]spill[/\\]"); ask = False
    for l in open(f, encoding="utf-8", errors="replace"):
        j = json.loads(l)
        if j["kind"] == "fold": s["folds"] += 1; gone += j["chars"] / 3.5; s["chars"] += j["chars"]; new = j["chars"] / 3.5
        elif j["kind"] == "reset": gone = 0
        elif j["kind"] == "usage": u = j["usage"]; s["req"].append([u["input_tokens"], u.get("cached_tokens", 0), u["output_tokens"], gone, False])
        elif j["kind"] == "message" and s["req"]:
            for c in j["message"].get("tool_calls") or []:
                if spill.search(c["arguments"]): s["again"] += 1; s["req"][-1][4] = True
    return s
def price(s, r): return sum((i - c) * W + c * r + o * O for i, c, o, _, _ in s["req"])
def whole(s, r):
    """the same requests with nothing shortened: what was cut is reread from the cache, and no rewrite, no second look"""
    p = 0; before = 0; last = 0
    for i, c, o, g, a in s["req"]:
        miss = max(last - c, 0) if g > before else 0   # text that had to be cached again because of the cut
        p += (i - c - miss) * W + (c + miss + g) * r + o * O
        if a: p -= o * O + (c + g) * r                  # this step only fetched a shortened result
        before, last = g, i
    return p
if __name__ == "__main__":
    T = collections.defaultdict(dict)
    for f in glob.glob(sys.argv[1] + "/trial-*/jobs/*/*/result.json"):
        d = f.replace("\\", "/").rsplit("/", 1)[0]; r = json.load(open(f, encoding="utf-8")); log = glob.glob(d + "/agent/karox6/sessions/*/session.jsonl")
        arm = "fold" if re.search(r"karox6b", json.dumps(r.get("agent_info"))) else "plain"
        if not log: print("no session", d); continue
        s = load(max(log, key=lambda p: len(open(p, "rb").read()))); s["solved"] = ((r.get("verifier_result") or {}).get("rewards") or {}).get("reward"); s["exc"] = str(r.get("exception_info"))[:80]
        T[r["task_name"].split("/")[-1]][arm] = s
    P = [(t, v["plain"], v["fold"]) for t, v in sorted(T.items()) if len(v) == 2 and all(x["req"] and x["solved"] is not None for x in v.values())]
    for t, v in sorted(T.items()): print(t[:40].ljust(41), *(f"{a}: {x['solved']} {len(x['req'])} req folds {x['folds']} again {x['again']} price {price(x, .2)/1e3:.0f}k {'' if x['exc'] == 'None' else x['exc']} |" for a, x in sorted(v.items())))
    F = [v["fold"] for v in T.values() if "fold" in v and v["fold"]["req"]]
    for r in (.1, .2, .287):
        if F: print(f"A at cached {r}: {sum(price(s, r) for s in F)/sum(whole(s, r) for s in F):.3f}")
        if P:
            L = [price(b, r) / price(a, r) for _, a, b in P]; g = lambda x: math.exp(sum(map(math.log, x)) / len(x)); random.seed(12); B = sorted(g(random.choices(L, k=len(L))) for _ in range(5000))
            print(f"B at cached {r}: geometric mean {g(L):.3f} [{B[125]:.2f}, {B[4874]:.2f}], total {sum(price(b, r) for _, _, b in P)/sum(price(a, r) for _, a, _ in P):.3f}")
    if P: print("pairs", len(P), "requests", round(math.exp(sum(math.log(len(b["req"]) / len(a["req"])) for _, a, b in P) / len(P)), 3), "solves plain", sum(a["solved"] > 0 for _, a, _ in P), "fold", sum(b["solved"] > 0 for _, _, b in P))
