"""Matrix for the hard12 workflow: one job per (task, arm)."""
import json
import os
import re
import sys

SET = os.environ.get("TASKSET", "").strip()
if SET:  # data/sets/<SET>.txt: one task directory per line
    lines = [(None, line.strip()) for line in open(f"data/sets/{SET}.txt", encoding="utf-8") if line.strip()]
else:
    lines = [line.split() for line in open("data/night_tasks.txt", encoding="utf-8") if line.strip()]
want = [int(x) for x in os.environ.get("TASKS", "").split(",") if x.strip()]
arms = [a.strip() for a in os.environ.get("ARMS", "").split(",") if a.strip()]
# An arm may be a group run side by side in ONE job ("karox6+karox6b"; "trio" =
# karox6+opencode_v2+deepseek_harness): identical conditions, one runner IP.
# CHUNK > 1: one job runs that many tasks one after another (the runner, and so its IP,
# stays the same for hours: providers that limit IPs per key refuse fresh runners).
KNOWN = {"karox5", "karox6", "karox6b", "opencode_v2", "deepseek_harness", "codex", "claude_code", "muse_code", "oracle"}
GROUPS = {"trio": "karox6+opencode_v2+deepseek_harness", "trioc": "karox6+opencode_v2+claude_code"}
arms = [GROUPS.get(a, a) for a in arms]
bad = {p for a in arms for p in a.split("+")} - KNOWN
if bad or not arms:
    sys.exit(f"bad arms: {sorted(bad) or 'none'}")
# Static lane check (no model call): the upstream is allowed, and every arm's alias is in
# both the lane's gateway config and its frozen profile. A missing alias used to surface
# only after hours of trials that all failed with 400/500 from the gateway.
UP = os.environ.get("UPSTREAM", "").strip()
if UP in ("", "wandb"):
    sys.exit("upstream wandb is forbidden (the user's own credit): pass upstream explicitly")
if UP in ("sonnet", "sonnetfake"):  # anthropic_tap.py: no aliases; native Messages clients only
    if {p for a in arms for p in a.split("+")} - {"karox6", "karox6b", "claude_code"}:
        sys.exit("the sonnet lane serves karox6, karox6b and claude_code only")
LANES = {"dahl2": ("dahlx", "dahl2"), "tokenharbor": ("tokenharbor", "anthropic")}
cfg_name, prof_name = LANES.get(UP, (UP, UP))
if UP in ("sonnet", "sonnetfake"):
    cfg_name, prof_name = "dahlx", "dahl2"  # nothing to look up: skips the alias check
cfg_path = f"gateway/litellm.hard12.{cfg_name}.yaml"
if cfg_name == "dahlx":  # generated per job from the dahl2 template
    cfg_path, prof_name = "gateway/litellm.hard12.dahl2.yaml", "dahl2"
try:
    cfg = open(cfg_path, encoding="utf-8").read()
    prof = json.load(open(f"config/inference_profile_hard12_{prof_name}.json", encoding="utf-8"))
except OSError as e:
    sys.exit(f"unknown upstream {UP!r}: {e}")
need = {p: ("claude-haiku-5-5" if p == "claude_code" else f"hard12-{p}")
        for a in arms for p in a.split("+")}
missing = [f"{p} ({al})" for p, al in need.items()
           if not re.search(rf"model_name:\s*{re.escape(al)}\s*$", cfg, re.M) or prof["aliases"].get(al) != p]
if missing and cfg_name != "dahlx":
    sys.exit(f"lane {UP} lacks the gateway alias for: {', '.join(missing)} ({cfg_path} + profile)")
chunk = max(int(os.environ.get("CHUNK", "1") or 1), 1)
# Dahl: keys are shared by every job, 3 parallel requests each. Pack the tasks into at
# most PARALLEL jobs per arm group, so all jobs run at once and job k can own key
# subset k (scripts/dahl_gateway.py): no two jobs ever send on the same key.
if os.environ.get("UPSTREAM") == "dahl2":
    lanes = max(int(os.environ.get("PARALLEL", "1") or 1), 1)
    n_tasks = len([1 for n, _ in enumerate(lines, 1) if not want or n in want])
    per_group = max(lanes // max(len(arms), 1), 1)
    chunk = max(chunk, -(-n_tasks // per_group))
picked = [(n, slug if SET else "hard12_tasks/h12-" + slug[:40])
          for n, (_key, slug) in enumerate(lines, 1) if not want or n in want]
include = []
# Chunk-major, arm order alternating (AB, BA, ...): with parallel 1 the jobs run in this
# order, so no arm gets all the early or all the late hours of a shared provider (fag9 ran
# every A job before every B job; audit 2026-12-15).
for i in range(0, len(picked), chunk):
    for arm in (arms if (i // chunk) % 2 == 0 else arms[::-1]):
        part = picked[i:i + chunk]
        include.append({
            "n": part[0][0] if chunk == 1 else f"c{i // chunk + 1:02d}",
            "nums": " ".join(str(n) for n, _ in part),
            "task": " ".join(t for _, t in part),
            "arm": arm,
            "armname": arm.replace("+", "-"),
            "slot": len(include),
        })
for job in include:
    job["slots"] = len(include)
# ReformBoss bans a key used from 6 IPs within 10 minutes, and every job is a fresh runner
# IP: many short jobs got the key blocked mid-run (2026-12-04). Few long jobs only.
if UP == "reformboss" and len(include) > 3 and (int(os.environ.get("PARALLEL") or 99) > 3 or chunk < 3):
    sys.exit(f"reformboss: {len(include)} jobs on one key (ban at 6 IPs per 10 min): group the arms (a+b),"
             " and use parallel <= 3 with chunk >= 3 (few, long jobs) or at most 3 jobs")
print("matrix=" + json.dumps({"include": include}))
