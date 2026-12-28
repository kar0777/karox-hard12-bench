"""python evo/plan.py <arm>=<wheel>[,config json] ... [--tasks sub,sub]  -> evo/plan.json; every job has its own key."""
import json, sys
from pathlib import Path
here = Path(__file__).parent; TASKS = (here / "tasks.txt").read_text().split()
args = sys.argv[1:]; only = None
if "--tasks" in args: i = args.index("--tasks"); only = args[i + 1].split(","); del args[i:i + 2]
jobs = []
for t in TASKS:
    if only and not any(o in t for o in only): continue
    for a in args:
        arm, rest = a.split("=", 1); wheel, _, conf = rest.partition(",")
        i = len(jobs) % 32 + 1
        jobs.append({"task": t, "arm": arm, "wheel": wheel, "config": json.loads(conf or "{}"), "secret": "DAHL_API_KEY" + (f"_{i}" if i > 1 else ""),
                     "url": "https://inference.dahl.global/v1", "model": "deepseek-ai/DeepSeek-V4-Flash-0731"})
(here / "plan.json").write_text(json.dumps({"jobs": jobs}, indent=1)); print(len(jobs), "jobs")
