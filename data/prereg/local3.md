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

## Result (2027-01-01; run 53076293948, all 60 trials valid, none repeated)

| agent | solved of 20 | over the limit | mean s | median s |
|---|---:|---:|---:|---:|
| KaroX dev10 | 15 | 5 | 909 | 606 |
| KaroX dev1 | 16 | 4 | 804 | 608 |
| pi 1.12.0 | 16 | 4 | 609 | 311 |

**The repairs did not make KaroX faster:** dev10 / dev1 = 1.11 [0.90, 1.47] on the 15 tasks both
solved within the limit. Solved: level. The window is right now (32,768 in all 20 trials of dev10;
dev1 had 16,384 in 8 of 20), but the times of single trials differ so much from one attempt to the
next (275 and 1,432 s for secret-handshake) that one attempt cannot show a small gain either way.

**pi is 2.2 times as fast** (KaroX / pi 2.18 [1.88, 2.55], 15 tasks). Two causes, seen in recorded
requests: the model is unloaded before every trial and KaroX's first request is 3,664 tokens of this
model against 1,593, about 100 s on the slower machines; and with KaroX the model writes more (914
tokens against 617 in one task), because KaroX has it check its work.
