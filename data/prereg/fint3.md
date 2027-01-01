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
