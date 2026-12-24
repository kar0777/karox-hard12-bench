# desk5: KaroX dev29, which asks for a thinking level itself (written 2026-12-23, before the run)
Why: in desk4 KaroX was behind on visual tasks. Cause found with a free probe of its real request: without `--effort` it asked for no thinking level, and
the model thought 0.1-4k characters before its first action; with `high` 21-48k. dev29 asks for `high` when the user chose none (GLM 5.3; Claude 4.5-4.8 the
same, GPT-5.1-5.4 medium). It also holds the dev28 fix (browser checks count as work). Neither is made for one of these tasks.
Run: KaroX only (the owner's wish), its defaults plus --final-check as in desk4, 16 runs, one at a time, GLM-5.3-Flash on FreeInference, $0, 50 minutes at most.
- 4 new tasks x 2 (runs 1 and 2): tram (Three.js), sheet, golf, bikes (plain front end). They show the level on tasks nobody has tuned for; no rival ran them.
- the 4 desk4 tasks x 2 (runs 3 and 4): compared with the desk4 pages of karox dev27, claude_code and zcode, which ran one night earlier on the same lane.

Measured
1. Blind picture score 0-10 as in desk4, two judges (Claude, Gemini Neon). For the desk4 tasks the new pages go into new sheets together with the six old ones
   (dev27, claude_code, zcode) under new random letters, and all eight are scored again.
2. Scripted checks: kanban 21, sales 18 as before; sheet 22, golf 8, bikes 4 new. sheet and golf were tried on a correct page (all pass) and a broken one
   (the broken parts fail). The bikes checks are only a rough guide.
3. Thinking before the first action, run time, errors. A run without a page or at the limit scores 0; a run lost to the lane is void and repeated.

Rule (desk4 tasks)
- FIXED: dev29's mean picture score is at least 1.0 above dev27's, and its checks are not lower than dev27's 68/78.
- LEVEL WITH RIVALS: within 1.0 of the better rival, or above, on at least 3 of 4 tasks, and at least 74/78 checks (ZCode's number).
- Otherwise: NOT PROVEN, and the default goes back up for discussion.
New tasks: no rule, only the level: mean picture score and share of checks.
Limits known before: 2 pages per cell; the old arms ran a night earlier; Claude has seen the old pages once.

## Result (2026-12-24, run 51406714225, 16 of 16 finished, no lane failures, $0)
**NOT PROVEN by the rule above.** Pages look clearly better, but they do not work better, and they take 3x longer.

| desk4 tasks | picture | by rule (limit = 0) | checks | mean time |
|---|---|---|---|---|
| KaroX dev29 (`high`) | 6.91 | 6.91 | 67/78 | 1365 s |
| KaroX dev27 (no level) | 5.50 | 5.50 | 68/78 | 417 s |
| Claude Code | 6.69 | 6.69 | 78/78 | 892 s |
| ZCode | 7.53 | 6.66 | 74/78 | 1393 s |

- FIXED: picture +1.41 (needed +1.0), checks 67 against 68: fails by one check.
- LEVEL WITH RIVALS: picture within 1.0 of the better rival on 3 of 4 tasks (lighthouse 6.88/6.75, clock 7.00/7.50, kanban 8.12/7.38; by page 7.62), not on sales (5.62/8.25);
  checks 67 where 74 were needed: fails.
- New tasks: picture tram 5.25, sheet 6.88, golf 7.75, bikes 7.88 (mean 6.94); checks sheet 40/44, golf 16/16, bikes 8/8; mean 1249 s.
- Wrong behaviour: kanban-3 cards no longer open after a drag; kanban-4 drop lands in the wrong place; sales-3 no "empty" message for dates outside the data;
  sales-4 adds refunds instead of subtracting (as dev27 sales-1 and karoxmax sales-1: 3 of 6 KaroX dashboards, 0 of 4 of the rivals) and its category bars
  are not drawn (no check covers that; KaroX took screenshots of it and did not notice); sheet-2 Escape saves the edit.
Limits: 2 pages per cell. Claude's scores were not blind for four pages it recognised (kanban D and E, sales A and F); Neon's alone say the same
(6.88 against 5.19). No rival ran the new tasks. Scores per page: `data/desk5_scores.json`.
