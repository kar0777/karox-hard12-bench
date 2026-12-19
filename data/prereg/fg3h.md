# Pre-registration: fg3h — --finish-after-green v3 on Haiku, held-out pools (written 2026-12-19 before any run)

**Why.** fg2 (pool12, GLM) cut agent time to 0.69 with no solve loss, but astra's review lower bound (-0.57) missed -0.5. In the fg2 reviews the flag arm lost where it fixed one site and missed other sites of the same cause or left scripts/docs on the old behaviour (fabric-cicd-844, markdown-1587, fromager-875, psyclone-3319, pybamm-5245); the v2 notice only asked to check paths "already seen". v3 (KaroX commit 98f893f, wheel 6.0.0b8.dev6, branch fg3, local) changes one bullet: search the repository once (one grep for the changed names/pattern) for same-cause sites and for scripts, docs or config that state the old behaviour. The wording is general and came from pool12 reviews; pool11 and pool13 were never used for fg design.

**Arms (same job, wheel 6.0.0b8.dev6):** A = karox6 defaults; B = karox6b + `--finish-after-green`.
**Tasks:** the 84 FAIR ids of pool11 (39) and pool13 (45), as bs11h. Attempts 1. Upstream anthropic (Claude Haiku 5.5), chunk 5, parallel 10. Cost ~ $2.
**Validity:** as bs11h/fg2 (time limit valid; void on no model contact, cancel, no verifier, provider error without solve; also 429 usage/concurrency).
**Measures and rule:** as fg2 — DEFAULT CANDIDATE if time upper < 0.85, solves B-A >= -2, and for both reviewers (Codex gpt-6.3-astra, agy Gemini Neon; blind, both-solved pairs, folders D:/review-fg3h-*) mean B-A >= -0.3 with lower bound >= -0.5. REJECT if time lower > 0.85, solves <= -4, or either reviewer's upper bound < 0. Otherwise INCONCLUSIVE. A default switch needs the user's yes.

## Result 2026-12-19 (run 50503332829), `fg3h_eval.py fg3h_run`
Valid 84/84, no problems. Solves B 52 vs A 56, **-4 [-8, -1]** (only A: a2a-python-1540, pipecat-4301, pyqasm-306, psyclone-3191; only B: none). Agent time **1.02 [0.88, 1.20]**; calls 1.09 [1.01, 1.17]; cost 1.11 [1.01, 1.23]. The finish notice fired in 44 of 84 B trials.
**Decision: REJECT** (solves <= -4 and time lower bound 0.88 > 0.85). No review. On Haiku the flag adds work (repo grep, regression test) instead of cutting a post-green tail; its saving on GLM (fg2 0.69) is model-specific. fg stays off; branch fg3 stays local.
