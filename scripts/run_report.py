"""Per-run report for any taskset: solves from Harbor's own verifier reward, tokens and
list-price cost from the gateway audit, and a PROBLEMS table that says what went wrong.

    python3 run_report.py <merged jobs dir> <merged audit.jsonl> <out prefix> [upstream]

Writes <out>.json and <out>.md. The solve is the trial's verifier reward (the task's own
tests), so it needs no per-taskset metadata. Gateway calls of the preflight probe
(task_id "preflight") are left out of tokens and cost. Audit counters are keyed by
run_id = "<job>-<arm>" (shared across attempts of a job) and counted once per run_id.
"""
import collections
import datetime as dt
import json
import re
import sys
from pathlib import Path

try:
    from scripts.arms import ARM
except ImportError:
    from arms import ARM

# USD per 1M tokens (input, cached input, output): list prices of the model each lane serves.
GLM = (0.15, 0.03, 0.50)
# Claude Haiku 5.5 list price (Console, 2026-12-19), prompts up to 100K tokens; over 100K it is 5x
# (0.50/0.05/2.50) and cache writes cost 0.125 (0.625): not modelled here, so long prompts are underestimated.
HAIKU = (0.10, 0.01, 0.50)
PRICE = {"freeinference": GLM, "dahl": GLM, "dahl2": GLM, "orglm": GLM,
         "anthropic": HAIKU, "tokenharbor": HAIKU,
         "stealth": (0.0, 0.0, 0.0), "meta": (0.0, 0.0, 0.0),
         "thfree": (0.30, 0.0015, 1.20), "th1214": (0.30, 0.007, 1.20)}
JOB_RE = re.compile(r"^hard12-(?P<tag>[a-z0-9]+)-(?P<n>\d{2,4})b?-(?P<task>.+)$")
STATUS_MARK = {"PASS": "✓", "FAIL": "✗", "INFRA": "!", "MISSING": "?"}


def ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))


def _is_number(val):
    return isinstance(val, (int, float)) and not isinstance(val, bool)


def _cost_usd(counters, price):
    if counters.get("usd"):  # priced per call by the gateway (cache writes, each model)
        return counters["usd"]
    if price is None:
        return None
    return ((counters["in"] - counters["cached"]) * price[0]
            + counters["cached"] * price[1]
            + counters["out"] * price[2]) / 1e6


# Provider errors that no retry fixes: the key or account is out of tokens/credit. An agent
# that crashed while its arm got these lost to the lane, not to the task.
LANE_DEAD = re.compile(r"tokens exhausted|insufficient[_ ](quota|credit|balance)|tokens and this request needs"
                       r"|credit balance|quota exceeded|дневной лимит|daily limit", re.I)


# A lane that answers 200 with its own error as the model's text (ReformBoss 2026-12-10:
# "[upstream error: upstream temporarily unavailable, retry]") ends the agent's run as if
# the model had finished: that trial never had a model to fail with.
INBAND_ERROR = re.compile(r"\[upstream error:", re.I)


def inband_upstream_error(trial_dir: Path) -> bool:
    """True when the agent's log ends on an error text the lane sent as the answer."""
    for f in (trial_dir / "agent").glob("*.jsonl"):
        try:
            with f.open("rb") as fh:
                fh.seek(0, 2)
                fh.seek(max(fh.tell() - 4000, 0))
                tail = fh.read().decode("utf-8", "replace")
        except OSError:
            continue
        if INBAND_ERROR.search(tail):
            return True
    return False


def trial_status(reward, exception_info, job_aborted=False, lane_dead=False):
    """Classify a trial outcome into PASS, FAIL, INFRA, or MISSING."""
    # A verifier reward is the result, whatever else happened (an agent timeout that the
    # verifier still graded is the agent's FAIL); only a trial without one can be INFRA.
    # Exception: an unsolved trial whose agent crashed while the lane refused its calls
    # for lack of tokens/credit (ab3dahlb 2026-12-08: graded FAIL after 6 model calls).
    if _is_number(reward):
        if reward == 1:
            return "PASS"
        return "INFRA" if (exception_info and lane_dead) else "FAIL"
    if exception_info or job_aborted:
        return "INFRA"
    return "MISSING"


def load_harbor_failures(jobs: Path, audit: Path) -> list[dict]:
    """Read harbor_failures.txt placed next to jobs/ (or audit.jsonl)."""
    candidates = [jobs.parent / "harbor_failures.txt",
                  jobs / "harbor_failures.txt",
                  audit.parent / "harbor_failures.txt"]
    seen_files = set()
    seen_entries = set()
    failures = []
    for path in candidates:
        if not path.is_file():
            continue
        resolved = path.resolve()
        if resolved in seen_files:
            continue
        seen_files.add(resolved)
        for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split()
            job = parts[0]
            rc_raw = parts[1] if len(parts) > 1 else "?"
            if rc_raw.startswith("rc="):
                rc_raw = rc_raw[3:]
            try:
                rc = int(rc_raw)
            except ValueError:
                rc = rc_raw
            key = (job, rc)
            if key not in seen_entries:
                seen_entries.add(key)
                failures.append({"job": job, "rc": rc})
    return failures


def load_audit(audit: Path):
    """Aggregate gateway audit counters once per run_id (preflight excluded)."""
    calls = collections.defaultdict(collections.Counter)  # run_id -> counters
    run_id_arm = {}  # run_id -> canonical arm name (when harness is recorded)
    errors = collections.defaultdict(collections.Counter)  # arm -> error kind -> n
    if not audit.is_file():
        return calls, run_id_arm, errors
    for line in audit.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("event"):  # gateway notes (anthropic_tap), no model call
            continue
        rid = r.get("run_id") or "?"
        if r.get("task_id") == "preflight" or str(rid).startswith("preflight-"):
            continue
        raw_harness = r.get("harness")
        harness = ARM.get(raw_harness, raw_harness) if raw_harness else None
        if harness:
            run_id_arm[rid] = harness
        c = calls[rid]
        c["calls"] += 1
        if r.get("status") == "success":
            c["ok"] += 1
            c["usd"] += r.get("cost_usd") or 0
            c["in"] += r.get("input_tokens") or 0
            c["cached"] += r.get("cached_input_tokens") or 0
            c["out"] += r.get("output_tokens") or 0
        else:
            err = r.get("error") or "?"
            c["r429"] += "RateLimit" in err or "429" in err
            c["dead"] += bool(LANE_DEAD.search(err))
            kind = re.sub(r"\d+", "N", err.split(" - ")[-1])[:90]
            errors[harness or "?"][kind] += 1
    return calls, run_id_arm, errors


def build_report(jobs: Path, audit: Path, upstream: str = ""):
    price = PRICE.get(upstream)
    calls, run_id_arm, errors = load_audit(audit)
    harbor_failures = load_harbor_failures(jobs, audit)
    aborted_jobs = {f["job"] for f in harbor_failures}

    trials = []
    for res in sorted(jobs.glob("hard12-*/*/result.json")):
        job_name = res.parent.parent.name
        m = JOB_RE.match(job_name)
        if not m:
            continue
        d = json.loads(res.read_text(encoding="utf-8"))
        raw_arm = (d.get("agent_info") or {}).get("name")
        arm = ARM.get(raw_arm, raw_arm)
        ex = d.get("agent_execution") or {}
        try:
            wall = (ts(ex["finished_at"]) - ts(ex["started_at"])).total_seconds()
        except (KeyError, TypeError, ValueError):
            wall = None
        reward = ((d.get("verifier_result") or {}).get("rewards") or {}).get("reward")
        exc_info = d.get("exception_info")
        if isinstance(exc_info, dict):
            exc = exc_info.get("exception_type") or exc_info.get("exception_message") or (
                "exception" if exc_info else None
            )
        else:
            exc = str(exc_info) if exc_info else None
        run_id = f"{job_name}-{arm}"
        status = trial_status(reward, exc_info, job_aborted=(job_name in aborted_jobs),
                              # or not one call of this job+arm got an answer (all refused)
                              lane_dead=calls[run_id]["dead"] > 0
                              or (calls[run_id]["calls"] > 0 and calls[run_id]["ok"] == 0))
        if status == "FAIL" and inband_upstream_error(res.parent):
            status, exc = "INFRA", exc or "in-band upstream error"
        trials.append({
            "n": int(m["n"]),
            "task": m["task"],
            "job": job_name,
            "tag": m["tag"],
            "arm": arm,
            "run_id": run_id,
            "trial": res.parent.name,
            "reward": reward,
            "solved": status == "PASS",
            "status": status,
            "exception": exc,
            "wall_s": wall,
        })

    run_id_trial_counts = collections.Counter(r["run_id"] for r in trials)
    for r in trials:
        k = run_id_trial_counts[r["run_id"]]
        r["audit_scope"] = "job_arm_shared" if k > 1 else "trial"
        r["job_arm_trials"] = k

    # Job+arm audit summaries (one entry per unique run_id).
    seen_run_meta = {}
    for r in trials:
        seen_run_meta.setdefault(r["run_id"], {
            "job": r["job"], "n": r["n"], "task": r["task"], "arm": r["arm"],
        })
    arms = sorted({r["arm"] for r in trials}, key=lambda a: (not (a or "").startswith("karox"), a or ""))
    arm_set = set(arms)

    job_rows = []
    ordered_run_ids = sorted(
        set(seen_run_meta) | {rid for rid, h in run_id_arm.items() if h in arm_set}
    )
    for rid in ordered_run_ids:
        meta = seen_run_meta.get(rid)
        if meta:
            arm = meta["arm"]
            job_name = meta["job"]
            n_val = meta["n"]
            task_name = meta["task"]
        else:
            arm = run_id_arm[rid]
            suffix = f"-{arm}"
            job_name = rid[:-len(suffix)] if rid.endswith(suffix) else rid
            m = JOB_RE.match(job_name)
            n_val = int(m["n"]) if m else None
            task_name = m["task"] if m else None
        k = run_id_trial_counts[rid]
        c = calls.get(rid, collections.Counter())
        job_rows.append({
            "job": job_name,
            "n": n_val,
            "task": task_name,
            "arm": arm,
            "run_id": rid,
            "trials": k,
            "audit_scope": "job_arm_shared" if k > 1 else "trial",
            "calls": c["calls"],
            "calls_ok": c["ok"],
            "calls_failed": c["calls"] - c["ok"],
            "r429": c["r429"],
            "tok_in": c["in"],
            "tok_cached": c["cached"],
            "tok_out": c["out"],
            "cost_usd": _cost_usd(c, price),
            "usd": c["usd"],
        })

    arm_rows = []
    for a in arms:
        rs = [r for r in trials if r["arm"] == a]
        js = [j for j in job_rows if j["arm"] == a]
        tin = sum(j["tok_in"] for j in js)
        tca = sum(j["tok_cached"] for j in js)
        tout = sum(j["tok_out"] for j in js)
        tcalls = sum(j["calls"] for j in js)
        tok = sum(j["calls_ok"] for j in js)
        tfailed = sum(j["calls_failed"] for j in js)
        tr429 = sum(j["r429"] for j in js)
        cost = _cost_usd({"in": tin, "cached": tca, "out": tout, "usd": sum(j["usd"] for j in js)}, price)
        arm_rows.append({
            "arm": a,
            "trials": len(rs),
            "solved": sum(r["status"] == "PASS" for r in rs),
            "fail": sum(r["status"] == "FAIL" for r in rs),
            "infra": sum(r["status"] == "INFRA" for r in rs),
            "missing": sum(r["status"] == "MISSING" for r in rs),
            "wall_s": sum(r["wall_s"] or 0 for r in rs),
            "calls": tcalls,
            "calls_ok": tok,
            "calls_failed": tfailed,
            "r429": tr429,
            "tok_in": tin,
            "tok_cached": tca,
            "tok_out": tout,
            "cost_usd": cost,
            "cost_per_trial_usd": (cost / len(rs)) if (cost is not None and rs) else None,
        })

    report = {
        "arms": arm_rows,
        "jobs": job_rows,
        "trials": trials,
        "harbor_failures": harbor_failures,
    }

    md = [
        "# Run report",
        "",
        "Solved = Harbor verifier reward 1 (the task's own tests). "
        "Status: ✓ PASS, ✗ FAIL, ! INFRA, ? MISSING. "
        "Audit calls/tokens/cost are summed once per job+arm run_id (preflight excluded). "
        "Cost = list price of the lane's model" + ("" if price is not None else " (unknown for this lane)") + ".",
        "",
        "| arm | trials | solved | fail | infra | missing | wall min | calls | failed calls | 429 | input M | cached % | output k | cost $ | $ / trial |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for ar in arm_rows:
        cost_cols = (f"{ar['cost_usd']:.2f} | {ar['cost_per_trial_usd']:.3f} |"
                     if ar["cost_usd"] is not None and ar["cost_per_trial_usd"] is not None
                     else "n/a | n/a |")
        md.append(
            f"| {ar['arm']} | {ar['trials']} | {ar['solved']} | {ar['fail']} | {ar['infra']} | {ar['missing']} | "
            f"{ar['wall_s'] / 60:.0f} | {ar['calls']} | {ar['calls_failed']} | {ar['r429']} | "
            f"{ar['tok_in'] / 1e6:.1f} | {100 * ar['tok_cached'] / max(ar['tok_in'], 1):.0f} | "
            f"{ar['tok_out'] / 1e3:.0f} | {cost_cols}"
        )

    md += ["", "| # | task | " + " | ".join(arms) + " |", "|---|---|" + "---|" * len(arms)]
    for n, task in sorted({(r["n"], r["task"]) for r in trials}):
        cells = []
        for a in arms:
            rs = [r for r in trials if r["n"] == n and r["arm"] == a]
            cells.append(" ".join(
                STATUS_MARK[r["status"]] + f"{(r['wall_s'] or 0) / 60:.0f}m" for r in rs
            ) or "—")
        md.append(f"| {n} | {task} | " + " | ".join(cells) + " |")

    problems = []
    for hf in harbor_failures:
        problems.append(f"harbor failed: {hf['job']} (rc={hf['rc']})")
    for r in trials:
        where = f"{r['n']} {r['task']} {r['arm']}"
        if r["status"] == "MISSING":
            problems.append(f"no verifier reward (MISSING): {where}")
        elif r["status"] == "INFRA":
            why = r["exception"] or "job aborted"
            problems.append(f"infra failure ({why}): {where}")
        elif r["exception"]:
            problems.append(f"trial exception {r['exception']}: {where}")
    for j in job_rows:
        where = f"{j['n']} {j['task']} {j['arm']}" if j["n"] is not None else j["run_id"]
        if j["calls_ok"] == 0:
            problems.append(f"no successful model call: {where}")
        elif j["calls"] and j["calls_failed"] / j["calls"] > 0.25:
            problems.append(f"{j['calls_failed']}/{j['calls']} model calls failed: {where}")
    for a, kinds in errors.items():
        for kind, k in kinds.most_common(3):
            problems.append(f"gateway error x{k} ({a}): {kind}")
    md += ["", "## Problems", ""] + ([f"- {p}" for p in problems] or ["- none"])
    return report, "\n".join(md) + "\n"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    jobs, audit, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    upstream = sys.argv[4] if len(sys.argv) > 4 else ""
    report, md_text = build_report(jobs, audit, upstream)
    out.with_suffix(".json").write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    out.with_suffix(".md").write_text(md_text, encoding="utf-8")
    print(md_text, end="")


if __name__ == "__main__":
    main()
