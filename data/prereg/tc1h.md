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
