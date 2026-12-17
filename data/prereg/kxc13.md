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

## Result 2026-12-17 (verdict)

Runs: 49709753639 (all 45 tasks; jobs c04-codex, c04-karox6, c05-* failed at 20:30 UTC on a Docker Hub pull before any model call and were re-run the same night with the same inputs), void re-run 49974757979 (tag kxc13r). Evaluation: `data/kxc13_eval.py kxc13_run kxc13r_run` (one validity function for all arms).

**Validity.** 8 tasks were void in the first pass, all for karox6b only: Harbor refused to start them in job c04-karox6b (`network_mode='allowlist' is not supported`, a runner Docker fault: task 865 with the identical task.toml ran in the same job). Per the prereg they were re-run once with all three arms (866 869 870 871 875 876 878 882); every re-run trial is valid. Final: 45/45 valid. Two karox6 trials (847 solved, 891 unsolved) hit the agent time limit (3550 s); a time limit is not a provider error, so they are valid. All 45 Codex logs end with turn.completed, none with turn.failed.

**Reasoning gate: PASS for every arm.** mismatch 0, collisions 0, missing 0% (karox6 119,628 match; codex 44,593; karox6b 64,456).

**Primary: TIE.** karox6 27/45, Codex 0.177.4 28/45, paired difference -1, 95% CI [-7, +6]. Only KaroX: faststream-3375, conan-19038, conan-20557, dbt-databricks-1240, hermes-webui-9346. Only Codex: a2a-python-1519, faststream-3365, fromager-775, sqlfluff-7168, psyclone-3191, nicegui-5171.

**Secondary, karox6 / codex per task (geo-mean, 95% CI):** agent time 3.89 [3.05, 5.06] (685 vs 149 min; median 8.6 vs 2.5 min), cost 3.07 [2.50, 3.77] ($9.31 vs $3.16 at 0.15/0.03/0.50), calls 2.02 [1.74, 2.33], output tokens 3.91 [3.31, 4.63] (2.12M vs 0.51M). Main container, 41 tasks with stats: CPU 3.36x (median 119 vs 43 s), peak memory 0.49x (median 562 vs 1,248 MiB).

**karox6b (`--finish-after-green`) vs karox6:** solves 27 vs 27, diff 0 [-5, +5]; output tokens 0.70 [0.60, 0.82], cost 0.59 [0.50, 0.70], agent time 0.56 [0.42, 0.72], calls 0.69 [0.62, 0.77], CPU 0.30x, peak memory 0.58x. Exploratory arm: no solve loss on held-out pool13 (fag9 -3, fag9r -1, kxc13 0), tokens -30% again; the flag's patch quality was not reviewed here (fag9r review: slightly worse).

**Addendum, blind patch review: CONFIRMED.** 22 tasks both solved (two batches: 17 from the first pass, 5 from the void re-run; key `kxc13_blind_key.json`, `kxc13_unblind.py`, reviews `kxc13_blind_codex.jsonl`, `kxc13_blind_neon.jsonl`). Codex gpt-6.3-astra: KaroX better 19, Codex 3, mergeable 8.27 vs 7.00, +1.27 [+0.41, +2.00]. Gemini 4 Neon: 18 vs 4, 8.55 vs 6.68, +1.86 [+0.68, +2.91]. Both CIs above 0; reviewers agree on 19/22 (17 KaroX, 2 Codex). KaroX patches add tests in 22/22, Codex in 16/22 (median added lines 81 vs 20). Codex wins cite smaller scope (procat-436, conan-19078) and two KaroX bugs beyond the tests (sqllineage-722 alias semantics, nicegui-5129 exception shadowing; otel-4677 per Neon).

**Verdict.** KaroX 6.0.0b8.dev2 ties Codex CLI 0.177.4 on solves (as codex12), is ~3.9x slower and ~3.1x costlier per task, uses half the memory, and writes clearly better patches by blind review. Efficiency remains the gap to close; `--finish-after-green` cuts ~30-40% of tokens/time with no solve loss on pool13.
