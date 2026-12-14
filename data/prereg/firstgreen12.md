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
