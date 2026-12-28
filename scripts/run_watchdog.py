"""Stop a hard12 job early when its model lane is broken, instead of running for hours.

    python3 run_watchdog.py <audit.jsonl> <abort file>   (background, started by ci_run.sh)

Every 20 s it reads the new gateway audit lines. It aborts the job when
  * a fatal provider error (quota/credit exhausted, unknown model, refused key, alias not
    served) appears 3 times, or
  * 40 calls in a row fail with no success in between (429 retries that later succeed
    reset the streak, so a busy lane is not aborted).
Abort = write the reason to the abort file and stop every `harbor run` on this runner (the
runner is this job's own VM). ci_run.sh then fails the job with that reason.
"""
import json
import os
import re
import signal
import subprocess
import sys
import time

FATAL = re.compile(r"tokens exhausted|дневной лимит|daily limit|insufficient[_ ](credit|quota|balance)|credit balance|quota exceeded"
                   r"|Invalid model name|serves only the race aliases|AuthenticationError|PermissionDenied"
                   r"|\b40[12]\b.*(key|auth|payment)", re.I)
FATAL_HITS, FAIL_STREAK = 3, 40


def main() -> None:
    audit, abort = sys.argv[1], sys.argv[2]
    pos, hits, streak = 0, {}, 0
    while True:
        time.sleep(20)
        if not os.path.exists(audit):
            continue
        with open(audit, encoding="utf-8", errors="replace") as f:
            f.seek(pos)
            chunk = f.read()
            pos = f.tell()
        reason = None
        for line in chunk.splitlines():
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if r.get("event"):
                continue
            if r.get("status") == "success":
                streak = 0
                continue
            err = r.get("error") or ""
            # A concurrency 429 is the lane being busy, not broken: litellm retries it, and on
            # a 2-concurrent lane 40 of them in a row happen in a healthy run (aborted 2026-12-04).
            if not re.search(r"concurrent requests|concurrency", err, re.I):
                streak += 1
            m = FATAL.search(err)
            if m:
                hits[m.group(0)] = hits.get(m.group(0), 0) + 1
                if hits[m.group(0)] >= FATAL_HITS:
                    reason = f"fatal provider error x{FATAL_HITS} ({r.get('harness')}): {err[:200]}"
            if streak >= FAIL_STREAK:
                reason = reason or f"{FAIL_STREAK} gateway calls failed in a row; last: {err[:200]}"
        if reason:
            with open(abort, "w", encoding="utf-8") as f:
                f.write(reason + "\n")
            print(f"WATCHDOG ABORT: {reason}", flush=True)
            out = subprocess.run(["pgrep", "-f", "harbor run"], capture_output=True, text=True).stdout
            for pid in out.split():
                try:
                    os.kill(int(pid), signal.SIGINT)
                except (OSError, ValueError):
                    pass
            return


if __name__ == "__main__":
    main()
