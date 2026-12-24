# desk7: real input and a fresh read, on new tasks, next to Claude Code (written 2026-12-24, before the run)
Why: in desk5 KaroX's pages looked like Claude Code's but worked worse (67 of 78 checks against 78). Two causes seen in its logs, each with a remedy that was
tried for free first:
1. It tested with events its own script made, which move no focus and fire no blur or dragend. Now its browser tool drags and presses keys for real (dev30).
   Without a model: three faults it had passed as PASS show up in 10 s.
2. It repeated its slip in its own check script (refunds added in the page and in the check). `--fresh-read` (dev31): before finishing, the same model sees
   only the task and the finished files, once, without tools; its claims go back to the agent to be checked. Probe on 12 finished pages: 6 of the 8 pages with
   a known fault had that fault named, the refunds in 4 of 4. On one correct page it thought for 335 s and gave no answer.
   The reviewer dropped earlier (--review, spec1-3) read changes of existing projects; this one runs only when something new was built.

Run: karox31 (defaults, --final-check, --fresh-read) and claude_code 2.1.354, GLM-5.3-Flash on FreeInference, one at a time, $0, 50 minutes at most.
4 new tasks x 2 attempts x 2 arms = 16 runs, order alternating. None of the tasks was used while the two remedies were made.
Checks: gantt 21, invoice 21, solitaire 17. Written with the tasks; a correct page by another model passes all 59; of 11 pages broken on purpose 10 were
noticed, the 11th showed a weak check, corrected before the run.

Measured
A. Checks passed, of 118 per arm (a run without a page or at the limit: 0).
B. Looks 0-10, blind, two judges, as in desk5; snow globe included.
C. Inside each karox31 run: the checks on the copy kept before the fresh read and on the final page. No second arm is needed for this.
D. Time, and how often real input and made-up events were used.

Rule
- FRESH READ HELPS: over its six checked runs at least 3 more checks pass after the read than before, and no run loses more than one.
  HARMS: fewer pass after than before. Otherwise NOT SHOWN.
- LEVEL WITH CLAUDE CODE: at most 3 checks fewer and looks at most 0.5 lower. AHEAD: at least 4 checks more and looks not lower. Otherwise BEHIND.
Limits known before: two pages per cell, no dev29 arm, so a better level than in desk5 cannot be put down to one of the two changes except by C;
the tasks were written by the same hand as the checks.

Changed 2026-12-24 after the first run (invoice.karox31-1), before any page of Claude Code was finished: two checks typed "1.005" and "1,125", which the
German or the English way are also 1005 and 1125, and the task does not say which. Now "0.285" and "0,125", which have one meaning. For both arms alike.
Changed 2026-12-24 before any solitaire page was made: the check "won game says so" compared the text of the page, which the score alone changes, so a page
broken on purpose passed it. Now new visible words must appear and the clock must stand still, both named in the task. The line above that every broken page was noticed
was wrong for this one until now.
Changed 2026-12-24 after gantt.claude_code-1: the checks took it for granted that "add task" opens the panel. The task does not say so; this page puts a new bar
on the chart at once, and 17 checks fell for that alone (4 of 21, now 21 of 21). The check now opens the new bar if no panel is open. For both arms alike.

Added 2026-12-24 with 3 of 16 pages finished (21 of 21 each), because the checks may be too easy to tell the arms apart:
E. Fault hunt, a second measure that does not change the rule above. For every page of the three checked tasks Gemini Neon gets the task and the page under a
   letter, without the maker's name, and lists behaviour that breaks the words of the task. Each claim is tried in a real browser; only confirmed ones count,
   each fault once per page. Reported as confirmed faults per page and arm. KaroX's copies from before the fresh read are hunted in the same way.
Changed 2026-12-24 after solitaire.claude_code-2 (2 of 17, now 17 of 17), for all pages alike: the solitaire checks looked for the cards inside the pile's
element; the task only asks for data-pile on each pile, and this page puts the cards beside the piles with the pile's name on the card. Both are read now. The
page is given 1.3 s instead of 0.4 s after the window gets narrow (its cards glide there). All finished pages were checked again with this version, the pages
broken on purpose are still noticed. Three of the four changes to the checks after pages were seen were in favour of Claude Code, one touched both arms.
