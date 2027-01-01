# Pre-registration: fint2 — is a cheap review enough? (written 2027-01-01, before any trial of it, $0)

**Why.** fint1/fint1c: with a strong reviewer's findings 6 of 10 failed patches were repaired, without them 0 of 10. But that reviewer walked through the whole project. At the prices of Sonnet 5.6 its
tokens cost about $0.48 a task, as much as Sonnet solving a task alone ($0.49, other tasks). The review of escal1 saw the task text and the patch only: about $0.08.
Known before writing this: on the 10 patches of fint1 it names, by my reading, the fault in 5 of the 6 that were repaired (not in pypsa-2189).
**Data.** The KaroX patches of duel48h: all 20 failed and 20 random solved ones (seed 1). Gemini Neon's doubt of the first pass of escal1, one sentence, for every patch, also where it was nearly sure that nothing is wrong.
**Arm.** karox6 6.0.0b13 with GLM-5.3-Flash on FreeInference, one attempt, parallel 1, text as in fint1 apart from how the reviewer worked.
**Check without a model first.** Each task is graded as it is: the reward must be the recorded one; a task where it is not is left out.
**Measure.** R = failed patches solved afterwards (of 20), B = solved ones broken (of 20), G = 0.30 * R/20 - 0.70 * B/20.
**Rule, read once.** GO (build fint with this review: one request, no walk through the project) if G >= +0.05. NO-GO if G <= 0. Between: open, no build on this evidence alone.
**Second number, no rule.** The same with the repair only where p_correct is below 80.
**Limits known before.** The repair model is not the one that wrote the patch; its error on 40 patches is about 0.05. Prices are computed from tokens of another model, a real pair has to be measured before anything is recommended.

Added 2027-01-01 before any trial: 39 of 40 are graded as recorded without a model. hermes-webui-8417 (recorded failed) now passes as it is and is left out: R is of 19.

## Result (run 53160246503, read 2027-01-02, $0): OPEN
R = 5 of 19 failed patches repaired (pypsa-2189, sqllineage-863, crosstl-4222, cyclopts-1031, sqlglot-8817), B = 1 of 20 good ones broken (nicegui-6372). G = +0.044, below the +0.05 for GO, above 0: no build on this alone.
Repair only where p_correct is below 80: R 4, B 1, G +0.028. Scored by `scripts/score_fint2.py`.
Deviations: sqlglot-8817 had no result at first (the machine, no trial was made) and was run once more; that one was repaired, without it G was +0.028. sqlfluff-8615 ran into the hour (the model waited three
times for a silent test run of its own detector) and counts as not repaired. An interim count (R 0 of 11, B 2) was wrong: it matched tasks by shortened names and mixed up two of the same project.
Beside fint1 (findings of a reviewer who had the project open: 6 of 10, 0 of 9 broken): one doubt from the patch alone repairs about half as often.
