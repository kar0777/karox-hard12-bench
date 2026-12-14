# Pre-registration: does KaroX's work after its first green test buy solves? (model-less, $0)

Written 2026-12-14 before the grading run. Input: the 36 KaroX 6.0.0b7 trials of run 49013585062 (29 solved).

**Method.** `scripts/prefix_grade.py` replays each trial's recorded writes on a fresh image, keeps every distinct source state, and grades each with the hidden tests. Only faithful trials count (the replay ends in the trial's own final source diff).

**First green** = the first step, at or after the first source edit, in which a test command reports passed tests and no failed ones or errors.

**Read-out** on faithful trials that have a first green: solved at first green vs at the end; trials gained and lost by the later work; share of agent time after first green.

**Decision.**
- Later work gains at most 1 net solve: an early-stop mechanism is worth building and testing on held-out tasks.
- It gains 3 or more: early stop is dropped; the target is cheaper checks, not fewer.
- 2: undecided; look at what the later work found.

These tasks have been analysed already. Nothing is adopted from this run alone.

## Result 2026-12-14 (run 49236154688)

All 36 replays faithful, all 36 final rewards reproduced. 34 trials have a first green: 28 solved at it, 28 at the end; later work gained 0 and lost 0, and took 65% of the time. By the rule above, early stop is worth building and testing.

## Addendum 2026-12-14, before the second grading run: a check on other tasks and another model

Zero of 34 still allows a true loss of about 8 to 9 points, and the V1 prompt ("verify less") lost 8.9 points on Haiku. So the same replay runs on pool11 (runs 46206179409, 46202965939, 46200839773, 46196339832 where they hold the p11b1-b4 trials): KaroX dev70, Claude Haiku 5.5, 2 attempts per task, tasks not in pool12. Same scripts, same definition of first green.

Read-out: net solves gained by work after first green, in points of trials with a first green, with a bootstrap over tasks (10,000, seed 12).
- Upper 95% bound <= 5 points: build the early-stop mechanism.
- Point estimate >= 5 points: drop it.
- Otherwise: undecided; look at which signals separate the trials that gained.

## Result of the pool11 check, 2026-12-14 (runs 49242597117, 49242622549, 49242648570, 49242675684)

106 trials; 6 unfaithful, 2 without a source change, 30 without a first green; 68 used (40 tasks). Solved at first green 43, at the end 43: 0 gained, 0 lost. Time after first green: 34%. The registered bootstrap gives [0, 0], which meets the rule but is degenerate with zero events and says nothing about the true bound. The exact binomial bound is the honest one: 0 of 74 tasks over both sets, upper 95% limit 4.0% one-sided, 4.9% two-sided. Both meet the 5-point rule: build the early-stop mechanism and test it live. Limits: hidden tests do not see completeness or code quality, and a live agent told to stop may behave differently from a truncated trace.
