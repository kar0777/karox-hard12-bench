"""fint3: R and B by task number. python score_fint3.py DIR (with t1..t15, the artifacts of the run)"""
import glob, json, pathlib, sys
B0 = pathlib.Path(__file__).parents[1]
key = json.load(open(B0 / "data/fint3_key.json", encoding="utf-8"))
ids = [l.strip().split("/")[-1] for l in open(B0 / "data/sets/fint3.txt") if l.strip()]
R = B = n = 0
for i, k in enumerate(ids, 1):
    rs = glob.glob(f"{sys.argv[1]}/t{i}/jobs/*/*__*/result.json")
    if not rs: print("no result", i, k, "before", key[k]["solved_before"]); continue
    d = pathlib.Path(rs[0]).parent; assert k in open(rs[0], encoding="utf-8").read(), (i, k, d.name)
    rw = float((d / "verifier/reward.txt").read_text()); b = key[k]["solved_before"]; n += 1
    R += not b and rw == 1; B += b and rw != 1
    print(i, k, "solved before" if b else "failed before", "->", rw, "p", key[k]["p_correct"], "faults", len(key[k]["faults"]))
print(n, "of", len(ids), "R", R, "of 12, B", B, "of 18, G", round(.3 * R / 12 - .7 * B / 18, 3))
