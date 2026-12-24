# look8: do claims from pictures of the finished page make it better? (2026-12-24, written before the run)

Why: in desk7 KaroX was level with Claude Code on checks and 1.6 lower on looks. Most of what the judges named can be seen in a picture (an icon 406 px wide, empty totals,
clipped texts), and KaroX never looked. Free probe D:/desk8: glm-5.3-flash with the task and three pictures named the icon, the empty totals and the clipped selects,
in 11-131 s per page; it also invented wrong pip counts on cards. Second wording (used here): at most 6, no counting, no pixels.

Test: the 8 finished KaroX pages of desk7, each with its claims, go once to KaroX dev34 (glm-5.3-flash, free lane, one attempt) to check and repair: tasks fix-*.
Before anything is built into KaroX.

Measured
A. Looks 0-10 by Gemini Neon, blind, the page before and after among the four sheets of its task, twice with the letters mixed anew. The Claude judge knows the old pages and is not used.
B. The scripted checks of desk7 on the page before and after (invoice, gantt, solitaire; 118).
C. Time per repair.

Rule
- HELPS: mean gain in looks at least +0.7 over the 8 pages, at least 5 pages not worse, and the checks lose at most 1. Then it is built in and goes into a duel on new tasks.
- Otherwise it is dropped or changed first; no duel.
Limits known before: the second wording was made after seeing the claims of the first on these pages; no arm "one more pass without claims", so a gain says that the pass
with claims helps, not how much of it is due to the pictures.

## Result (2026-12-24, run 51613026344, 8 of 8 jobs, $0)
| page | looks before | looks after | seconds |
|---|---|---|---|
| invoice 1 | 4.5 | 8.5 | 235 |
| invoice 2 | 7.5 | 8.5 | 635 |
| gantt 1 | 7.75 | 5.5 | 224 |
| gantt 2 | 7.75 | 7 | 96 |
| solitaire 1 | 6.75 | 8.25 | 1525 |
| solitaire 2 | 5.5 | 8 | 527 |
| snowglobe 1 | 8 | 8.25 | 654 |
| snowglobe 2 | 3.75 | 4.25 | 2177 |

- HELPS by the rule: mean gain +0.84 (needed +0.7), 6 of 8 pages not worse (needed 5), checks 117 before and after.
- The gain leans on one page: without invoice 1 it is +0.39.
- Both timelines came out worse, and the repair did it: link lines left behind, columns without dates.
- One solitaire page passed 16 of 17 while the PC was loaded, then 17 of 17 three times; counted as 17.
- Built in after this as `--fresh-look` (dev35). dev36 looks once more after the repair and compares the pictures before and after; on the two damaged timelines
  this names both real damages. Tried in a new duel: desk9.md.
