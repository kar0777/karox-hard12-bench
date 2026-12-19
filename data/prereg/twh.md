# Pre-registration: twh — `--test-watch` on Haiku, held-out pools (written 2026-12-19 before any run)

**Why.** KaroX's only deficit against Claude Code on Haiku (duel13h) is time, 1.19 [1.01, 1.40], and it sits in long whole-suite runs that are re-run with another filter, re-run after `git stash` to see old failures, or waited on (job_output). Prompt nudges (ts1 today, V1, speed T, dev55) and wait caps (wait30, dev57) failed; xdist and an output cache (cache0, ~3%) are NO-GO. `--test-watch` (in every wheel since b8.dev2, off by default) acts in the harness, not by asking: it names each failing test and its cause even when the output was filtered, keeps the full failure list in a file, and stops a wait early on a hung test. On GLM (tw13, pool13) tool time 0.79 [0.58, 1.03], solves 29 vs 28, review guard failed on astra (-0.70) while Neon -0.52 crossed 0. It was never run on Haiku.
**Arms (same job, wheel 6.0.0b8.dev6 for both):** A = karox6 shipped defaults; B = karox6b + `--test-watch`.
**Tasks:** the 85 FAIR ids of pool10+pool12 (as ts1; never used for test-watch design): 495,496,499,501,504,510,512,514,516,518,521,523,524,529,530,532,533,534,535,539,540,545,546,547,551,552,557,564,565,566,570,571,572,574,575,576,577,579,584,586,587,588,591,592,593,597,598,600,603,704,705,707,716,725,726,730,731,734,737,742,743,745,748,753,755,758,768,771,773,774,775,776,778,782,784,788,792,793,796,797,802,804,805,806,810. Attempts 1, upstream anthropic (Haiku 5.5), chunk 5, parallel 10. ~$4.
**Validity:** as ts1/duel13h.
**Measures:** agent time geo-mean B/A (bootstrap 10,000, seed 12), test and job_output seconds per arm, solves B-A, cost, CPU, peak memory; blind Neon review of both-solved pairs. Side note: arm A repeats ts1's A (same wheel, tasks) = an A/A estimate of solve noise.
**Decision:** DEFAULT CANDIDATE if time upper bound < 0.90, solves B-A >= -2, Neon mean >= -0.3 with lower bound >= -0.5. REJECT if solves <= -4, or time lower bound > 0.95, or Neon upper bound < 0. Otherwise INCONCLUSIVE. Default switch only with the user's yes.

## Result (run 50546488326, 85/85 valid, 2026-12-20)

- Solves B 59 vs A 60: -1 [-7, +5].
- Agent time 0.93 [0.79, 1.10]; summed totals 0.82. Cost 0.96, calls 0.97, CPU 0.91, peak memory 0.93.
- job_output seconds: B 1,143 vs A 3,756. Test seconds: B 10,854 vs A 12,407.
- Against both controls (ts1 A and twh A, geometric mean): 0.94 [0.82, 1.08].
- **Verdict: INCONCLUSIVE.** The time upper bound 1.10 misses < 0.90, and no REJECT condition is hit. The Neon review was skipped: it can only move the verdict to REJECT, and the flag cannot become a candidate on time anyway. `--test-watch` stays off.

**A/A from the same 85 tasks** (ts1 A and twh A are the same wheel and the same defaults, one day apart):
- Solves 58 vs 60, with 10 discordant tasks.
- Time 1.01 [0.87, 1.18].

A single-attempt 85-task A/B therefore cannot resolve time effects under about 15%, or solve differences under about 4.
