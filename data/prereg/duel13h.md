# Pre-registration: duel13h — KaroX vs Codex vs Claude Code on Claude Haiku 5.5 (written 2026-12-19 before any run)

**Why.** Today's three KaroX flags (batch-steps, fg3) gave nothing on Haiku; the GLM speed gap looks model-specific. This duel shows where KaroX actually stands against the two reference CLIs on one model, so the next work targets a real deficit.

**Arms (side by side in one job):** karox6 (wheel 6.0.0b8.dev6, shipped defaults: no experimental flag), codex, claude_code; all through the same gateway on upstream anthropic (claude-haiku-5-5).
**Tasks:** the 84 FAIR ids of pool11 + pool13 (as bs11h/fg3h). Attempts 1, chunk 5, parallel 8. Cost ~ $3.
**Validity:** as kxc13 with time limit valid; a task counts only if all three arms are valid. Before evaluating, grep the audit for 429 usage/concurrency and check that every arm reached the model.
**Measures (descriptive, no default change follows):** solves per arm and paired differences KaroX−Codex, KaroX−Claude Code (bootstrap 10,000, seed 12); agent time and cost geo-mean ratios; calls per task. Then a blind review of the tasks all arms solved only if solves are within ±3 (quality decides a tie).
**Reading:** a deficit counts if its 95% CI excludes zero (solves) or 1 (time/cost).

Addendum (before any trial): the anthropic lane had no Codex alias; added hard12-codex (same litellm block as karox6) and the profile alias. A 1-task smoke run (608) checks that Codex reaches the model before the full run.

Addendum (2026-12-19, before the full run): Codex cannot run on this lane yet. Smoke runs 50514732855 and 50515980307: after its first tool call every Codex request is rejected by Anthropic ("does not support assistant message prefill"), even with the gateway putting the reply text before its calls (not reproducible offline with LiteLLM 1.91.0). The full run is therefore KaroX vs Claude Code only (Codex vs KaroX on one model is measured on GLM: codex12/kxc13). Same tasks and rules.

## Result 2026-12-19 (run 50517608547, KaroX dev6 defaults vs Claude Code), `duel13h_eval.py duel13h_run`
Valid 84/84, no problems, no 429.
- Solves: KaroX 58, Claude Code 54, **+4 [-1, +10]** (only KaroX: a2a-python-1540, conan-20557, moto-9964, pyqasm-306, psyclone-3191, nicegui-5171; only CC: faststream-3375, nicegui-6543).
- Cost (Console price): KaroX/CC **0.63 [0.57, 0.70]**; calls 0.85 [0.78, 0.93]; output tokens 0.94.
- Agent time: KaroX/CC **1.19 [1.01, 1.40]** (totals 19,230 s vs 13,018 s; includes KaroX's ~5 s post-run interview per task, ~2%).
**Where KaroX's time goes:** model 3,688 s (20%), test commands 11,193 s, waits on background jobs (job_output) 2,780 s. Claude Code's test commands: 6,905 s. Short and medium test runs are the same for both (<180 s: KaroX 368 runs 6,285 s, CC 405 runs 6,488 s); the gap is very long runs: >180 s KaroX 16 runs 4,907 s vs CC 1 run 416 s, plus 8 job_output waits (~2,780 s) — whole-suite runs of large projects, often repeated (graphistry-2433 x4, pypsa-2226 x3). None of KaroX's 6 extra solves had such a run.
**Reading:** KaroX solves at least as much, ~37% cheaper; it is slower only because it runs and repeats whole test suites of large projects.

## Blind review 2026-12-19 (Gemini Neon only, user's choice)
52 both-solved pairs, `duel13h_blind_build.py` -> D:/review-duel13h-neon (T01-T26) and -neon2 (T27-T52), key `duel13h_blind_key.json`, `duel13h_unblind.py`.
Claude Code better 26, KaroX better 15, tie 11; mean mergeable KaroX-CC **-0.35 [-0.88, +0.19]** (A/A noise ~±0.4: not significant, leans to Claude Code). Patches with a test file: KaroX 16/52, Claude Code 20/52.
Reasons for Claude Code wins: about a third are the same production fix where Claude Code also added a regression test; the rest are completeness (adjacent cases/paths of the root cause KaroX missed) and a few cleaner designs.
