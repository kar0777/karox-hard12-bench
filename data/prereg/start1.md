# Pre-registration: start1 - does KaroX's head start shorten the search? (written 2026-12-30, before any run)

**What.** `--head-start` (KaroX dev32): with the first message of a session KaroX names the 8 source files that match the words of the task best, with the lines of definitions the task names, and the tools
of the project that are not installed. No model is asked. Offline on 80 held-out tasks: a file of the real solution is among the first five in 84 %, all of them in 66 %; 0.13 s.
**Arms.** `a_plain` = dev32 without the option, `b_start` = with it. The same wheel, effort high, GLM-5.3-Flash on FreeInference ($0), one after another, order alternating.
**Session.** Only up to the first change of a file (or the answer): that is the part the option can shorten, and it makes a pair cost a few minutes instead of an hour. In 66 Haiku sessions this part was 17 % of the price.
**Tasks.** The first 32 of the held-out half in its drawn order, at most two per repository (`start/plan.json`). A task whose image does not build is left out.
**Read when the run has ended.** Price of the part at Haiku's list prices and at GLM's (new input, cached input, output), steps, seconds; whether the first changed file belongs to the real solution (or its tests).
**Rule.** Useful: price `b_start` / `a_plain` summed over all pairs at most 0.80 and lower in at least 60 % of the pairs, and the first change is in a right file at most 2 times less often. Otherwise the option is not worked on further.
Useful does not mean released: 20 % of 17 % is 3 to 4 % of a whole task. For a release the package (head start, memory, no repeated text) has to pass a run of whole tasks: price at least 10 % lower, no fewer solved.
