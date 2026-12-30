# Pre-registration: start1 - does KaroX's head start shorten the search? (written 2026-12-30, before any run)

**What.** `--head-start` (KaroX dev32): with the first message of a session KaroX names the 8 source files that match the words of the task best, with the lines of definitions the task names, and the tools
of the project that are not installed. No model is asked. Offline on 80 held-out tasks: a file of the real solution is among the first five in 84 %, all of them in 66 %; 0.13 s.
**Arms.** `a_plain` = dev32 without the option, `b_start` = with it. The same wheel, effort high, GLM-5.3-Flash on FreeInference ($0), one after another, order alternating.
**Session.** Only up to the first change of a file (or the answer): that is the part the option can shorten, and it makes a pair cost a few minutes instead of an hour. In 66 Haiku sessions this part was 17 % of the price.
**Tasks.** The first 32 of the held-out half in its drawn order, at most two per repository (`start/plan.json`). A task whose image does not build is left out.
**Read when the run has ended.** Price of the part at Haiku's list prices and at GLM's (new input, cached input, output), steps, seconds; whether the first changed file belongs to the real solution (or its tests).
**Rule.** Useful: price `b_start` / `a_plain` summed over all pairs at most 0.80 and lower in at least 60 % of the pairs, and the first change is in a right file at most 2 times less often. Otherwise the option is not worked on further.
Useful does not mean released: 20 % of 17 % is 3 to 4 % of a whole task. For a release the package (head start, memory, no repeated text) has to pass a run of whole tasks: price at least 10 % lower, no fewer solved.

**Result (2026-12-30): NOT useful, by the rule.** 31 of 32 pairs (sqlfluff-7557: the plain arm reached 1200 s and was left out). Price 1.08 (needed <= 0.80), lower in 13 of 31 (needed 19); geometric mean 1.00 [0.85, 1.17].
Steps 1.01, output 0.98, seconds 0.95. First change in a right file: 27 plain, 28 with the note.
The note arrived in all 31 and named a right file in 27; the call that first names a right file came first instead of third (median). The model finds the file quickly by itself; the price of this part is
understanding the code, and the note does not shorten that. The file search and the list of missing tools leave KaroX (tag `head-start-tried`). The list of earlier sessions was not in this wheel and is not judged here.
