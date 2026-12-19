# Pre-registration: ts1 — test scope in the Verify bullet (Haiku, held-out pools; written 2026-12-19 before any run)

**Why.** duel13h (Haiku, pool11+13): KaroX/Claude Code time 1.19; the gap is whole-suite runs of large projects (>180 s test runs: KaroX 16 / 4,907 s plus ~2,780 s of job waits, Claude Code 1 / 416 s); none of KaroX's 6 extra solves had such a run. The base prompt asks for "the broader related tests". History (KaroX PROGRESS.md): speed bundle T (stopped after 2 of 20 tasks, no verdict), dev55 (8 tasks, too noisy), dev47/48 (rule on calls only) — the scope sentence never got a powered A/B; wait30/dev57 were limits, not scope. xdist1/2 (parallel tests) NO-GO.
**Change (KaroX commit 980b8a5, branch testscope, wheel 6.0.0b8.dev7):** "...then run the project's build or type check and the broader related tests." -> "...and the tests of the changed code; run a whole suite only if it is small." Nothing else differs from dev6.
**Arms (same job):** A = karox6 wheel dev6 (shipped defaults); B = karox6b wheel dev7. No flags.
**Tasks (held out: the idea came from pool11+13):** FAIR ids of pool10 (49) and pool12 (36), 85 tasks: 495,496,499,501,504,510,512,514,516,518,521,523,524,529,530,532,533,534,535,539,540,545,546,547,551,552,557,564,565,566,570,571,572,574,575,576,577,579,584,586,587,588,591,592,593,597,598,600,603,704,705,707,716,725,726,730,731,734,737,742,743,745,748,753,755,758,768,771,773,774,775,776,778,782,784,788,792,793,796,797,802,804,805,806,810. Attempts 1, upstream anthropic (Haiku 5.5), chunk 5, parallel 10. ~$2.
**Validity:** as duel13h/fg3h.
**Measures:** agent time geo-mean B/A (bootstrap 10,000, seed 12), test-command seconds per arm, solves B-A, cost; quality: blind review of both-solved pairs by Gemini Neon only (user's choice), mean mergeable B-A.
**Decision:** DEFAULT CANDIDATE if time upper bound < 0.90, solves B-A >= -2, Neon mean >= -0.3 with lower bound >= -0.5. REJECT if solves <= -4, or time lower bound > 0.95, or Neon upper bound < 0. Otherwise INCONCLUSIVE. Default switch only with the user's yes.

## Result (run 50538933444, 85/85 valid, 2026-12-19)

- Solves B 55 vs A 58: -3 [-8, +2].
- Agent time 0.92 [0.79, 1.05]; cost 1.02; calls 1.00; CPU 0.94; peak memory 0.94.
- Test seconds: B 11,686 vs A 11,126; runs over 180 s: B 13 (4,772 s) vs A 11 (3,181 s).
- Verdict: NOT ADOPTED. The time upper bound 1.05 misses the < 0.90 bar, so the arm cannot be a default candidate. The REJECT thresholds are not hit. The nudge did not cut test time (B ran more), so the Neon review was skipped as moot.
