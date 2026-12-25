# ease1: can KaroX repair from a list with less thinking? (2026-12-24, written before the run, starts after desk9)
Why: in desk7 KaroX's time was nearly all model output, and most of that is thinking: 400 thousand characters per page against 216 thousand in Claude Code. 83 thousand of
them come after the fresh read, when the work is a list of claims to check and repair, and KaroX still asks for the level `high` it needs to plan a page. In the first desk9 run
that part took 1106 of 2503 s. GLM-5.3 knows low, high and max only.

Test: the 8 repairs of look8 again (same pages, same claims, same dev34 wheel, one attempt), now with `--effort low`. Pairs with the look8 runs at `high`. $0.

Measured: A. seconds and characters of thinking per repair. B. checks on the page after (invoice, gantt, solitaire; 118). C. looks 0-10 by Gemini Neon, blind, twice: the
page before, after `high` and after `low` in one set per task.

Rule
- GO (KaroX asks for one level less in the repair only, then a duel): time in sum at most 0.6 of `high`, checks at most 1 fewer than after `high`, looks at most 0.3 lower on
  average than after `high` and still at least 0.3 above the page before.
- Otherwise the repair keeps its level.
Limits known before: one attempt per page, and the repairs at `high` differ widely among themselves (96-2177 s), so one page can carry the sum; reported with and without the
longest pair. The repairs were made by a new session, inside KaroX the same session goes on with its long history.
Added 2026-12-25 before the start: desk9 is done and confirms the cause (292 s read and look, 509 s repair, 102 s after it, of 1964 s; the page itself 1060 s).

## Result (2026-12-25, run 51697189754, 7 of 8 jobs, $0): NO-GO, stopped early
The seven repairs took 4699 s at `low` against 3896 s at `high`. All eight at `high` took 6073 s, so the limit of 0.6 (3644 s) was already passed; the last job was cancelled
and the looks were not judged.
| page | high s | low s | thinking, thousand characters |
|---|---|---|---|
| invoice 1 | 235 | 392 | 46 -> 33 |
| invoice 2 | 635 | 116 | 144 -> 17 |
| gantt 1 | 224 | 127 | 82 -> 29 |
| gantt 2 | 96 | 103 | 20 -> 9 |
| solitaire 1 | 1525 | 1787 | 545 -> 309 |
| solitaire 2 | 527 | 499 | 190 -> 50 |
| snowglobe 1 | 654 | 1675 | 138 -> 51 |

- Checks of the six checked pages: 117 and 117.
- Thinking fell to less than half, the time did not: at `low` the model takes more and smaller steps (solitaire 1: 444 instead of 107) and runs more and longer checks.
- The level of thinking stays as it is. What is left: KaroX tests a page twice, first by itself (671 s in desk9), then again after the read and look (509 s).
