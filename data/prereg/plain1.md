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
