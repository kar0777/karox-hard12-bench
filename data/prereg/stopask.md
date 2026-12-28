# Pre-registration: stopask, "what would you have asked?" at the end of a run (2026-12-28, before any answer)

**Why.** Wang and Akella (UT Austin, 2026-12-01) hold the first attempt to finish and make the agent go back to the decisions it would have asked the user about: Opus 5.5 14 -> 22 of 27,
Sonnet 5.5 15 -> 18, Haiku 5.5 15 -> 15; six of the nine tasks shaped the text, so the gain is not proven. KaroX never tried it: re-reading the task, checklists and separate reviewers lost earlier.
**Data.** The 20 failed KaroX trials of duel48h (Haiku 5.5) and 20 of the 26 solved ones drawn for escal2 (seed 1229). The recorded conversation, then one message (scripts/stopask.py), one answer, no tools.
**Model.** The same one, Haiku 5.5 through OpenRouter, default effort. Expected cost below $0.30, stop at $0.60. The thinking of the recorded run cannot be replayed (other account).
**Count.** Failed: the answer wants a change that touches the fault behind the failing hidden tests (read against the eval logs). Solved: it wants a change of behaviour at all.
**Rule.** GO (build it, off by default, and measure on whole tasks) if at least 6 of 20 failed are named and at most 6 of 20 solved get a change of behaviour. NO-GO below 4 of 20.
Between: only a try with a stronger model decides. No second wording on these records.
