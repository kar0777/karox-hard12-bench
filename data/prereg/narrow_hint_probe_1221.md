# Narrow-rerun hint — free probe ($0, 2026-12-21): NO-GO, not built, no run

Idea: before a slow broad test run is repeated, KaroX offers a ready narrow command (failed tests + tests of changed files).
Data: 327 shipped-prompt Haiku trials (duel89h, rt1 B, rt1r B, tc1h A). Script `broad_repeat_audit.py` (broad = suite,
directory or > 5 files, >= 60 s; background waits included; regex-based).

- 45 trials have such a repeat, 58 repeats, 3.88 h. After 49 of 58 the model did not edit source again (9 did; first published as 54, the edit detector dropped /testbed paths).
- Ceiling if EVERY repeat were replaced by a narrow run: geo wall 0.919. At half compliance about 0.96. Compliance itself
  cannot be proven from recordings; four earlier hints failed and bc73h reached 0.55x stash time, 0.94x test time.
- Test runs on the ORIGINAL code (`oldcode_audit.py`; commands are split into current-code and old-code parts by run
  count, an approximation): if broad ones cost 10 s, geo wall 0.96-0.98.
- Neither closes the gap below.

## Is the gap real? (`cross_run.py`)
| comparison | n | geo time | solves |
|---|---|---|---|
| dev8 / CC, same run (duel89h) | 79 | 1.44 [1.21, 1.70] | 54 vs 55 |
| dev8 or dev9 defaults / CC, all runs on shared tasks | 248 | 1.41 [1.27, 1.56] | 167 vs 159, diff [-1, +18] |
| dev8 prompt / old prompt, same runs (rt1 + rt1r) | 164 | 1.14 [1.02, 1.28] | 111 vs 114, diff [-11, +4] |

Most of the 248 pairs are cross-run (other day and runner load); the dev6 pair of the same kind gives 1.09 [0.90, 1.31].
