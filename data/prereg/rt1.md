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
