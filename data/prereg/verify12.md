# verify12: final_check that ends after two minutes, on recorded changes and planted breaks ($0, no model)

Written 2026-12-27 before the run. Builds: KaroX 6.0.0b10 (released) and 6.0.0b11.dev1 (`finalcheck` 330b8a5: related tests end after 120 s
once every new test has run, whole directories start near the change).

**Cases:** the slowest passed `final_check` call of each task, recorded in fc1s/fc1g/duel48h sessions, with its own arguments and the agent's final
patch: all 21 tasks where it took 40 s or longer, and 16 drawn (seed 12) from the faster ones. Both builds in fresh containers of the task's image,
order alternating.

**Part 1, the same change:** wall time and verdict of both builds.
**Part 2, planted breaks:** up to 4 per task, in functions the patch changed (else elsewhere in the changed files), kept only when the recorded new
tests do not notice them. A break counts when b10's run says FAILED. Caught = b11 says FAILED as well.

**Rule, fixed now.** GO when all hold:
1. Part 1: no task passes with b10 and fails with b11 (a disagreement is run again by hand; flaky tests are named).
2. Part 1: total wall time of the 21 slow tasks at most 0.75 of b10; the 16 fast tasks at most 1.05.
3. Part 2: of the breaks b10 finds, b11 finds at least 95%, and at least 90% on the tasks where b11 ended early.
Fewer than 15 counted breaks on tasks that ended early: part 2 is reported, not decided.

**What it cannot show:** what a model does with the shorter answer (separate live run on the free GLM lane), and planted breaks are not real ones.
