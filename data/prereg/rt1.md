# Pre-registration: rt1 — a regression test per fix (Haiku, pool8+9; written 2026-12-20 before any run)

**Why.** On Haiku, KaroX beats Claude Code on solves (169 tasks: +15 [+6, +24]) and cost, but on tasks both solve, Claude Code's patches win the blind Neon review: pooled -0.56 [-0.97, -0.15] over 100 pairs. The reviewer's first reason is regression tests: Claude Code's patches had a test file 44 of 100 times, KaroX's 32. KaroX's base prompt says "Whether to add tests is the task's and the project's call". That sentence came in with dev39 (2026-11-22, GLM, 12 tasks, solves 4 vs 5, decided on cost) and never had a powered test or a quality review. The finish-after-green notices (fg2, fg3) asked for tests only after green runs, bundled with other demands; fg3h on Haiku lost 4 solves.

**Change (KaroX branch rt1, wheel 6.0.0b8.dev8; dev6 plus one sentence).**
- Before: "Whether to add tests is the task's and the project's call; if you do, give new test functions distinctive names so they cannot collide with other test suites."
- After: "Add a regression test that fails without your change, beside the existing tests of that code, with a distinctive name that cannot collide with other suites."

**Arms (same job).** A = karox6 wheel dev6 (shipped defaults). B = karox6b wheel dev8. No flags.

**Tasks.** The 79 FAIR ids of pool8 (24) and pool9 (55). No Haiku duel or review rule came from them; fag9/fg2 used pool9 on GLM for finish-notice screens. Attempts 1, upstream anthropic, chunk 5, parallel 10. About $2.

**Validity.** As duel13h.

**Measures.**
- Solves B-A.
- Agent time and cost (geo-mean ratios).
- Patches with a test file, per arm.
- Blind Gemini Neon review of both-solved pairs: mean mergeable B-A, bootstrap 10,000, seed 12.

**Decision.**
- **ADOPT CANDIDATE** if all hold: solves B-A >= -3 (A/A noise is about ±4); Neon mean >= +0.3 with lower bound > 0; time upper bound < 1.20.
- **REJECT** if any holds: solves <= -6; Neon upper bound < 0; time lower bound > 1.15.
- Otherwise **INCONCLUSIVE**.
- A default change needs the user's yes.

## Result 2026-12-20 (run 50569679215, 79/79 valid)

- **Solves:** B 54 vs A 54, +0 [-6, +6].
- **Agent time:** 1.03 [0.87, 1.22].
- **Cost:** 1.26 [1.16, 1.37]. Calls 1.22, output tokens 1.22, CPU 1.05, peak memory 1.06.
- **Test file in solved patches:** B 52 of 54, A 14 of 54.
- **Blind Neon review**, 50 both-solved pairs (D:/review-rt1-neon and D:/review-rt1b-neon; `rt1_unblind.py`): B better 41, A better 8, tie 1. Mean B-A **+1.32 [+0.86, +1.76]**.
  - The reviewer's main reason is a regression test where the other patch had none: the tested patch won 17 of 18 such pairs in the second half.
  - It also found root-cause and edge-case differences in both directions.

**Verdict by the letter: INCONCLUSIVE.** Solves and quality meet ADOPT. The time upper bound 1.22 misses < 1.20 by 0.02. No REJECT condition is met.

Caveat: the review prompt names "quality of added tests" as a criterion, so the reviewer rewards tests. That same preference measured the Claude Code gap (duel reviews).

## Addendum (before the replication run): rt1r

The same wheels run on the 85 FAIR tasks of pool10+12: 495,496,499,501,504,510,512,514,516,518,521,523,524,529,530,532,533,534,535,539,540,545,546,547,551,552,557,564,565,566,570,571,572,574,575,576,577,579,584,586,587,588,591,592,593,597,598,600,603,704,705,707,716,725,726,730,731,734,737,742,743,745,748,753,755,758,768,771,773,774,775,776,778,782,784,788,792,793,796,797,802,804,805,806,810. This pool already has three dev6 runs (ts1 A, twh A, duel1012h). Arms, lane and settings are as rt1. A Neon review follows.

Pooled rule (rt1 + rt1r):
- **ADOPT CANDIDATE** if: solves B-A >= -4; time geo-mean upper bound < 1.20; Neon pooled mean >= +0.3 with lower bound > 0.
- **REJECT** if: solves <= -8, or time lower bound > 1.15.
- Otherwise **INCONCLUSIVE**.

## rt1r result 2026-12-20 (run 50577555328, 85/85 valid)

**rt1r alone:**
- Solves B 57 vs A 60, -3 [-8, +2].
- Time 1.25 [1.07, 1.47]. Cost 1.30. Calls 1.25. CPU 1.14. Memory 0.98.
- Neon review, 55 pairs: B better 42, A better 12, tie 1. B-A **+1.15 [+0.58, +1.67]**.
- Solved patches with a test: B 57 of 57, A 20 of 60.

**Pooled rt1 + rt1r** (164 tasks, `rt1_pooled.py`):
- Solves -3 [-11, +5].
- Time **1.14 [1.02, 1.28]**. Cost 1.28 [1.20, 1.36]. Calls 1.24.
- Neon (105 pairs): **+1.23 [+0.87, +1.57]**.

**Verdict: INCONCLUSIVE.** The time upper bound 1.28 misses < 1.20. No REJECT condition holds.

The quality gain replicated and is large: it is twice the -0.56 gap we measured against Claude Code. The price is about 14% more time and about 28% more cost, from about 24% more model calls spent writing tests.

Whether to adopt is the user's trade-off.
