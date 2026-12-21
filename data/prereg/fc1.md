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

## Stage 1 result (run fc1s, 50903957597, 2026-12-21)
final_check called in 6 of 6 trials, no tool error caused by KaroX: PASS (bar: 4). Solves 4/6. But 4 of 6 ran tests by hand after
a "passed", 2 of them the whole suite (225-350 s after a check of 4-7 s). A wrong path in related_tests ended three calls.

## Replay: does the last line of the result stop the extra runs? (written before it ran; $0, FreeInference)
From each of the 6 sessions, the history up to the last final_check result, continued with GLM for up to 8 steps; commands other than
tests get a stub (the trial's own diff, "All checks passed!", or no output). A = the result as it was. B = plus one sentence: the
change is verified, the whole suite is CI's job, no more tests unless the code is edited or the user asked. 4 samples per case and arm.
Primary: share of continuations that run tests again before the final answer. ADOPT B if it falls by >= 40% of A's share and the
share of whole-suite runs does not rise; otherwise keep A.

### Replay result (2026-12-22, 24 continuations per arm, $0)
Tests run again: A 7/24, B 3/24 (-57%); whole-suite runs A 4, B 1. Rule met: B ADOPTED, shipped in dev16 (only on a plain `passed` where a new
test fails or cannot run on the original code and other tests passed too). Honest limits: Fisher p = 0.29, 6 sessions, one model;
14 of 24 in each arm were still reading or linting at the 8-step cap.
Classifier corrections, made before the final count: (1) `grep ... pytest` was counted as a test run; (2) commands were split inside quotes and
`tox.ini` was taken for tox, which had cut three A continuations short: those three were run again (2 of 3 then ran tests).

## Stage 2 amendment (2026-12-22 00:56, before its start)
Wheel dev16 in both arms (A no flags, B `--final-check`) instead of dev11: later fixes and the adopted sentence. Tasks, measures and
GO / NO-GO rule unchanged. Chunks of 2 tasks, one arm per job, order alternating, parallel 1, FreeInference. About 10 hours, so it ends after
the night: interim numbers may be reported as interim, but nothing is decided or changed before all 48 trials are in.
