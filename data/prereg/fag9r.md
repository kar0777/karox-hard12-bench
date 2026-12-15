# Pre-registration: fag9r - second screen of --finish-after-green, fixed and fairly ordered ($0)

Written 2026-12-15 before the run, after fag9 (run 49355237385: rejected, solves 29 -> 26, output tokens x0.69) and an independent audit of it (Codex gpt-6.3-astra, `D:/audit-fag9/AUDIT.md`). fag9's verdict stands; this is a new experiment, not a re-scoring of fag9.

**What changed since fag9.**
- Flag bug fixed (audit #7): the notice fired when one test run of a step passed while another in the same step failed (conan-20217). Wheel 6.0.0b8.dev2: every test run of the step must be green. Nothing else in KaroX changed (b7 + this flag, off by default).
- Order confound removed (audit #4): in fag9 all A jobs ran 18:00-03:00 UTC and all B jobs 03:00-07:00. Now both arms run side by side in ONE job (`karox6+karox6b`), same runner and hours, requests interleaved on the 1-concurrent key.
- Gateway (audit #1/#2): reasoning store scoped per arm and trial; every request records `reasoning_check` (match / mismatch / missing / none / unseen, collisions) for every arm. Report it; a mismatch or collision > 0 voids the affected arm until explained.

**Tasks.** The same 36 pool9 FAIR tasks as fag9 (`data/fag9_tasks.txt`), new attempt. pool13 stays blind.

**Lane.** FreeInference GLM-5.3-Flash, attempts 1, chunk 9, parallel 1. Validity as codex12.md; a void task is re-run once.

**Primary (same rule as fag9, on this run alone).** Output-token ratio B/A (geo mean, bootstrap over tasks 10,000, seed 12) and paired solve difference B - A.
- Pass: ratio <= 0.85 with upper 95% bound < 1.0, and B - A >= -1.
- Reject: B - A <= -3.
- Otherwise: inconclusive, no default change.
The only primary result is the Harbor verifier reward (trio_report / fag9_eval.py), not HARD12_RESULTS.md.

**Secondary.** fag9 + fag9r pooled (72 pairs; descriptive only, the mechanism differs slightly), calls, agent time, firings, prefix_grade of BOTH arms (does A ever leave a passing state behind; does B stop on a failing one).

**If pass:** the flag enters the final KaroX-vs-Codex run (kxc13) as its own arm next to the default, which is also its pool13 confirmation. If not: kxc13 runs KaroX defaults only.
