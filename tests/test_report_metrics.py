"""Synthetic unit/CLI tests for run_report.py, time_breakdown.py, arms.py, and ci_run.sh."""
import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"


def _write_trial(
    jobs_dir: Path,
    job_name: str,
    trial_name: str,
    *,
    agent_name: str,
    task_name: str = "demo",
    reward=1.0,
    exception_info=None,
    started_at: str = "2026-12-01T00:00:00Z",
    finished_at: str = "2026-12-01T00:01:40Z",
    karox_tool_ms: list[int] | None = None,
):
    trial_dir = jobs_dir / job_name / trial_name
    trial_dir.mkdir(parents=True, exist_ok=True)
    result = {
        "task_name": task_name,
        "agent_info": {"name": agent_name},
        "agent_execution": {"started_at": started_at, "finished_at": finished_at},
        "verifier_result": {"rewards": {"reward": reward}} if reward is not None else None,
        "exception_info": exception_info,
    }
    (trial_dir / "result.json").write_text(json.dumps(result), encoding="utf-8")
    if karox_tool_ms is not None:
        agent_dir = trial_dir / "agent"
        agent_dir.mkdir(parents=True, exist_ok=True)
        lines = [json.dumps({"type": "tool_finished", "duration_ms": ms}) for ms in karox_tool_ms]
        (agent_dir / "karox6.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_audit(path: Path, records: list[dict]):
    path.write_text("\n".join(json.dumps(r) for r in records) + "\n", encoding="utf-8")


def _run_py(script: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )


def test_shared_arm_map_and_claude_code_alias():
    from scripts import arms, run_report, time_breakdown

    assert run_report.ARM is arms.ARM
    assert time_breakdown.ARM is arms.ARM
    assert arms.ARM["claude-code-hard12"] == "claude_code"
    assert arms.ARM["karo"] == "karox5"
    assert arms.ARM["karo-hard12"] == "karox5"
    assert arms.ARM["karox6-hard12"] == "karox6"
    assert arms.ARM["karox6b-hard12"] == "karox6b"
    assert arms.ARM["opencode-v2-hard12"] == "opencode_v2"
    assert arms.ARM["deepseek-harness-hard12"] == "deepseek_harness"
    assert arms.ARM["codex-hard12"] == "codex"


def test_run_report_no_3x_double_count_two_arms_and_preflight_excluded(tmp_path: Path):
    jobs = tmp_path / "jobs"
    job_name = "hard12-t1-01-demo"
    # 1 job x 3 trials per arm x 2 arms (karox6 and claude_code).
    for i in range(1, 4):
        _write_trial(jobs, job_name, f"demo__k{i}", agent_name="karox6-hard12", reward=1.0 if i == 1 else 0.0)
        _write_trial(jobs, job_name, f"demo__c{i}", agent_name="claude-code-hard12", reward=1.0)

    audit = tmp_path / "audit.jsonl"
    records = [
        # Preflight calls must be excluded from both arms.
        {"run_id": "preflight-karox6", "task_id": "preflight", "harness": "karox6", "status": "success",
         "input_tokens": 999999, "cached_input_tokens": 0, "output_tokens": 999999},
        {"run_id": "preflight-claude_code", "task_id": "preflight", "harness": "claude_code", "status": "failure",
         "error": "RateLimitError: 429"},
        # 3 calls for karox6 (2 ok + 1 429 failure) -> arm total must be 3 calls, NOT 9.
        {"run_id": f"{job_name}-karox6", "task_id": "demo", "harness": "karox6", "status": "success",
         "input_tokens": 1000, "cached_input_tokens": 200, "output_tokens": 100},
        {"run_id": f"{job_name}-karox6", "task_id": "demo", "harness": "karox6", "status": "success",
         "input_tokens": 2000, "cached_input_tokens": 300, "output_tokens": 200},
        {"run_id": f"{job_name}-karox6", "task_id": "demo", "harness": "karox6", "status": "failure",
         "error": "RateLimitError: 429 too many requests"},
        # 3 calls for claude_code (3 ok) -> arm total must be 3 calls, NOT 9.
        {"run_id": f"{job_name}-claude_code", "task_id": "demo", "harness": "claude_code", "status": "success",
         "input_tokens": 500, "cached_input_tokens": 100, "output_tokens": 50},
        {"run_id": f"{job_name}-claude_code", "task_id": "demo", "harness": "claude_code", "status": "success",
         "input_tokens": 500, "cached_input_tokens": 100, "output_tokens": 50},
        {"run_id": f"{job_name}-claude_code", "task_id": "demo", "harness": "claude_code", "status": "success",
         "input_tokens": 500, "cached_input_tokens": 100, "output_tokens": 50},
    ]
    _write_audit(audit, records)

    out_prefix = tmp_path / "RUN_REPORT"
    _run_py("run_report.py", str(jobs), str(audit), str(out_prefix), "anthropic")

    data = json.loads(out_prefix.with_suffix(".json").read_text(encoding="utf-8"))
    arms_by_name = {a["arm"]: a for a in data["arms"]}
    assert set(arms_by_name) == {"karox6", "claude_code"}

    k6 = arms_by_name["karox6"]
    assert k6["trials"] == 3
    assert k6["calls"] == 3
    assert k6["calls_ok"] == 2
    assert k6["calls_failed"] == 1
    assert k6["r429"] == 1
    assert k6["tok_in"] == 3000
    assert k6["tok_cached"] == 500
    assert k6["tok_out"] == 300
    # anthropic price = (1.0, 0.10, 5.0) per 1M -> ((3000-500)*1.0 + 500*0.10 + 300*5.0)/1e6 = 0.00405
    assert abs(k6["cost_usd"] - 0.00405) < 1e-9

    cc = arms_by_name["claude_code"]
    assert cc["trials"] == 3
    assert cc["calls"] == 3
    assert cc["calls_ok"] == 3
    assert cc["calls_failed"] == 0
    assert cc["r429"] == 0
    assert cc["tok_in"] == 1500
    assert cc["tok_cached"] == 300
    assert cc["tok_out"] == 150

    # Per-trial JSON rows must not pretend to have per-trial audit counters.
    for t in data["trials"]:
        assert t["audit_scope"] == "job_arm_shared"
        assert t["job_arm_trials"] == 3
        for forbidden in ("calls", "calls_ok", "r429", "tok_in", "tok_cached", "tok_out", "cost_usd"):
            assert forbidden not in t

    # Markdown arm table must reflect 3 calls (not 9) and have fail/infra/missing columns.
    md = out_prefix.with_suffix(".md").read_text(encoding="utf-8")
    assert "| arm | trials | solved | fail | infra | missing |" in md
    assert "| karox6 | 3 | 1 | 2 | 0 | 0 |" in md
    assert "| claude_code | 3 | 3 | 0 | 0 | 0 |" in md
    assert "| 3 | 1 | 1 |" in md  # karox6: 3 calls, 1 failed, 1 429


def test_run_report_statuses_and_harbor_failures(tmp_path: Path):
    jobs = tmp_path / "jobs"
    job1 = "hard12-t1-01-alpha"
    job2 = "hard12-t1-02-aborted"
    job3 = "hard12-t1-03-totalcrash"

    _write_trial(jobs, job1, "t_pass", agent_name="karox6-hard12", task_name="alpha", reward=1.0)
    _write_trial(jobs, job1, "t_fail", agent_name="karox6-hard12", task_name="alpha", reward=0.0)
    _write_trial(jobs, job1, "t_missing", agent_name="karox6-hard12", task_name="alpha", reward=None, exception_info=None)
    _write_trial(
        jobs, job1, "t_infra_exc", agent_name="karox6-hard12", task_name="alpha",
        reward=None, exception_info={"exception_type": "EnvironmentStartError"},
    )
    # Trial in a harbor-aborted job with no reward and no exception_info -> INFRA.
    _write_trial(jobs, job2, "t_infra_abort", agent_name="karox6-hard12", task_name="aborted", reward=None)

    # harbor_failures.txt placed next to jobs/ (as ci_run.sh writes "$WORK/harbor_failures.txt").
    (tmp_path / "harbor_failures.txt").write_text(f"{job2}\t1\n{job3}\t137\n", encoding="utf-8")

    audit = tmp_path / "audit.jsonl"
    _write_audit(audit, [
        {"run_id": f"{job1}-karox6", "task_id": "alpha", "harness": "karox6", "status": "success",
         "input_tokens": 100, "cached_input_tokens": 0, "output_tokens": 10},
        {"run_id": f"{job2}-karox6", "task_id": "aborted", "harness": "karox6", "status": "success",
         "input_tokens": 100, "cached_input_tokens": 0, "output_tokens": 10},
    ])

    out_prefix = tmp_path / "RUN_REPORT"
    _run_py("run_report.py", str(jobs), str(audit), str(out_prefix))

    data = json.loads(out_prefix.with_suffix(".json").read_text(encoding="utf-8"))
    by_trial = {t["trial"]: t for t in data["trials"]}
    assert by_trial["t_pass"]["status"] == "PASS"
    assert by_trial["t_fail"]["status"] == "FAIL"
    assert by_trial["t_missing"]["status"] == "MISSING"
    assert by_trial["t_infra_exc"]["status"] == "INFRA"
    assert by_trial["t_infra_abort"]["status"] == "INFRA"

    arm = data["arms"][0]
    assert arm["trials"] == 5
    assert arm["solved"] == 1
    assert arm["fail"] == 1
    assert arm["infra"] == 2
    assert arm["missing"] == 1
    assert arm["solved"] + arm["fail"] + arm["infra"] + arm["missing"] == arm["trials"]

    assert data["harbor_failures"] == [{"job": job2, "rc": 1}, {"job": job3, "rc": 137}]

    md = out_prefix.with_suffix(".md").read_text(encoding="utf-8")
    # Per-task cell keeps "?" for MISSING.
    assert "?" in md
    assert f"harbor failed: {job2} (rc=1)" in md
    assert f"harbor failed: {job3} (rc=137)" in md


def test_time_breakdown_shared_job_overlapping_intervals_and_claude_code(tmp_path: Path):
    jobs = tmp_path / "jobs"
    job_name = "hard12-t1-01-demo"
    # 3 trials per arm running concurrently for 100s each (epoch 1764547200..1764547300).
    base_epoch = 1764547200.0  # 2025-12-01T00:00:00Z
    start_iso = "2025-12-01T00:00:00Z"
    end_iso = "2025-12-01T00:01:40Z"

    for i in range(1, 4):
        _write_trial(
            jobs, job_name, f"demo__k{i}", agent_name="karox6-hard12", task_name="demo",
            started_at=start_iso, finished_at=end_iso, karox_tool_ms=[20000],
        )
        _write_trial(
            jobs, job_name, f"demo__c{i}", agent_name="claude-code-hard12", task_name="demo",
            started_at=start_iso, finished_at=end_iso,
        )

    audit = tmp_path / "audit.jsonl"
    # Overlapping 60s calls: [10, 70], [20, 80], [30, 90] -> union is [10, 90] = 80s (NOT 180s).
    records = [
        {"run_id": "preflight-claude_code", "task_id": "preflight", "harness": "claude_code",
         "status": "success", "start_epoch": base_epoch - 500, "latency_s": 50.0},
    ]
    for offset in (10.0, 20.0, 30.0):
        records.append({
            "run_id": f"{job_name}-karox6", "task_id": "demo", "harness": "karox6",
            "status": "success", "start_epoch": base_epoch + offset, "latency_s": 60.0,
            "ttft_s": 1.0, "output_tokens": 100,
        })
        records.append({
            "run_id": f"{job_name}-claude_code", "task_id": "demo", "harness": "claude_code",
            "status": "success", "start_epoch": base_epoch + offset, "latency_s": 60.0,
            "ttft_s": 1.5, "output_tokens": 200,
        })
    _write_audit(audit, records)

    prefix = tmp_path / "TIME_BREAKDOWN"
    _run_py("time_breakdown.py", str(jobs), str(audit), str(prefix))

    with open(prefix.with_suffix(".csv"), encoding="utf-8") as f:
        trial_rows = list(csv.DictReader(f))
    with open(str(prefix) + ".jobs.csv", encoding="utf-8") as f:
        job_rows = list(csv.DictReader(f))

    # claude-code-hard12 must map to claude_code (not "other").
    arms = {r["arm"] for r in trial_rows}
    assert arms == {"karox6", "claude_code"}

    # Shared job+arm trials must not emit per-trial llm_s or any negative residuals.
    for row in trial_rows:
        assert row["llm_scope"] == "job_arm_shared"
        assert row["llm_s"] == ""
        assert row["other_s"] == ""
        if row["arm"] == "claude_code":
            assert row["tool_s"] == ""
        else:
            assert float(row["tool_s"]) == 20.0
        for col in ("llm_s", "tool_s", "other_s"):
            if row[col] != "":
                assert float(row[col]) >= 0

    # Job+arm table merges overlapping intervals to 80.0s (sum of durations is 180.0s) and counts 3 calls.
    by_arm = {j["arm"]: j for j in job_rows}
    assert float(by_arm["karox6"]["llm_wall_s"]) == 80.0
    assert float(by_arm["karox6"]["llm_call_sum_s"]) == 180.0
    assert int(by_arm["karox6"]["calls"]) == 3
    assert float(by_arm["claude_code"]["llm_wall_s"]) == 80.0
    assert float(by_arm["claude_code"]["llm_call_sum_s"]) == 180.0
    assert int(by_arm["claude_code"]["calls"]) == 3


def test_time_breakdown_single_trial_overlapping_and_unknown_intervals(tmp_path: Path):
    jobs = tmp_path / "jobs"
    base_epoch = 1764547200.0
    start_iso = "2025-12-01T00:00:00Z"
    end_iso = "2025-12-01T00:01:40Z"  # agent_s = 100.0

    # Job 1: single trial with overlapping parallel calls [10, 70] and [20, 80] -> merged 70s <= 100s.
    job1 = "hard12-t1-01-overlap"
    _write_trial(jobs, job1, "t1", agent_name="claude-code-hard12", task_name="overlap",
                 started_at=start_iso, finished_at=end_iso)

    # Job 2: single trial whose audit record has latency_s ONLY (no start_epoch, no ts) -> unknown interval.
    job2 = "hard12-t1-02-unknown"
    _write_trial(jobs, job2, "t1", agent_name="karox6-hard12", task_name="unknown",
                 started_at=start_iso, finished_at=end_iso, karox_tool_ms=[10000])
    _write_trial(jobs, job2, "t2", agent_name="claude-code-hard12", task_name="unknown",
                 started_at=start_iso, finished_at=end_iso)

    # Job 3: single trial where karox6 tool_s (80s) + llm_s (40s) > agent_s (100s) -> other_s must not be negative.
    job3 = "hard12-t1-03-toolheavy"
    _write_trial(jobs, job3, "t1", agent_name="karox6-hard12", task_name="toolheavy",
                 started_at=start_iso, finished_at=end_iso, karox_tool_ms=[80000])

    audit = tmp_path / "audit.jsonl"
    _write_audit(audit, [
        {"run_id": f"{job1}-claude_code", "task_id": "overlap", "harness": "claude_code",
         "status": "success", "start_epoch": base_epoch + 10.0, "latency_s": 60.0},
        {"run_id": f"{job1}-claude_code", "task_id": "overlap", "harness": "claude_code",
         "status": "success", "start_epoch": base_epoch + 20.0, "latency_s": 60.0},
        {"run_id": f"{job2}-karox6", "task_id": "unknown", "harness": "karox6",
         "status": "success", "latency_s": 50.0},
        {"run_id": f"{job2}-claude_code", "task_id": "unknown", "harness": "claude_code",
         "status": "success", "latency_s": 50.0},
        {"run_id": f"{job3}-karox6", "task_id": "toolheavy", "harness": "karox6",
         "status": "success", "start_epoch": base_epoch + 10.0, "latency_s": 40.0},
    ])

    prefix = tmp_path / "TIME_BREAKDOWN"
    _run_py("time_breakdown.py", str(jobs), str(audit), str(prefix))

    with open(prefix.with_suffix(".csv"), encoding="utf-8") as f:
        rows = {(r["job"], r["arm"]): r for r in csv.DictReader(f)}

    # Overlapping calls merged to 70.0s, residual tool_s = 30.0s (>= 0).
    r1 = rows[(job1, "claude_code")]
    assert r1["llm_scope"] == "trial"
    assert float(r1["llm_s"]) == 70.0
    assert float(r1["tool_s"]) == 30.0

    # Unknown interval -> no llm_s, no residual emitted for either arm.
    r2_k6 = rows[(job2, "karox6")]
    assert r2_k6["llm_s"] == ""
    assert r2_k6["job_llm_wall_s"] == ""
    assert float(r2_k6["job_llm_sum_s"]) == 50.0
    assert r2_k6["other_s"] == ""

    r2_cc = rows[(job2, "claude_code")]
    assert r2_cc["llm_s"] == ""
    assert r2_cc["tool_s"] == ""
    assert r2_cc["other_s"] == ""

    # Tool-heavy single trial must never emit negative other_s.
    r3 = rows[(job3, "karox6")]
    assert float(r3["llm_s"]) == 40.0
    assert float(r3["tool_s"]) == 80.0
    assert r3["other_s"] == ""

    # Global invariant: zero negative residuals anywhere in the output.
    for row in rows.values():
        for col in ("llm_s", "tool_s", "other_s"):
            if row[col] != "":
                assert float(row[col]) >= 0


def test_ci_run_records_harbor_failures():
    text = (SCRIPTS / "ci_run.sh").read_text(encoding="utf-8")
    assert "harbor_failures.txt" in text
    assert 'harbor run --config "$WORK/job.json" --job-name "$LABEL" -o "$WORK/jobs" -q || HARBOR_RC=$?' in text


def test_trial_status_lane_dead_failure_is_infra():
    sys.path.insert(0, str(SCRIPTS))
    from run_report import LANE_DEAD, trial_status

    exc = {"exception_type": "NonZeroAgentExitCodeError"}
    assert trial_status(0.0, exc, lane_dead=True) == "INFRA"
    assert trial_status(1.0, exc, lane_dead=True) == "PASS"
    assert trial_status(0.0, exc, lane_dead=False) == "FAIL"
    assert trial_status(0.0, None, lane_dead=True) == "FAIL"
    assert LANE_DEAD.search("this API key has 49215 tokens and this request needs at least 63759")
    assert LANE_DEAD.search("available tokens exhausted")
    assert not LANE_DEAD.search("This model is at concurrency capacity")


def test_inband_lane_error_and_all_refused_calls_are_infra(tmp_path: Path):
    jobs = tmp_path / "jobs"
    job1, job2 = "hard12-t2-01-alpha", "hard12-t2-02-beta"
    _write_trial(jobs, job1, "t_inband", agent_name="karox6-hard12", task_name="alpha", reward=0.0)
    (jobs / job1 / "t_inband" / "agent").mkdir(parents=True)
    (jobs / job1 / "t_inband" / "agent" / "karox6.jsonl").write_text(json.dumps(
        {"type": "run_finished", "final_text": "[upstream error: upstream temporarily unavailable, retry]"}) + "\n",
        encoding="utf-8")
    _write_trial(jobs, job1, "t_fail", agent_name="karox6-hard12", task_name="alpha", reward=0.0)
    _write_trial(jobs, job2, "t_refused", agent_name="karox6-hard12", task_name="beta", reward=0.0,
                 exception_info={"exception_type": "NonZeroAgentExitCodeError"})
    audit = tmp_path / "audit.jsonl"
    _write_audit(audit, [
        {"run_id": f"{job1}-karox6", "task_id": "alpha", "harness": "karox6", "status": "success",
         "input_tokens": 100, "cached_input_tokens": 0, "output_tokens": 10},
        {"run_id": f"{job2}-karox6", "task_id": "beta", "harness": "karox6", "status": "failure",
         "error": "BadRequestError: invalid request"},
    ])
    out_prefix = tmp_path / "RUN_REPORT"
    _run_py("run_report.py", str(jobs), str(audit), str(out_prefix))
    by_trial = {t["trial"]: t for t in json.loads(out_prefix.with_suffix(".json").read_text(encoding="utf-8"))["trials"]}
    assert by_trial["t_inband"]["status"] == "INFRA"
    assert by_trial["t_fail"]["status"] == "FAIL"
    assert by_trial["t_refused"]["status"] == "INFRA"
