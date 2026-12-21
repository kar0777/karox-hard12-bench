# Pre-registration: fc1 — does the model use `final_check`? (GLM, free lane; written 2026-12-21 before the runs)

**Why.** verify2: final_check gives the same verdicts as the serial runs (27/27) and, used in every trial, would cut recorded
KaroX time to x0.73. That needs the model to call it, and not to repeat its runs by hand. Unknown so far.
**Lane.** FreeInference GLM-5.3-Flash, $0, one request at a time: one arm per job, parallel 1.

**Stage 1 (smoke, run fc1s).** Wheel 6.0.0b8.dev11 with `--final-check`, tasks 495,501,587,608,748,820. Looks only at use:
share of trials that called final_check, its verdicts and errors, and pytest runs and stashes after the last source edit.
Stage 2 starts if final_check was called in >= 4 of the valid trials (of 6) and no call ended in a tool error caused by KaroX.
Otherwise the wording changes and stage 1 repeats on the same tasks (they never count for stage 2).

**Stage 2 (A/B, run fc1g).** A = dev11 without flags (= shipped dev8 behaviour), B = dev11 `--final-check`; separate jobs, order
alternating per chunk; tasks 514,529,534,547,564,565,570,588,591,615,660,674,681,691,704,771,782,784,822,834,847,864,890,905 (seed 1224 from the FAIR ids of pools 10-13), 1 attempt.
Primary: seconds from the last source edit to the end, B/A geometric mean, and agent time B/A. Secondary: solves, peak memory, CPU, calls.
- GO to one confirming Haiku run if the after-edit ratio is <= 0.80, the agent-time point estimate is <= 0.95 and solves B-A >= -2.
- NO-GO if agent time B/A >= 1.05 or solves B-A <= -4. Otherwise: no Haiku run, look at the trials first.
GLM decides nothing about adoption; it only decides whether money is spent.
