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

## Result 2026-12-16 (runs 49553271695 + void re-run 49696302304)

Void in fag9r: arm A of pyjanitor-1661 and kubeflow-13780 (ApiRateLimitError, agent waited out the hour). Re-run once: pyjanitor valid (A 0, B 0), kubeflow void again (A ApiRateLimitError) and excluded. **35 valid tasks.**

- Output-token ratio B/A **0.681 [0.584, 0.792]**.
- Solves **A 27, B 26, B - A = -1 [-4, +2]**; B lost vera-1431 and haystack-12478, gained faststream-2951.
- **Verdict: PASS** (ratio <= 0.85, upper bound < 1, B - A >= -1), on the boundary of the solve rule.
- reasoning_check: mismatch 0, missing 0, collisions 0 in both arms. Notice fired in 0/35 (A) and 35/35 (B). Agent time 564 vs 318 min (both inflated by 429 waits on the shared 1-concurrent key).
- prefix_grade (snapverify 49696357475, `data/fg9r_prefix.py`): 35/36 faithful per arm. A left a passing state behind once (faststream-2951, B's gain) and edited source after first green in 22 tasks; B in 11, never lost a passing state, and stopped on a failing state in 9 tasks, of which A solved 2 (B's two losses).
- Pooled fag9 + fag9r (descriptive): solves B - A = -3 and -1, i.e. -4 over 71 pairs, tokens about x0.69 both times.

Per the rule above, karox6b (flag on) enters kxc13 as its own arm; the default does not change before kxc13 confirms it on pool13.

**Blind diff review (secondary, 2026-12-16).** 25 tasks solved by both arms, patches labelled X/Y at random (key `data/fag9r_blind_key.json`, script `data/blind_unblind.py`), two independent reviewers. Codex gpt-6.3-astra: A better 16, B 9; mergeable A 8.36, B 7.72, B-A -0.64 [-1.28, 0.00]. Gemini 4 Neon: A 16, B 9; A 8.44, B 7.80, B-A -0.64 [-1.32, +0.08]. They agree on 17 of 25 tasks, 12 for A and 5 for B. Reasons given: A's patches more often add tests for the consequences of the failure and cover more cases. Reading: the flag saves tokens but the patches are slightly worse; it must not become a default on the token result alone.
