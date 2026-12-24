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
