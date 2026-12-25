# pt1: KaroX that keeps page tests, against Claude Code (written 2026-12-25, before the run)
plain1 (`data/prereg/plain1.md`): KaroX dev41 is faster than Claude Code (0.85) and looks no worse (7.3 / 7.0), but fails 13 of 186 checks to 7. Claude Code keeps a file of checks and runs it again after every change.
dev44 `--page-tests`: the browser tool gets action=test, a file of tests in Playwright's words, run by KaroX with real mouse and key events, three at a time; one rule in the prompt asks for it when a page is built.
Free probe before (`desktop/probe/pagetests`, in plain1.md): tests GLM writes in one go catch 8 of 12 known faults, in about 120 s; about half of the tests that fail are wrong themselves. Whether KaroX repairs the page
rather than the test, and what that costs in time, only a run can show.

## Run
GLM-5.3-Flash on the free lane, one job at a time, limit 50 min, $0. karox44: `--final-check --page-tests`. claude_code 2.1.354.
- Seen tasks, on which dev41 failed 13 checks: gantt, invoice, solitaire, sheet. Two pages of karox44, one more of Claude Code (three with plain1, for the lane's speed today).
- Tasks nobody looked at for this idea: kanban, sales. Two pages per arm.
20 jobs, arms mixed in order.

Measured
A. Checks, the same check.py for all; every failed one is looked at by hand for both arms.
B. Time, mean per task, against Claude Code of this run. For dev41 its ratio to Claude Code in plain1 is the comparison (0.95 over gantt, invoice, sheet; solitaire apart, there Claude Code took 1084 and 2117 s).
C. Looks 0-10, blind, as in plain1. D. Thinking seen, below 0.8 a page does not count.
E. Per KaroX page: was action=test used, how often, tests, failures at the last run, was the page changed after it. A page on which it was never used counts all the same.

Rule
- PAGE TESTS WORK: karox44 fails at most 6 checks on the eight pages of the seen tasks (dev41: 13), and its time against Claude Code is at most 1.25 times that of dev41.
- KAROX LEADS (all six tasks, against all Claude Code pages, plain1's included for checks and looks): share of checks passed not lower, looks not lower, time at most 1.00.
- PAGE TESTS DO NOT WORK: 11 or more failed checks on the seen tasks. Then E says why, before anything is changed. In between: NOT SHOWN.
Limits known before: two pages per cell; the seen tasks showed the need for tests, though no text or code names one of them; one model, one lane.

Changed 2026-12-25 18:40 UTC, after two KaroX pages (sheet 956 s, 22 of 22; kanban 395 s, 21 of 21) and two of Claude Code (sheet, kanban): the logs show the new tool costing time for reasons that have nothing to do
with the idea. A page error came back without its place (four minutes of search on sheet), a path given as code was run as code, a small trial replaced the kept file. dev45 mends that; the prompt and the tasks' text are
the same. The run starts again with karox45 in place of karox44, two new pages per task. The two dev44 pages are shown in the result but do not count; Claude Code's two pages count (same day, same lane).

Stopped by the user after 11 pages (2026-12-25, run 51830722719): NO VERDICT by the rule
| task | karox45 | Claude Code |
|---|---|---|
| gantt | 559 s, 21/21 | 521 s, 15/21 |
| invoice | 587 s, 17/21 | 543 s, 19/21 |
| kanban | 334 s, 21/21 | 536 s, 19/21; 253 s, 21/21 |
| sales | 552 s, 18/18 | 346 s, 18/18 |
| sheet | 768 s, 22/22 | 517 s, 22/22 |
| solitaire | 744 s, 17/17 | - |
Checks 116 of 120 against 114 of 124. Time per page 1.22; with every token at 140 a second, the measured tool seconds and 0.9 s a step: 0.94 (plain1 solitaire included). The lane gives 90-270 tokens a
second by the minute, so one pair says little about time (+-30 to 40 %). The two dev44 pages: 43 of 43.
Tool faults seen in the logs and mended in dev46: `goto` ignored its address, `url()` was stale (sales: four mini tests to find that the tool was wrong), checks of a failed test waited 2 s each (sheet: 49 -> 22 s).
