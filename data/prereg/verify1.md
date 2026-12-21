# Pre-registration: verify1 — can KaroX itself make the final check cheaper? ($0, no model; written 2026-12-21 before the run)

**Why.** On short tasks KaroX (dev8) reaches its last source edit as fast as Claude Code (0.97); the gap arises after it
(`phase_audit.py`, same run, 55 tasks: 47 s vs 26 s, 6.0 vs 3.1 test runs). Package: (1) a spare process with the
third-party modules already imported serves the next test run; (2) independent runs go side by side; (3) one call does the
whole final check (new test on the fix, new test on the original code, neighbour tests).
**Probe.** 30 tasks drawn at random (seed 1221) from shipped-prompt Haiku trials whose patch has a test file; the agent's
patch in the task's own image, a fresh container per mode: serial, parallel, warm, serial again. Outcomes from JUnit.
**Void:** patch does not apply, no report, a mode missing, or a run hits its 150 s limit. A comparison whose serial (or
cold) repeats disagree with each other is unstable and not counted.
**Measured.** Warm saving per run = median cold - median warm, as a share of cold; contention = parallel wall / longest serial run.
**GO to build if all hold:** (a) >= 15 counted tasks; (b) parallel gives the serial failed set for the fix and the
original code, and warm gives the cold outcomes, in >= 90% each; (c) with the measured medians in the simulation over the
327 recorded trials, the package at HALF effect of part 3 gives geo wall <= 0.85; (d) peak memory parallel / serial <= 1.5
(median). Otherwise NO-GO. GO means "build", not "adopt": whether a model uses the call needs a model run.

**Amendment (2026-12-21, before the second run).** Run 50887308429 was cancelled after 10 tasks, which I had read. Two probe
faults: (1) `git stash` fails when the patch adds files, so "original code" in serial mode was the fixed code (haystack
10029, 12685, 12907); now old contents are written back file by file. (2) The separate work tree lacked git-ignored built
files (pyqasm-332); now they are copied, as KaroX's `--baseline-check` already does. The rule is unchanged; all 30 tasks are
measured again and only the second run counts.

## Result 2026-12-21 (run 50888443115, `verify1_eval.py`): NO-GO (condition d)
30 tasks, 24 counted (6 void: a mode missing or the 150 s limit; mostly long suites, so long runs are under-represented).
| condition | value | bar | |
|---|---|---|---|
| (a) counted tasks | 24 | >= 15 | pass |
| (b) parallel = serial failed sets | 23/23 | >= 90% | pass |
| (b) warm = cold outcomes | 23/24 (nicegui-5541: tests lost) | >= 90% | pass |
| (c) simulated geo wall, half effect of part 3 | 0.786 | <= 0.85 | pass |
| (d) peak memory parallel / serial, median | 1.73 (max 7.12) | <= 1.5 | FAIL |
Other medians: contention 1.09, CPU 1.10, warm saving 36% per run, spare process 69 MB (max 412). Simulation: parts 1+2
alone 0.891, package at full effect 0.666.
Post hoc, not part of the rule: with no side-by-side runs (warm start + one call, in sequence) 0.904 at half effect, 0.849
at full effect: misses (c).
