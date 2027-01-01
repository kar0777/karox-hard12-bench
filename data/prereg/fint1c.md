# Pre-registration: fint1c — does the repair need the strong reviewer's findings? (written 2027-01-01, before any trial of it, $0)

**Why.** fint1 had no arm without findings. With 16 of its 19 tasks done, 5 of 8 failed patches were solved and 0 of 8 good ones broken (known when this was written), so its GO is certain.
But the repair was done by another model (GLM) than the patch (Haiku): a second look by GLM alone might have solved them too. Then a strong reviewer would be money for nothing.
**Arm.** The 10 failed patches of fint1 again, everything the same (karox6 6.0.0b13, GLM-5.3-Flash on FreeInference, one attempt, parallel 1), only the findings are replaced by "Nobody has reviewed it yet".
**Measure.** D = solved with findings (fint1) minus solved without (fint1c), of the same 10.
**Rule, read once.** D >= 3: the findings do the work, build the mode with a strong reviewer. D <= 1: they do not; no strong reviewer, look at the second look by another cheap model instead. D = 2: open; repeat both arms once more on the 10.
**Limits known before.** One attempt each, 10 tasks. Whether a second look breaks good patches is not measured here.

## Result (2027-01-01, run 53149304071)
10 of 10 trials ended normally. Solved without findings: **0 of 10**; with findings (fint1): 6 of 10. D = 6 -> **the findings do the work; build the mode with a strong reviewer.**
Checked: same wheel, model, lane and patches; the reviewer had the task text, the base project and the patch, no hidden tests. Of 10 second looks without findings 7 changed nothing by `edit`.
Repair work over the 10 tasks: 385 requests, 259k output tokens with findings; 231 and 124k without.
