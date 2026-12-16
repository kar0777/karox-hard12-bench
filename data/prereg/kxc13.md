# Pre-registration: kxc13 - KaroX vs Codex CLI, latest builds, blind pool13 ($0)

Written 2026-12-15 before any run on these tasks.

**Why.** codex12 (pool12) gave a tie, 29 vs 26, CI [-1, +7], with Codex 0.174.0 and an older gateway. The audit asked for a rerun of BOTH agents on latest versions, a fresh blind pool, the same hours, and symmetric validity.

**Tasks.** All 45 FAIR ids of pool13 (never run by any arm): 812 814 815 817 820 821 822 824 825 826 833 834 835 836 839 843 846 847 848 853 854 855 856 858 860 862 864 865 866 869 870 871 875 876 878 882 884 889 890 891 892 896 897 899 905.

**Builds.** KaroX wheel 6.0.0b8.dev2 with shipped defaults (arm karox6). If fag9r passes, also karox6b = same wheel + `--finish-after-green` (exploratory arm; confirmation of the flag). Codex CLI 0.177.4 (latest on npm at writing), `model_reasoning_effort = "high"` as in codex12. The gateway enforces the same sampling profile for every arm.

**Run.** One arm per job, jobs interleaved chunk by chunk with alternating arm order (AB, BA, ...; scripts/plan_matrix.py), FreeInference GLM-5.3-Flash, attempts 1, chunk 9, parallel 1. Not side by side: the smoke 49549372523 (karox6+codex in one job, task 704) showed the 1-concurrent key starves Codex (27 gateway 429s, no successful call: Codex gives up, KaroX keeps retrying), which would be unfair to Codex. A one-task Codex-only smoke on 0.177.4 first (not scored): Responses path works, replay gate below holds.

**Validity (one function, both arms).** A trial is void if it never reached the model, was cancelled by the watchdog, has no verifier result, or ended on a provider/gateway error (5xx/429 exhaustion) without a solve. Same rule for every arm. A task counts only if all arms are valid; a void task is re-run once (all arms).

**Reasoning gate (both arms, from `reasoning_check`).** mismatch = 0 and collisions = 0; missing <= 5% of checked replies per arm. Fails -> the run is invalid until explained.

**Primary.** Solves on valid tasks, paired difference KaroX - Codex with a 95% bootstrap CI (10,000, seed 12). "KaroX ahead" only if the CI lower bound > 0, "Codex ahead" only if the upper bound < 0, else a tie.

**Secondary.** Per-task geometric-mean ratios of agent time, cost, calls, output tokens (same job, so time is comparable), CPU and peak memory (eval_cstats.py).

**Publication.** README gets the result whichever way it goes, with codex12 kept as the earlier result and these builds named.

## Addendum 2026-12-16 12:40 UTC, during the run, before any kxc13 result was looked at

Secondary, added because an exploratory blind review on codex12 (`data/codex12_blind.md`) found KaroX's patches strongly preferred (24:1 and 22:3): on every task kxc13's KaroX (karox6) and Codex both solve, the same blind review (random X/Y, two independent reviewers: Codex gpt-6.3-astra and Gemini 4 Neon, same prompt) reports wins and mean mergeable difference with a bootstrap CI. A "better patches" claim needs both reviewers' CI above 0. The primary (solves) is unchanged.
