"""python evo/plan.py <arm>=<wheel>[,config json] ... [--tasks sub,sub]  -> evo/plan.json; one job at a time (the free lane takes one request)."""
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
        jobs.append({"task": t, "arm": arm, "wheel": wheel, "config": json.loads(conf or "{}"), "secret": "FREEINFERENCE_API_KEY",
                     "url": "https://freeinference.org/v1", "model": "glm-5.3-flash"})
(here / "plan.json").write_text(json.dumps({"jobs": jobs}, indent=1)); print(len(jobs), "jobs")
