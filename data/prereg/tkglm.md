# Pre-registration: tkglm — test kit (--test-watch + --baseline-check) on top of dev8, GLM on HeroGPU (written 2026-12-21 before the run)

**Why.** The last axis where KaroX dev8 loses to Claude Code on Haiku is wall time (duel89h 1.44 [1.22, 1.71]; dev6 pooled 1.13). On Haiku about 85% of agent time is tool time and most of it is test runs: dev8 spent 3.4 h in test commands vs Claude Code ~2.0 h on the same 79 tasks, with 24 long (>120 s) failing runs vs 4. Haiku and GLM both re-run suites on stashed code (0.6-1.2 stash commands per trial); DeepSeek on HeroGPU never does (0.01), so time levers for tests cannot be screened on DeepSeek. GLM-5.3-Flash is the proxy.
Both flags were measured alone, underpowered: twh (Haiku, 85 tasks) time 0.93 [0.79, 1.10], solves 59 vs 60; bc71 stash-baseline time 0.13x, bc72g (GLM, 21 tasks) test time 0.61x, geo wall 0.73; bc73h (Haiku, 27 tasks) wall 1.24, driven by 2 hanging suites. Never tested together and never at this n. This is the powered test, not a new idea.

**Arms (same job).** A = karox6 wheel 6.0.0b8.dev8 (shipped defaults + rt1 prompt). B = same wheel with `--test-watch --baseline-check`. Upstream herogpuglm (glm-5.3-flash, reasoning xhigh).

**Tasks.** The 169 FAIR ids of pool10-13 (data/pools10_13.txt). Attempts 1, chunk 5, parallel 8.

**Validity.** Void a task if either arm never reached the model or hit a provider error; reasoning gate per arm. A run that ends on the agent time limit is valid.

**Primary (time).** Agent time B/A geo-mean with 95% CI. Secondary: test-command seconds, stash seconds, solves B−A with CI, cost, CPU, peak memory.

**Rule.**
- GO to one Haiku confirmation if: time upper bound < 1.0 and solves lower bound >= −6.
- REJECT if: time lower bound > 1.0, or solves upper bound < 0.
- Otherwise INCONCLUSIVE (no Haiku run).

**Smoke (run 50673315272, tasks 324,327).** Both arms 2/2, gate PASS, no errors; ~$0.03 per task per arm at GLM prices. Full run ~$11.

**Cost correction (2026-12-20 22:1x UTC, after 4 chunks, before any decision).** Real GLM spend ~$0.11 per task per arm (smoke tasks were easy): full run ~$37. Continued; HeroGPU left afterwards ~$20. One job (c05) died on a GitHub runner shutdown: re-run its tasks after the run.

## Result (2026-12-21, run 50675193078)

- 164 of 169 valid; chunk c05 (ids 540 545 546 547 551) died twice on a GitHub runner shutdown (first run and the re-run): void for both arms. Reasoning gate PASS.
- Solves B 112 vs A 114: −2 [−11, +7].
- **Agent time 0.95 [0.85, 1.05]**; cost 0.95 [0.87, 1.05] (totals $19.80 vs $21.04 at HeroGPU GLM prices); calls 0.95; CPU 0.92; peak memory 1.04.
- Mechanism works: stash test commands 223 -> 137, stash seconds 0.72 h -> 0.37 h, test commands 2172 -> 1850, test seconds 10.4 h -> 8.5 h (0.82x). Whole tool time only 0.95x (job_output waits ~7 h per arm dominate on GLM).

**Verdict: INCONCLUSIVE** (time upper bound 1.05 is not < 1.0; no REJECT condition). No Haiku run. The test kit removes ~18% of test time, but tests are too small a share of wall time for that to move total time clearly.
Spend: ~$41 + the c05 partial.
