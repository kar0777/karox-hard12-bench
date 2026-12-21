# Pre-registration: tc1h — test clock + syntax check on Haiku (written 2026-12-21 before the run)

**Why.** gap_analysis_1221: KaroX and Claude Code spend about the same total time on Haiku, but KaroX loses on the 121 short tasks (geo 1.50) through test runs: one more per task and a few whole-suite runs of 10-20 min where one file would do. Earlier levers on test time were prompt rules (ts1: not adopted) or the test watch/baseline check (twh, tkglm: inconclusive). New here: KaroX measures time itself (the model cannot) — `--test-clock` notes how long a slow broad run took and that each repeat costs as much, sums slow repeats, and tells how long a known command usually takes when it goes to the background. `--syntax-check` adds one line when an edit breaks a .py/.json/.toml file (SyntaxError met in ~3% of Haiku trials).

**Arms (same job).** A = karox6 wheel 6.0.0b8.dev9, defaults (= dev8 behaviour, flags off). B = same wheel with `--test-clock --syntax-check`. Upstream anthropic (claude-haiku-5-5).

**Tasks.** The 84 FAIR ids of pool11+13 (data/pools11_13.txt); not used in the gap analysis (pool8+9, pool10+12). Attempts 1, chunk 5, parallel 9. Cost ~$1.8 per arm at eval prices; real spend expected ~$7-8 (eval prices ran ~2x low).

**Validity.** As rt1 (void on provider errors / usage-limit 429s; reasoning gate per arm).

**Primary.** Agent time B/A geo-mean with 95% CI. Secondary: test-command seconds, whole-suite seconds, solves B−A, cost, CPU, peak memory; count of clock and syntax notes shown.

**Rule.**
- ADOPT CANDIDATE if time upper bound < 1.0 and solves lower bound >= −5.
- REJECT if time lower bound > 1.0 or solves upper bound < 0.
- Otherwise INCONCLUSIVE. A/A noise for 85 Haiku tasks: time ±15% (twh), so only an effect of ~15%+ can pass.

## Result (2026-12-21, run 50762131280) — INCONCLUSIVE

- Valid 84/84, reasoning gate PASS, 0 usage-limit hits.
- Solves B 54 vs A 56: diff -2, 95% CI [-6, +2].
- Agent time geo 0.98 [0.84, 1.14] (totals 17.8k s vs 20.6k s).
- Cost 1.07 [0.97, 1.17]; calls 1.08 [1.01, 1.15]; output tokens 1.09 [1.00, 1.20].
- CPU 0.90, peak memory 0.91 (n=75).
- Notes shown: test clock 18 times in 13/84 trials; syntax check 0 times.
- Rule: time upper 1.14 >= 1.0 and lower 0.84 <= 1.0 -> INCONCLUSIVE. Not adopted.
- Eval price ~$3.8 for both arms; real Haiku spend ~2x (~$7.5).
- Correction: the reasoning gate "PASS" is empty here (0 replies checked on the anthropic lane), and the ~$7.5 is an
  estimate (eval price x2), not a dashboard figure.
