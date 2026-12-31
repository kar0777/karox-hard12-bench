"""python clean1_eval.py DIR: clean1 by its rule. DIR holds the trial-* artifacts."""
import collections, glob, json, math, random, re, sys
FAULT = re.compile(r"internal error|Traceback \(most recent call last\)[\s\S]{0,4000}karox6|^Error: \w+ failed: \w*(?:Error|Exception)\b", re.I)
def load(f):
    s = dict(req=0, price=0.0, out=0, faults=[], err=collections.Counter(), end=None)
    for l in open(f, encoding="utf-8", errors="replace"):
        j = json.loads(l)
        if j["kind"] == "usage":
            u = j["usage"]; c = u.get("cached_tokens", 0); s["req"] += 1; s["out"] += u["output_tokens"]; s["price"] += u["input_tokens"] - c + .2 * c + 4 * u["output_tokens"]
        elif j["kind"] == "message" and j["message"].get("role") == "tool":
            t = str(j["message"].get("content"))
            if t.startswith("Error"): s["err"][t[:40]] += 1
            if FAULT.search(t[:6000]): s["faults"].append(t[:200])
        s["end"] = j["kind"]
    return s
T = collections.defaultdict(dict)
for f in glob.glob(sys.argv[1] + "/trial-*/jobs/*/*/result.json"):
    d = f.replace("\\", "/").rsplit("/", 1)[0]; r = json.load(open(f, encoding="utf-8")); log = glob.glob(d + "/agent/karox6/sessions/*/session.jsonl")
    arm = "new" if "karox6b" in json.dumps(r.get("agent_info")) else "old"
    if not log: print("NO SESSION", arm, d); continue
    s = load(max(log, key=lambda p: len(open(p, "rb").read()))); s["solved"] = ((r.get("verifier_result") or {}).get("rewards") or {}).get("reward"); s["exc"] = str(r.get("exception_info"))[:80]
    T[r["task_name"].split("/")[-1]][arm] = s
for t, v in sorted(T.items()): print(t[:40].ljust(41), *(f"{a}: {x['solved']} {x['req']} req {x['price']/1e3:.0f}k end {x['end']} {'' if x['exc'] == 'None' else x['exc']} |" for a, x in sorted(v.items())))
for a in ("old", "new"):
    V = [v[a] for v in T.values() if a in v]; E = sum((x["err"] for x in V), collections.Counter())
    print(a, "trials", len(V), "tool errors", sum(E.values()), E.most_common(8)); [print("  FAULT?", f) for x in V for f in x["faults"]]
P = [(v["old"], v["new"]) for v in T.values() if len(v) == 2 and all(x["req"] and x["solved"] is not None for x in v.values())]
for k in ("req", "price", "out"):
    if P: L = [math.log(b[k] / a[k]) for a, b in P]; random.seed(12); B = sorted(sum(random.choices(L, k=len(L))) / len(L) for _ in range(5000)); print(k, f"new/old {math.exp(sum(L)/len(L)):.3f} [{math.exp(B[125]):.2f}, {math.exp(B[4874]):.2f}]")
if P: print("pairs", len(P), "solved old", sum(a["solved"] > 0 for a, _ in P), "new", sum(b["solved"] > 0 for _, b in P))
