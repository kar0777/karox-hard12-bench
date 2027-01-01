"""eval3.py DIR: KaroX before and after, from the artifacts of local3 (data/prereg/local3.md)."""
import json, math, pathlib, random, statistics as st, sys
by = {}
for f in pathlib.Path(sys.argv[1]).rglob("rows.jsonl"):
    for l in open(f, encoding="utf8"): r = json.loads(l); by.setdefault(r["cli"], {})[r["task"]] = r
tasks = sorted(set.intersection(*(set(v) for v in by.values()))); print(len(tasks), "tasks")
for cli, got in by.items():
    g = [got[t] for t in tasks]; s = [1800 if r["late"] else r["seconds"] for r in g]
    print(f"{cli:11} solved {sum(r['solved'] for r in g)}  over the limit {sum(r['late'] for r in g)}  mean {st.mean(s):.0f} s  median {st.median(s):.0f} s  windows {sorted(r['window'] or 0 for r in g)}")
def ratio(a, b):
    x = [math.log(by[a][t]["seconds"] / by[b][t]["seconds"]) for t in tasks if all(by[c][t]["solved"] and not by[c][t]["late"] for c in (a, b))]
    rnd = random.Random(1); m = sorted(st.mean(rnd.choices(x, k=len(x))) for _ in range(20000))
    print(f"{a} / {b}: {math.exp(st.mean(x)):.2f} [{math.exp(m[500]):.2f}, {math.exp(m[19500]):.2f}] on {len(x)} tasks")
ratio("karox", "karox_dev1"); ratio("karox", "pi")
for t in tasks: print(f"{t:26}", "  ".join(f"{c} {by[c][t]['seconds']:.0f}{'' if by[c][t]['solved'] else '-'}" for c in ("karox_dev1", "karox", "pi")))
