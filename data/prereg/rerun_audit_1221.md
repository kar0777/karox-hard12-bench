# Test-time audit ($0, 2026-12-21) — CORRECTED, replaces the first version (commit 1c4daee)

The first version was wrong; its conclusion ("test-time levers have a 16% ceiling, stop them") is withdrawn. Errors:
- it pooled duel1012h (KaroX dev6) with duel89h (dev8, the shipped version);
- it left out `job_output` waits on background tests (1.2 h in duel89h alone);
- "green" was read from exit codes, but nearly all test commands are piped (`| tail`), so the code is almost always 0;
- it also overwrote the older `rerun_audit.py` (cache0 probe); that file is restored.
`tmap_audit.py` detects edits only through the edit/write tools, while Haiku edits mostly through bash: its
"whole-suite after an edit" number (1351 s) is invalid.

Script: `data/test_time_audit.py` (interval union per trial, background waits included).

| run (KaroX version) | KaroX wall / tests | Claude Code wall / tests | geo wall | geo wall without tests |
|---|---|---|---|---|
| duel1012h (dev6, 85) | 5.19 / 3.45 h | 6.12 / 2.68 h | 1.08 | 0.91 |
| duel13h (dev6, 84) | 5.34 / 3.95 h | 3.62 / 2.00 h | 1.19 | 1.01 |
| duel89h (dev8, 79) | 5.99 / 4.70 h | 4.75 / 2.41 h | 1.44 | 1.08 |

- For dev8 the test excess is 2.29 h of 5.99 h (38%) and explains most of the wall gap. Five tasks hold 1.56 h of it.
- Same-pool effect of the dev8 prompt (rt1 + rt1r, 164 pairs): trials with a `git stash` test command 83 -> 120,
  such commands 142 -> 259. Their time went 1.16 -> 0.93 h in rt1 and 0.75 -> 1.80 h in rt1r: no consistent time effect.
- Caveats: removing test time from the wall is arithmetic, not a forecast; a model may reinvest saved time (bc73h:
  stash time 0.55x, test time only 0.94x). Test and wait detection is by regex.
