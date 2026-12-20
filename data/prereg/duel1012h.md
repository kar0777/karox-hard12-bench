# Pre-registration: duel1012h — KaroX vs Claude Code on Haiku, second pool (written 2026-12-20 before any run)

**Why.** duel13h (pool11+13, 84 tasks) gave KaroX +4 solves [-1, +10], cost 0.63, time 1.19 [1.01, 1.40]. Since then the A/A from ts1/twh (same 85 tasks, same wheel) showed single-run noise of about ±4 solves and ±15% time. A second independent pool decides whether the solve lead and the time gap are real (pooled n = 169).
**Arms (same job):** karox6 wheel 6.0.0b8.dev6 shipped defaults; claude_code (as duel13h). Upstream anthropic (Haiku 5.5).
**Tasks:** the 85 FAIR ids of pool10+pool12: 495,496,499,501,504,510,512,514,516,518,521,523,524,529,530,532,533,534,535,539,540,545,546,547,551,552,557,564,565,566,570,571,572,574,575,576,577,579,584,586,587,588,591,592,593,597,598,600,603,704,705,707,716,725,726,730,731,734,737,742,743,745,748,753,755,758,768,771,773,774,775,776,778,782,784,788,792,793,796,797,802,804,805,806,810. Attempts 1, chunk 5, parallel 10. ~$4.
**Validity:** as duel13h (time limit valid; a task counts only if both arms are valid; grep for 429 first).
**Measures:** solves KaroX-CC (bootstrap 10,000, seed 12), time/cost/calls geo-mean ratios, CPU and peak memory; then the same pooled with duel13h (169 tasks). Descriptive; no default changes.
**Reading:** a lead or deficit counts if the pooled 95% CI excludes 0 (solves) or 1 (time, cost).

## Result 2026-12-20 (run 50555650529, 85/85 valid, no provider errors)

- Solves: KaroX 61, Claude Code 50, **+11 [+4, +18]**.
  - Only KaroX: 13 tasks.
  - Only Claude Code: kubeflow-pipelines-13398, nicegui-6104.
  - Claude Code's short failures, such as moto-10068 (18 s) and fabric-cicd-844 (23 s), are real end_turn finishes with a wrong fix, not crashes.
- Agent time 1.08 [0.91, 1.27]. Cost 0.67 [0.61, 0.74]. Calls 0.90. CPU 0.91. Peak memory **0.32**.

**Pooled with duel13h** (169 tasks, `duel_pooled.py`):
- Solves KaroX 119 vs Claude Code 104, **+15 [+6, +24]**.
- Time 1.13 [1.00, 1.28].
- Cost **0.65 [0.61, 0.70]**.
- Calls 0.88 [0.83, 0.93].

**Reading:** on Claude Haiku 5.5, KaroX 6 (dev6 defaults) solves significantly more tasks than Claude Code. It costs about a third less and uses about a third of the memory. It is not significantly slower: the time CI touches 1.

## Blind review 2026-12-20 (Gemini Neon only)

48 both-solved pairs, in D:/review-d1012-neon (T01-T24) and D:/review-d1012b-neon (T25-T48). Key `duel1012h_blind_key.json`; script `duel1012h_unblind.py`.

- Claude Code better 28, KaroX better 13, tie 7.
- Mean mergeable KaroX-CC **-0.79 [-1.40, -0.17]**.
- Patches with a test file: KaroX 16 of 48, Claude Code 24 of 48.

**Pooled with duel13h** (`duel_review_pooled.py`, 100 pairs): **-0.56 [-0.97, -0.15]**. Claude Code better 53, KaroX better 28, equal 19.

**Reading:** KaroX solves more and costs less. On tasks both solve, Claude Code's patches are significantly better. The reviewer names two reasons: regression tests (CC 44 of 100 vs KaroX 32 of 100), and covering other paths and edge cases of the root cause.

This is the gap left for "unconditionally better".
