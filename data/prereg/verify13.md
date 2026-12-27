# verify13: the same question for dev2, new breaks ($0, no model)

Written 2026-12-27 before the run. Builds 6.0.0b10 and 6.0.0b11.dev2 (`finalcheck` 04cf161). Cases: the 8 tasks of verify12 where b11 ended early, and 14 others
with related_tests widened to their whole test directory (as models do), timeout 1500 s for both builds. Breaks: seed 13 instead of 12, up to 6 per task.
b10 runs twice on the unbroken change. A break counts when b10 says FAILED and its main run shows a failing test that neither unbroken b10 run showed, or a
stop at the time limit that they did not have.

**Rule, fixed now.** GO when all hold: (1) no task where both unbroken b10 runs pass and b11 fails; (2) wall time of the unbroken runs on tasks where b11
ended early at most 0.75 of b10 (mean of two); (3) b11 says FAILED on at least 95% of all counted breaks and at least 90% where it ended early.
Every miss is named with its test. A second NO-GO on (3) is taken as it is: then the limit goes to 240 s or the feature stays out, no third set of breaks.
