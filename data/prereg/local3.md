# local3: did the repairs of this night make KaroX faster on a small local model?

Written 2027-01-01 before any trial of local3. local1 had 19 of its 20 tasks finished.

**Question.** KaroX 6.0.0b13.dev10 against 6.0.0b13.dev1 (the build of local1), and pi 1.12.0
beside them, the fastest agent of local1. Model, machine, server setting, tasks, limit and the
way a trial is made are those of local1.md. The three run one after another on the same
machine, the order rotates with the task.

**What changed in KaroX:** `write` replaces an unread stub that git has; a mistyped path leads to the
only file of that name; the window is not halved on machines whose processor memory Ollama
reports as a graphics card.

**Counting.** Seconds of dev10 / dev1 on the tasks both solve within the limit: geometric mean
with a 95 % bootstrap interval. "Faster" only when the interval lies below 1. Solved of 20 for
all three. One attempt.

**What it cannot say.** The faults were found in the logs of these same tasks, so the gain is
measured where it was looked for. It is a check of the repairs, not a new comparison with pi.
