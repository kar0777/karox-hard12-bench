"""KaroX up to its first change, with and without its head start (data/prereg/start1.md). python run.py <plan.json> <out>
Env: K (key). One model request at a time: the arms run one after the other; only images are built ahead."""
import concurrent.futures as cf, json, os, subprocess, sys, time
from pathlib import Path
plan, out = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2]); out.mkdir(exist_ok=True); began = time.time()
def sh(*a, **k): return subprocess.run(a, text=True, capture_output=True, encoding="utf-8", errors="replace", **k)
def build(t): return sh("docker", "build", "-q", "-t", t, f"hard12_tasks/{t}/environment")
drive = Path(__file__).with_name("drive.py").read_text()
with cf.ThreadPoolExecutor(2) as ex, open(out / "result.jsonl", "a", encoding="utf-8") as res:
    images = [ex.submit(build, t) for t in plan["tasks"]]
    for i, (t, image) in enumerate(zip(plan["tasks"], images)):
        if time.time() - began > plan["last_s"]: print("out of time before", t); [x.cancel() for x in images]; break
        if image.result().returncode: print(t, "BUILD FAILED", image.result().stderr[-300:]); continue
        for arm in sorted(plan["arms"], reverse=i % 2 == 1):
            say = {"url": plan["url"], "model": plan["model"], "key": os.environ["K"], "config": plan["arms"][arm], "prompt": Path(f"hard12_tasks/{t}/instruction.md").read_text(encoding="utf-8")}
            try: p = sh("docker", "run", "-i", "--rm", "--entrypoint", "/opt/kx/venv/bin/python", "-v", "/opt/kx:/opt/kx:ro", "-w", "/testbed", t, "-X", "utf8", "-c", drive, input=json.dumps(say) + "\n", timeout=1200)
            except subprocess.TimeoutExpired: print(t, arm, "TIMEOUT"); continue
            try: rec = json.loads(p.stdout.splitlines()[-1])
            except (IndexError, ValueError): print(t, arm, "FAILED", p.stderr[-600:]); continue
            res.write(json.dumps({"task": t, "arm": arm, **rec}) + "\n"); res.flush()
            print(t, arm, rec["status"], rec["steps"], "steps", rec["s"], "s", rec["changed"][:3], "note", len(rec["note"]), flush=True)
        sh("docker", "rmi", "-f", t)
