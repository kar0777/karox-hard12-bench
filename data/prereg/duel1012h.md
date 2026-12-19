# Pre-registration: duel1012h — KaroX vs Claude Code on Haiku, second pool (written 2026-12-20 before any run)

**Why.** duel13h (pool11+13, 84 tasks) gave KaroX +4 solves [-1, +10], cost 0.63, time 1.19 [1.01, 1.40]. Since then the A/A from ts1/twh (same 85 tasks, same wheel) showed single-run noise of about ±4 solves and ±15% time. A second independent pool decides whether the solve lead and the time gap are real (pooled n = 169).
**Arms (same job):** karox6 wheel 6.0.0b8.dev6 shipped defaults; claude_code (as duel13h). Upstream anthropic (Haiku 5.5).
**Tasks:** the 85 FAIR ids of pool10+pool12: 495,496,499,501,504,510,512,514,516,518,521,523,524,529,530,532,533,534,535,539,540,545,546,547,551,552,557,564,565,566,570,571,572,574,575,576,577,579,584,586,587,588,591,592,593,597,598,600,603,704,705,707,716,725,726,730,731,734,737,742,743,745,748,753,755,758,768,771,773,774,775,776,778,782,784,788,792,793,796,797,802,804,805,806,810. Attempts 1, chunk 5, parallel 10. ~$4.
**Validity:** as duel13h (time limit valid; a task counts only if both arms are valid; grep for 429 first).
**Measures:** solves KaroX-CC (bootstrap 10,000, seed 12), time/cost/calls geo-mean ratios, CPU and peak memory; then the same pooled with duel13h (169 tasks). Descriptive; no default changes.
**Reading:** a lead or deficit counts if the pooled 95% CI excludes 0 (solves) or 1 (time, cost).
