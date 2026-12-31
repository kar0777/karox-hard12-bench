"""eval.py DIR: the tables of local1 from the downloaded artifacts (data/prereg/local1.md)."""
import json, pathlib, statistics as st, sys
from math import comb
LIMIT = 1800
rows = [json.loads(l) for f in pathlib.Path(sys.argv[1]).rglob("rows.jsonl") for l in open(f, encoding="utf8")]
by = {}
for r in rows: by.setdefault(r["cli"], {})[r["task"]] = r
tasks = sorted(set.intersection(*(set(v) for v in by.values())))
print(f"{len(rows)} trials, {len(tasks)} tasks that every agent finished"); base = by["karox"]
sec = lambda r: LIMIT if r["late"] else r["seconds"]
print("| agent | solved | over the limit | mean s | median s | peak MB (median) | only KaroX / only it | p |\n|---|---:|---:|---:|---:|---:|---:|---:|")
for cli, got in sorted(by.items(), key=lambda kv: (-sum(kv[1][t]["solved"] for t in tasks), st.mean(sec(kv[1][t]) for t in tasks))):
    g = [got[t] for t in tasks]; a = sum(base[t]["solved"] > got[t]["solved"] for t in tasks); b = sum(base[t]["solved"] < got[t]["solved"] for t in tasks); n = a + b
    p = min(1, 2 * sum(comb(n, k) for k in range(min(a, b) + 1)) / 2 ** n) if n else 1
    print(f"| {cli} | {sum(r['solved'] for r in g)}/{len(g)} | {sum(r['late'] for r in g)} | {st.mean(map(sec, g)):.0f} | {st.median(map(sec, g)):.0f} | {st.median(r['peak_mb'] for r in g):.0f} | {a} / {b} | {p:.3f} |")
print("\nsolved by task:"); names = sorted(by)
for t in tasks: print(f"{t:28}", " ".join(f"{c}{'+' if by[c][t]['solved'] else 'L' if by[c][t]['late'] else '-' if by[c][t]['changed'] else '0'}" for c in names))
