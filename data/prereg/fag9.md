# Pre-registration: fag9 - live screen of --finish-after-green ($0)

Written 2026-12-14 before the run. Basis: firstgreen12.md (0 of 74 tasks gained a solve after the first green test).

**Mechanism.** KaroX 6.0.0b8.dev1 with `--finish-after-green`: once per run, when tracked source has changed and a test command's output shows passes and no failures, one notice asks the model to finish unless it can name an open requirement. No hard stop. Off by default.

**Arms.** karox6 = the wheel as is; karox6b = the same wheel with the flag. One arm per job, one job at a time (the key allows 1 concurrent request).

**Tasks.** 36 of the 55 FAIR pool9 tasks, random sample with seed 12: 372,376,379,390,394,395,398,399,403,410,411,416,422,424,425,428,430,438,441,442,450,454,456,461,463,466,468,470,478,479,480,481,485,486,487,490. Never used for this rule; older KaroX builds ran them on Haiku. pool13 stays blind.

**Lane.** FreeInference, GLM-5.3-Flash, attempts 1, chunk 9. Validity as in codex12.md; a void task is re-run once.

**Primary.** Output tokens per task, ratio B/A (geometric mean, bootstrap over tasks, 10,000, seed 12), and solves (paired difference, same bootstrap). Secondary: calls, agent time (arms run at different hours), how often the notice fired, steps after it.

**Decision.**
- Pass: token ratio <= 0.85 with upper 95% bound < 1.0, and solve difference B - A >= -1 task. Then a blind review of the diffs, a small Haiku check (cap $2) and a confirmation on pool13, all before any change of the default.
- Solve difference <= -3: reject.
- Otherwise: read the trajectories where the arms differ; no default change.

36 tasks cannot prove equal solves (about +-12 points); the solve rule only catches clear harm.
