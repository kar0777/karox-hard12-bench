# Test-time audit ($0, 2026-12-21) — third version; replaces 1c4daee and 2361da5

Withdrawn: v1 (1c4daee: "test-time levers have a 16% ceiling, stop them") and v2 (2361da5: "tests are 38% / nearly
the whole gap", 2.29 h excess).
- v1 pooled dev6 with dev8, left out `job_output` waits, and read pass/fail from piped (always 0) exit codes.
- v2 missed that Claude Code waits for background tests OUTSIDE tools (Monitor / ScheduleWakeup end the turn);
  that wait was booked as model time.
- `tmap_audit.py` sees only edit/write tool edits, while Haiku edits mostly through bash: its 1351 s is invalid.
- `rerun_audit.py` was overwritten by v1; the original (cache0 probe) is restored.

Script: `data/wait_audit.py`: wall = tools + model requests (gateway audit) + idle.
"Test+wait" = test commands + wait calls + idle; idle includes ~10-15 s of startup/overhead per trial.

| run (KaroX version) | wall KaroX / CC | test+wait KaroX / CC | geo wall | geo without test+wait |
|---|---|---|---|---|
| duel1012h (dev6, 85) | 5.19 / 6.12 h | 3.83 / 4.78 h | 1.08 | 0.98 |
| duel13h (dev6, 84) | 5.34 / 3.62 h | 4.37 / 2.67 h | 1.19 | 0.94 |
| duel89h (dev8, 79) | 5.99 / 4.75 h | 5.07 / 3.91 h | 1.44 | 1.11 |

- dev8: excess 1.16 h (19% of KaroX wall); median 84 s vs 50 s. Model time is about equal (0.76 vs 0.66 h).
- The five largest cases sum to 1.07 h: pydicom-2361, faststream-2951, pipecat-5760, a2a-1122, uxarray-1646.
  Inspected: broad suites, partly run again on the original code (pipecat-5760: the whole suite, ~265 s, three times;
  CC ran three files, 16 s). vera-1431 and vera-1340 are NOT KaroX losses: CC waited as long.
- By CC wall: < 3 min (62 tasks) 1.61, 3-8 min 1.24, > 8 min 0.82. Grouping by CC's own time exaggerates this trend
  (regression to the mean).
- rt1 + rt1r (same pools, old prompt vs dev8 prompt, 164 pairs): trials with a `git stash` test command 83 -> 120;
  no consistent effect on their time.
- Removing test time is arithmetic, not a forecast (bc73h: stash time 0.55x, test time only 0.94x).
