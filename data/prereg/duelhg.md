# Pre-registration: duelhg — KaroX dev8 vs Claude Code on HeroGPU DSV4.1F-1017 (written 2026-12-20 before the run)

**Why.** On Haiku, dev8 vs Claude Code was a solve tie with better quality but 1.44x time (duel89h, 79 tasks). The decisive comparison needs a larger, cheap sample on one model: same model, two harnesses.

**Arms (same job).** karox6 = wheel 6.0.0b8.dev8; claude_code (through the gateway, model alias claude-haiku-5-5 -> deepseek-v4.1-flash-1017, reasoning xhigh). Upstream herogpu.

**Tasks.** The 169 FAIR ids of pool10-13 (data/pools10_13.txt), same as rt1hg, so karox dev8 solves are also comparable to rt1hg. Attempts 1, chunk 5, parallel 8. Budget about $25 (rt1hg: $10.9 per KaroX arm).

**Validity.** Smoke (2 tasks) must show both arms solving and reasoning gate PASS for claude_code. Tasks void if either arm never reached the model or hit a provider error. Reasoning gate per arm.

**Measures.** Solves KaroX-CC with 95% CI; time, cost, calls; CPU and peak memory; blind Neon review of both-solved pairs (KaroX-CC); test files in patches.

**Reading.** KaroX "better than Claude Code" if: solves lower bound > 0, or (solves lower bound >= -3 and Neon lower bound > 0); and cost upper bound < 1.2. Worse if solves upper bound < 0 or Neon upper bound < 0. Time is reported, not gated (known gap).
Only a clear result here goes to one Haiku confirmation run.

**Smoke (run 50632055983, tasks 324,327).** Both arms 2/2, gate PASS. Claude Code on this model: time 8x KaroX, cost 4x ($0.12 vs $0.03 per task), calls 3x. Full run estimate revised to ~$32.

## Result (2026-12-20): STOPPED after 9 of 34 chunks, not a valid harness comparison

45 tasks valid: KaroX 32 vs Claude Code 25, +7 [+2, +13]; time 0.21, cost 0.34, CPU 0.78, peak memory 0.32.
But Claude Code hit the 1-hour agent timeout on 20 of 45 tasks (on Haiku: 1 of 164). Through the gateway it runs a non-Claude model under the claude-haiku-5-5 name and wanders (~160 Bash calls per task: pip cache, git fsck, hunting the upstream package).
Reading: KaroX is far more robust on an open model; this says nothing about Claude Code on its own model. Stopped to save budget (user OK). The harness duel stays on Haiku; Claude Code pin 2.1.337 should move to the newest (2.1.353) before it.
