# Pre-registration: fint3 — is a review of one packed file enough? (written 2027-01-01, before any review, $0)

**Why.** fint1: a reviewer who walked through the project got 6 of 10 failed patches repaired, but cost as much as the strong model alone. fint2 (running; 30 of 39 seen when this was written): one doubt from the
task text and the patch, 0 of 11 repaired, 2 of 19 broken. Between them: the harness packs what a reader would open first (`scripts/pack_review.py`, no model: changed functions in full, what they call, who
calls them, where else the words of the change stand; median about 4,000 tokens) and the strong model answers in ONE request.
**Data.** The same 30 KaroX patches of duel48h as in fint1 (12 failed, 18 solved), numbered anew in random order. The packer was written without looking at outcomes; two packs were read for form only.
**Reviewer.** Claude Opus 5.6 as subagents of the author's session, five patches each, allowed to read only issue.md and pack.txt of its patches. Blind: no outcome, no hidden tests. Another reviewer than in
fint1 (Gemini Neon), so a difference to fint1 is not the packing alone.
**Repair.** As fint1: karox6 6.0.0b13, the wheel of fint1 and fint2, with GLM-5.3-Flash on FreeInference, one attempt, parallel 1, same text. Patches without a fault are not repaired.
**Measure.** R = failed patches solved afterwards, of 12; B = solved ones broken, of 18. G = 0.30 * R/12 - 0.70 * B/18.
**Rule, read once.** GO (build fint with this review) if G >= +0.05 and the review costs at most $0.15 a task at list prices (tokens of issue, pack and instructions, answer with thinking estimated at 4,000).
NO-GO if G <= 0. Between: open, no build on this evidence alone.
**Limits known before.** 30 patches, error of G about 0.06. A GO allows an optional mode and then a paid comparison of a real pair, which needs the user's yes.

Added 2027-01-01 after the reviews, before any repair: one reviewer wrote the verdicts of R07 and R08 under each other's number (the files named in the faults are in the other pack); they were swapped back.
What the reviewers opened was checked in their records: only issue.md and pack.txt. Faults in 9 of 12 failed and 6 of 18 solved patches (fint1's reviewer, who had the whole project: 10 and 9).
AUC of p_correct 0.81 (escal2 with the whole project 0.72, escal1 with the patch alone 0.66 and 0.72). Price of a review: 7,800 tokens in on average, so $0.11 (Opus 5.6) or $0.06 (Sonnet 5.6) with 4,000 tokens out.

## Result (run 53214028970, read 2027-01-02, $0): GO
R = 4 of 12 failed patches repaired (pypsa-2189, crosstl-4222, cyclopts-1031, sqlglot-8817; 9 of the 12 had findings), B = 0 of 18 good ones broken (6 had findings, all false or harmless). G = +0.10. Price of a
review $0.06 to $0.11, below $0.15. All 15 runs ended by themselves. Scored by `scripts/score_fint3.py`.
How sure: 4 of 12 is 10 to 65 % (95 %). The same four were repaired in fint2 by one sentence from the patch alone, so the packed code mainly saved good patches from harm (0 against 1) and sent 15 instead of 39 back;
it did not repair more kinds of faults. fint1 (reviewer with the whole project open) repaired 6 of 10.
What it is worth: 18 -> 22 of 30 at a price of about $0.024 (Haiku) + $0.06 to $0.11 (review) + up to $0.04 (repair, half of the tasks). Against Sonnet 5.6 alone ($0.49 on other tasks) that is not compared here; a
real pair has to be measured, which costs money.
