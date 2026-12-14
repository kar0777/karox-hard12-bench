# Pre-registration: codex12 — KaroX 6.0.0b7 vs Codex CLI ($0)

Written 2026-12-12 before the run.

**Why:** the KaroX README compares KaroX with Claude Code and OpenCode only. Codex CLI is the other big coding CLI, and readers ask how KaroX stands against it. No Codex result for KaroX 6 exists yet (the codex arm was only wired to the stealth lane, which ended 2026-12-08).

**Setup:**
- Tasks: the 36 FAIR ids of the pool12 holdout used by duel12g/duel12g2 (`night_tasks.txt` numbers): 704 705 707 716 725 726 730 731 734 737 742 743 745 748 753 755 758 768 771 773 774 775 776 778 782 784 788 792 793 796 797 802 804 805 806 810.
- Arms side by side in one job: `karox6+codex`.
- Lane: upstream `dahl2` (GLM-5.3-Flash, profile hard12-glm53f-dahl2-v1). Codex goes through the new `hard12-codex` alias, the same deployments as `hard12-karox6`.
- Run settings: attempts 1, parallel 6 (12 agents at once).
- Builds: KaroX wheel `karox6-6.0.0b7` (= release v6.0.0b7, shipped defaults); Codex CLI 0.174.0 (pinned in hard12_agents.py), `model_reasoning_effort = "high"` in its config, the gateway enforcing the same sampling profile for both.
- A smoke run comes first: codex alone on task 704, one attempt, to prove the Responses path works on this lane. If Codex cannot edit files or every call fails, the arm is fixed before the real run; the smoke is not scored.

**Validity:**
- A task counts only if both arms are valid (trio_report.py rule: a trial that never reached the model is void).
- A voided task (provider 429 exhaustion, a mid-retry death, the watchdog) is re-run once.

**Primary: solves.** Solved tasks per arm on valid tasks, and the paired difference with a 95% bootstrap CI over tasks (10,000 resamples, seed 12). A lead counts only if the CI excludes 0; with one attempt on 36 tasks a tie is the expected outcome.

**Secondary** (reported, not decisive): agent wall time (geometric-mean ratio per task), model calls, tokens, CPU and peak memory.

**Publication:** the README gets the result whatever it is, with the setup above, the number of valid tasks and the CI.

## Addendum 2026-12-12 19:20 UTC, before the real run: lane changed to FreeInference

The codex smoke on `dahl2` (run 49012623187) showed the arm works (Responses path, commands run), but the free Dahl tier was full: 59 of 63 calls got 429 "model at concurrency capacity", and Codex gives up after its retry limit. A run there now would be mostly void.

The real run therefore uses upstream `freeinference` (the same model, GLM-5.3-Flash, profile of that lane). Its key allows 1 concurrent request (probed today), so the arms do NOT share a job: `arms=karox6,codex` (one arm per job), `chunk=9` (4 jobs per arm, 9 tasks each, under the 355-minute job limit), `parallel=1` (one job at a time, so one agent at a time and no 429 contention). Same 36 tasks, attempts 1, same wheels and versions as above.

Consequence: wall times come from different runners at different hours and are reported only as a secondary, unpaired figure. Solves stay the primary, paired per task, with the validity rule and the bootstrap CI as written above.

## Addendum 2026-12-13, after run 49013585062: the Codex arm was handicapped by this harness; Codex is re-run

Run 49013585062 finished KaroX on all 36 tasks (29 solved) and Codex on 26, after which the lane's daily quota ($40) ran out. On those 26 tasks: KaroX 19, Codex 13. **This Codex result is not valid and is not published as a comparison.**

Why: with the same enforced settings, Codex's model calls contained reasoning in 11% of cases (KaroX 68%), falling from 80% on the first call to 3% after 30 tool results. LiteLLM's Responses-to-chat bridge drops the model's reasoning from the history, and GLM stops thinking when its history shows none. KaroX and OpenCode speak chat completions and send reasoning back themselves; a native Responses provider would keep it for Codex too. So the loss belongs to our gateway, not to Codex.

Fix, made before any new Codex trial: `gateway/race_audit.py` keeps each reply's reasoning by tool-call id and puts it back (test: `gateway/tests/test_reasoning_replay.py`, real LiteLLM 1.91.0 bridges). The audit now records `call_messages` and `reasoning_messages` per request for every arm. The same defect hit the claude_code arm on chat-completions lanes; it is fixed by the same code.

Plan: Codex runs again on ALL 36 tasks (not only the missing 10), same lane, model, version, attempts and settings. KaroX's 36 results stand: its request path did not change. Primary metric, validity rule and bootstrap as above. Gate: at least 90% of `call_messages` whose reply had reasoning must carry it; this is checked on a smoke run first. The first Codex result and this reason are disclosed next to the final one, whichever way it goes.

## Result 2026-12-14 (run 49184066437)

Gate: 35,773 of 35,773 replays carried; ~90% of calls reasoned at every history length. All 36 tasks valid. **KaroX 29, Codex 26; difference +3, 95% CI [-1, +7]: a tie.** Secondary (KaroX / Codex, geometric mean per task): agent time 4.0x, cost 2.8x, calls 1.9x, output tokens 3.8x; peak memory 0.32x. Scripts: `data/codex12_gate.py`, `data/codex12_pair.py`.
