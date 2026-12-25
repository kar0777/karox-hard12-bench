# plain1: KaroX with its memory back and without the end stage, against Claude Code (written 2026-12-25, before the run)
Found in the finished runs of mem1, $0. When KaroX first said it was done, the page was kept; what follows (the fresh read, the look, the repair, the second look) only starts then. So the kept page is
the page KaroX would have delivered without these two options, and its time is known.
- Time until then: calendar 438, 684, seats 634, 435, sequencer 783, 705, carousel 1082, 637 s. By task 0.90 of the new Claude Code pages (0.69, 0.66, 1.29, 0.97); with the end stage 1.68.
- Checks: 127 of 132 before and after. The end stage repaired none of the five misses.
- Fault experiments failed on five pages with both states measured (calendar, seats) and sequencer 2: 3, 2, 4, 7, 6 before, 3, 1, 3, 6, 5 after.
- Looks (two blind Gemini Neon, calendar and seats): before 6.0, 7.5, 8.3, 8.8, after 6.5, 8.0, 7.0, 7.8. The scores for sequencer and carousel were not in when this was written.
The end stage was made and tuned (dev31 to dev37) on a KaroX that forgot its thinking. The guess: it mended what the lost memory broke, and is not worth its time any more.

Lane checked first (D-029): the free lane gives KaroX (both names) and Claude Code (Anthropic door, thinking blocks: input 193 -> 854, code word told 3 of 3) their thinking back.

## Run
GLM-5.3-Flash on the free lane, one job at a time, order alternating, limit 50 min, $0.
- karox41: dev41 with `--final-check` only, the default of the desktop runs. claude_code 2.1.354.
- Six tasks not in mem1: timeline (gantt), invoice, solitaire, golf, sheet, bikes; two pages per arm and task, 24 jobs. All have scripted checks.
  They are not new: dev29 and dev31 met them. Nothing was changed for one of them since, but KaroX's testing tools (real drag and keys) were made after faults seen on golf and the kanban board.

Measured
A. Time: per task mean of karox41 over mean of claude_code, six ratios averaged. A run at the limit counts 3000 s.
B. Checks: share passed over all tasks. A page that does not open counts 0. C. Looks 0-10, blind, twice Gemini Neon and once a fresh Claude, one set per task.
D. Share of the thinking seen, for every KaroX page; below 0.8 the page does not count and the lane is looked at first.

Rule
- KAROX LEADS: time at most 0.90, checks not fewer, looks not lower.
- LEVEL: time at most 1.10, checks at most 3 fewer in all, looks at most 0.5 lower.
- BEHIND: time above 1.25, or checks more than 3 fewer, or looks more than 0.5 lower. In between: NOT SHOWN.
Whatever comes, `--fresh-read` and `--fresh-look` stay options that are off; only LEVEL or better allows the sentence "without them KaroX is as fast as Claude Code on pages".
Limits known before: two pages per cell, times of one cell differ by up to 2.5; one model, one lane.

Changed 2026-12-25 after the first invoice page (Claude Code 5), before the first one of KaroX: "move a line with the mouse" took the handle at the upper edge of an 800 px window, where that page scrolls by itself
while something is dragged, so the line landed one place short; two undo checks failed with it. Moved by hand it works. Now the window holds the whole table (1500 px). For both arms alike.

## Result (2026-12-25, run 51785468014, 24 of 24 pages, all exit 0): BEHIND, by the checks alone
A. Time: 0.85 of Claude Code. gantt 0.85, invoice 0.78, solitaire 0.36 (Claude Code 1084 and 2117 s), golf 1.11, sheet 0.82, bikes 1.18; without solitaire 0.95.
B. Checks: KaroX 173 of 186, Claude Code 179 of 186: six fewer, the rule allows three. Every failed check was looked at by hand, for both arms, and is a fault of the page:
   KaroX sheet 1 (a cell below a changed cell goes blank), sheet 2 (after the formula bar was used typing stays there), invoice 1 and 2 (unused VAT rates shown as 0; 0.285 read as 285; sideways scroll on a phone;
   the new year does not start at 0001), solitaire 1 (a card taken at its top edge springs back), solitaire 2 (the tab crashed after a won game in most repeats, cause not looked for).
   Claude Code invoice 1 (3 x 0.335 = 1.02), gantt 2 (a click with the real mouse never opens the panel, six checks with it: its tests used made-up events).
C. Looks: KaroX 7.3, Claude Code 7.0 (Claude 6.7 / 6.5, Neon 7.5 / 7.4 and 7.7 / 7.1).
D. Thinking seen: 1.0 or more on all twelve KaroX pages.
So: without the end stage KaroX is faster and looks no worse, and it is behind in correctness. Its 13 failed checks, on 6 of its 12 pages, are nearly all rules written in the task.

What Claude Code does and KaroX does not: on five of six tasks it writes a file with 34 to 81 checks right after the page and runs it again after every change; KaroX tries the page by hand, 18 to 77 browser calls, and keeps
nothing. Answer in KaroX dev43: `--page-tests`, the browser tool runs a file of page tests in Playwright's words.

Free probe before any run ($0, one request per page, `desktop/probe/pagetests`): GLM gets the task, a finished KaroX page with faults our checks had found, and the new action, and writes the tests in one go.
| page | tests, checks | time to write | failed checks of the bench it catches |
|---|---|---|---|
| sheet 1 | 17, 103 | 119 s | 3 of 3 |
| invoice 1 | 16, 121 | 139 s | 1 of 2, and a rounding fault (0.085 to 0.08) the bench does not know |
| sequencer 39-2 | 14, 123 | 120 s | 1 of 1 |
| calendar 39-2 | 30, 114 | 156 s | 0 of 1 |
| seats 39-1 | 25, 129 | 125 s | 1 of 1 |
| seats 39-2 | 25, 121 | 117 s | 2 of 2 |
| solitaire 1 | none: 32,000 tokens of thinking, cut | 208 s | 0 of 2 |
| gantt 1 (no known fault) | 18, 94 | 63 s | - |
8 of 12 known faults. A run of a file takes 5 to 19 s. The price: by a rough look about half of the failed tests are mistakes of the test, which the agent has to tell apart.
