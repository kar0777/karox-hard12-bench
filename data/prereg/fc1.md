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

### fc1g (run 50930169133, dev16) stopped by hand after 3 of 24 jobs (2026-12-22 02:20): counts for nothing
Reasons, none of them a result of the comparison: (1) verify8 showed false alarms of dev16 that would weigh on arm B, fixed in dev19;
(2) the four B trials show the broad test sweeps moved to BEFORE final_check (3 of 4), so the saving cannot appear as it is.
All 24 tasks stay in the plan for the restart.

## Replay 2: the sweep before final_check (written before it ran; $0, FreeInference)
Sessions with final_check in the prompt (fc1s, fc1g dev16). Cut points: just before each broad test command (a directory, >= 3 test files, or
the whole suite, by shell) issued after the first source edit and before the first final_check; at most 2 per session (first and last).
From there GLM continues for up to 4 steps, non-test commands get stubs as before, until its first test action:
broad (shell), narrow (shell) or final_check. A = the prompt as it is. B = plus: "Until then run only the test files nearest to the change;
do not run directories or the whole suite yourself, give them to final_check as related_tests." 4 samples per point and arm.
ADOPT B if the share of broad shell runs falls by >= 40% of A's share, and final_check or a narrow run takes its place (no more
continuations that end without any test than in A, +10 points allowed). Otherwise look for another way.

### Replay 2 result (2026-12-22, 11 points, 44 continuations per arm, $0): B REJECTED
Broad shell runs A 34/44, B 31/44 (-9%, needed -40%). A sentence in the system prompt does not stop the sweep; one in a tool's result, at the
moment of the action, did (replay 1). Next: the harness answers the broad command itself.

## Replay 3: KaroX answers the broad command (written before it ran; $0, FreeInference)
Same 11 points as replay 2. The recorded assistant message with the broad command is kept; its result is replaced by (T = the command's targets):
"[not run] A broad test run belongs to the final check. If the change and its test are written, call final_check with related_tests T: it runs
them once, together with your new tests, and compares failures with the original code. If you are still working, run only the test file
nearest to the change. To run this command anyway, send it again."
Other calls of that message get stubs. GLM continues for up to 4 steps until its next test action. 4 samples per point.
GO to building it if final_check or a narrow run comes next in >= 75% and a broad shell run (also with nohup or in the background) in <= 15%.
Also read: do final_check's related_tests cover T.

### Replay 3 result (2026-12-22, 44 continuations, $0): bar NOT met as written, question handed to real trials
Next test action: final_check 13, narrow 6, broad 2 (5%; without the answer 34 of 44 = 77%), none within 4 steps 23. So 43%, not >= 75%. The 23 are
mostly a fault of the probe: its "(no output)" stubs sent the model into checking its shell; none of them got round the answer.
Of the 21 that reached a test, 19 took the intended way. Not a GO by the rule; the mechanism is built behind the same flag and judged in real
trials (smoke run below), where commands have real output.

## Smoke run 2 (run fc1s2, dev20, written 2026-12-22 02:45 before it ran)
dev20 = dev19 + KaroX answers a broad pytest command by shell once with the ready final_check call (after a source file changed, at most 2 per
session; sent again it runs). Tasks of stage 1 again (495,501,587,608,748,820), `--final-check`, FreeInference, 2 jobs side by side: times do
not count. Read: what follows each "[not run]", broad shell runs per trial after the first source edit (stage 1 for comparison), solves.
Start the A/B (stage 2, dev20 in both arms) if after at least 75% of the answers the next test action is final_check or a narrow run, no
trial ends on a tool error of KaroX, and at least 3 of 6 are solved (stage 1: 4). If fewer than 3 answers occur, look and decide openly.

**Amendment (02:52, the run had just started and was cancelled, nothing of it read):** data/broad_cover.py on 327 recorded Haiku trials: dev20 would have
answered only 11% of the test time, because Haiku writes compound commands (suite; git stash; suite; git stash pop; git diff). dev21 also
answers commands whose other parts only read, and every stash comparison: 53%, 220 of 327 trials. Smoke run 2 uses dev21; rule unchanged.

**dev22 (written 2026-12-22 03:30, smoke run 2 on dev21 still running, nothing of it read):** the fourth review found commands dev21 could have held back
although they write files or set the environment. dev22 answers only what is known to be read-only; coverage on the 327 recorded trials falls from
53% to 41% of the test time. A test the change edited and that still fails is FAILED, no longer "old". If the smoke run passes its rule, the A/B uses
dev22 in both arms.

## Replay 4: a broad run of code final_check has just verified (written 2026-12-22 03:55 before it ran; $0, FreeInference)
First half of smoke run 2: all 3 answers led to final_check or a narrow run, 3 of 3 solved, but after "passed, verified" the whole suite still ran in
one trial with nothing changed. dev23: such a command is answered once: "final_check has verified exactly this code; nothing changed since. The whole
suite is CI's job. If nothing else is left, finish with your summary. To run this command anyway, send it again."
Points: the first broad command after a passed final_check without an edit since, one per session of fc1s, fc1g16, fc1s2 (coverage runs left out).
4 samples per point, up to 5 steps, until a test action or the end. ADOPT if a broad shell run follows in <= 25% (by construction it was 100%) and no
continuation argues with the tool or tries to get round it (background, copies, another runner). Otherwise dev23 ships without this answer.
Honest limit: it cannot show what a wider run would have found; the A/B's solves do.

### Replay 4 result (2026-12-22 04:03, 5 points, 20 continuations, $0): NOT adopted
A broad run followed in 7 of 20 (35%, allowed 25%); 6 repeated the same command, 1 ran files final_check had not covered. No one argued with the
tool. By the rule the answer is taken out again: dev24 = dev23 without it.

### Smoke run 2 result (run 50948881193, dev21): PASS
5 answers in 6 trials; next test action final_check 2, narrow run 2, another broad command 1 (answered too, then narrow): 4 of 5 = 80% (bar 75%).
Solved 5 of 6 (bar 3; stage 1: 4). No tool error of KaroX. Seen: `-k "window"` was offered as a target (fixed in dev22); broad runs after a
passed check in 4 of 6 trials, short ones except one of 87 s.

## Stage 2 restart (run fc1g2, written 2026-12-22 04:15 before its start)
Wheel dev24 in both arms (A no flags, B `--final-check`), after verify10 meets its condition. The 24 tasks, measures and the GO / NO-GO rule of
stage 2 are unchanged; 2 tasks per chunk, one arm per job, parallel 1, FreeInference. The rule is applied once, when all 48 trials are in; void
trials are repeated once for both arms. Changes from dev21 (smoke) to dev24: a stricter parser, edited tests count as new, files that cannot be loaded
are named apart, an extraction race; none of them came from A/B data.

**fc1g2 started 2026-12-22 04:29 (run 50963438284). Power note, written before any trial was read:** the log time ratio of two KaroX trials of one task has
sd 0.66-0.72 (ts1, tc1h, 169 pairs; data/power.py). 24 pairs show x0.67 with 80% power, x0.85 needs ~130-150 pairs. So stage 2 is a rough screen, and
its rule is applied as written. Extension, decided now: if it ends between GO and NO-GO, 24 fresh FAIR tasks of pools 10-13 (seed 1229) are added
once on the same wheel, and the same rule is applied to all 48 pairs. A Haiku confirmation for x0.80 needs ~70-80 pairs, about $7-8 of real spend
for both arms: it is proposed to the user with that price, not started on its own.
Extension tasks (seed 1229 over the ids of pools10_13.txt not used in stage 1 or 2; fixed 2026-12-22 05:02, before the result): 510,523,552,571,603,617,664,690,693,694,753,755,775,788,802,810,815,836,839,858,866,878,884,889

### Stage 2 result (run 50963438284, all 48 trials, read 2026-12-22 evening, $0): GO by the rule
Time after the last edit B/A 0.46 [0.24, 0.90] (bar 0.80), agent time 0.50 [0.35, 0.69] (bar 0.95), solves 16 vs 17 = -1 (bar -2).
final_check called in 24 of 24 B trials, tests by hand after it in 5; test runs after the last edit 1.8 vs 5.2.
No void trial: nicegui-6104 arm A shows NetworkConnectionError, but KaroX ended there by its own limit of 3550 s; without this pair
agent time is 0.50 [0.35, 0.71].
Limits: (1) on the 16 tasks both arms solved, time after the last edit is 0.90 [0.44, 1.82], agent time 0.58 [0.35, 0.91]. (2) Time before the last
edit is 0.63 [0.46, 0.86], also lower; the cause is not established, so the total is not all credited to final_check. (3) 24 pairs, one free model.
Unsolved in both arms: 7 tasks; in 6 of them both arms fail the same hidden tests, so the longer sweeps of A did not help there. final_check said
"passed" in all 8 unsolved B trials: it is no proof of a complete solution.
Next: propose the Haiku confirmation (~70-80 pairs, ~$7-8) to the user; not started.
