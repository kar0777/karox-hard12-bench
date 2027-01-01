# Pre-registration: fint1 — does a cheap model repair what a strong reviewer names, without breaking good work? (written 2027-01-01 before any trial, $0)

**Why.** An optional mode of KaroX (working name "fint"): a cheap model writes the code, a strong one reads the finished change once and names faults, the cheap one repairs. escal2 showed that
the strong model names the real fault in 8 of 12 failed Haiku patches, and faults in 9 of 18 good ones. Open is what the repair does with both.
**Data.** The 19 of the 30 reviewed duel48h patches with at least one finding: 10 failed, 9 solved. The patch lies uncommitted in the working tree, the findings (Gemini Neon, recorded 2026-12-28)
follow the task text with the remark that the reviewer can be wrong. The other 11 need no repair: 2 failed and 9 solved stay as they are.
**Arm.** karox6 6.0.0b13 with GLM-5.3-Flash on FreeInference, one attempt, parallel 1. It is the free cheap model; the patches are Haiku's, so this stands for "a cheap model", not for Haiku itself.
**Check without a model first.** Each task is built and graded as it is: the reward must be the recorded one. A task where it is not is left out.
**Measure.** R = failed patches solved afterwards, of all 12 reviewed failures; B = solved patches broken, of all 18 reviewed good ones. In the whole of duel48h 20 of 66 failed, so the expected
gain in solved tasks is G = 0.30 * R/12 - 0.70 * B/18.
**Rule, read once.** GO (build the mode, then a trial of the whole with a real pair of models) if G >= +0.05. NO-GO for the review form if G <= 0. Between: no build on this evidence alone.
**Limits known before.** 30 patches, one attempt: G has an error of about 0.06. No arm without findings: a second look without them failed here in every form (D-032), so a gain is put down to the findings.

Added 2027-01-01 before any trial: 18 of 19 are graded as recorded without a model; sqllineage-863 did not build, because the build itself changes package-lock.json, which is now left out of the patch.

## Result (2027-01-01, run 53126114099)
19 of 19 trials ended normally. R = 6 (of the 10 failed patches with findings; 12 reviewed), B = 0 (of 9; 18 reviewed). G = 0.30 * 6/12 - 0.70 * 0/18 = **+0.15 -> GO** by the rule.
Not repaired: python-markdown-1648, qwenpaw-8512, conan-20510, moto-10409. The repair was done by another model than the patch, so whether the findings are needed is open: fint1c decides before anything is built.
