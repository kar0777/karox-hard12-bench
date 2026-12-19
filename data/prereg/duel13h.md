# Pre-registration: duel13h — KaroX vs Codex vs Claude Code on Claude Haiku 5.5 (written 2026-12-19 before any run)

**Why.** Today's three KaroX flags (batch-steps, fg3) gave nothing on Haiku; the GLM speed gap looks model-specific. This duel shows where KaroX actually stands against the two reference CLIs on one model, so the next work targets a real deficit.

**Arms (side by side in one job):** karox6 (wheel 6.0.0b8.dev6, shipped defaults: no experimental flag), codex, claude_code; all through the same gateway on upstream anthropic (claude-haiku-5-5).
**Tasks:** the 84 FAIR ids of pool11 + pool13 (as bs11h/fg3h). Attempts 1, chunk 5, parallel 8. Cost ~ $3.
**Validity:** as kxc13 with time limit valid; a task counts only if all three arms are valid. Before evaluating, grep the audit for 429 usage/concurrency and check that every arm reached the model.
**Measures (descriptive, no default change follows):** solves per arm and paired differences KaroX−Codex, KaroX−Claude Code (bootstrap 10,000, seed 12); agent time and cost geo-mean ratios; calls per task. Then a blind review of the tasks all arms solved only if solves are within ±3 (quality decides a tie).
**Reading:** a deficit counts if its 95% CI excludes zero (solves) or 1 (time/cost).

Addendum (before any trial): the anthropic lane had no Codex alias; added hard12-codex (same litellm block as karox6) and the profile alias. A 1-task smoke run (608) checks that Codex reaches the model before the full run.

Addendum (2026-12-19, before the full run): Codex cannot run on this lane yet. Smoke runs 50514732855 and 50515980307: after its first tool call every Codex request is rejected by Anthropic ("does not support assistant message prefill"), even with the gateway putting the reply text before its calls (not reproducible offline with LiteLLM 1.91.0). The full run is therefore KaroX vs Claude Code only (Codex vs KaroX on one model is measured on GLM: codex12/kxc13). Same tasks and rules.
