# en3g: en2g anew with 6.0.0b11.dev3 (GLM, $0)

Written 2026-12-27 before the run. Same lane, eight tasks, reading and rule as data/prereg/en2g.md; arm A 6.0.0b10, arm B 6.0.0b11.dev3 (`finalcheck` 13540c4: verify13's
code with the wording of enw1). The two A trials of en2g are not reused.

**Stopped 2026-12-27 after 2 of 4 pairs of jobs (run 52137827363), no verdict: the feature went out by verify13/13b.** All four tasks solved by both builds. Agent time A / B:
graphistry-2380 1938 / 1981 s, pypsa-2189 947 / 886, graphistry-2386 606 / 525, darts-3327 449 / 255. Two B trials had a passed check that ended early; neither
ran a directory or suite afterwards (pypsa-2189 one test file again, 102 s). Lane: every request a success, reasoning passed back without a mismatch.
