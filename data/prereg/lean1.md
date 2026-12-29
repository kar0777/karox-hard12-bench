# Pre-registration: lean1 - the short text on checking, on single tasks in existing projects (GLM, free lane; written 2026-12-29, 06:30, before any trial)

**Why.** evo3 so far (three of four pairs, conversations): `lean` writes 0.75 of the output of `kh` at no fewer passing checks. Conversations start in an
empty folder; most work happens in projects that have tests, and there tests bought patch quality before (rt1). This run asks whether `lean` saves
there too and whether it loses solves. It starts only if `lean` meets the rule of evo3 (output <= 0.85, time <= 0.90, at most 5 cases more failing).
**Arms.** karox6 = 6.0.0b11.dev11 (the product as it is), karox6b = dev12 (the same with the text of evo3's `lean`). Separate jobs, chunk 2, order alternating, parallel 1.
**Lane.** FreeInference GLM-5.3-Flash, $0. The lane's profile sent effort `max`; the product sends `high` for this model, so the profile is now `high` (v2), for both arms.
**Tasks.** The 25 FAIR ids of pools 5, 6, 7 that duel48h did not use: 141,159,168,180,186,189,200,203,210,212,219,233,252,254,260,264,271,273,276,282,299,302,305,307,318. One attempt.
Nothing about them was looked at for the text of `lean`.
**Read once, when all trials are in** (an earlier look is said to be one and decides nothing): output tokens lean/kh (geometric mean over pairs in which both trials are valid), solves, agent time,
calls; share of solved patches that contain a regression test. The lane's speed changes over the day: tokens decide, not seconds.
**Rule.**
- GO to a paid check on Haiku with a blind review of the patches (needs the user's yes): output <= 0.92 and solves lean - kh >= -2.
- DROPPED for single tasks: output >= 1.00 or solves <= -4. Then the text could at most be used in conversations that start without tests, and that would need its own proof.
- Between: said as it is, nothing is changed.
25 pairs on one model cannot show a small loss of solves (noise of about 4 per 85 tasks between equal builds): this run saves money, it does not prove.

## Changed before any trial (2026-12-29, morning; the user: a new version goes out only when it is proven really better; free FreeInference models only)
The question is now the version, not the text alone. **Arms:** karox6 = 6.0.0b10 (released), karox6b = the candidate: all local commits plus the short text (`lean2` if it meets evo4's rule, else `lean` if it
meets evo3's; if neither does, this run does not start). Its wheel name is written here before the start. Tasks, lane, order and measures stay. No Haiku run is needed for the release any more.
**"Proven better" = all three:**
1. Single tasks (this run, 25 pairs): the upper end of the 95% bootstrap interval (10,000 draws over pairs, seed 12) of output tokens candidate/b10 is below 1, and solves candidate - b10 >= -1.
   At -2 or -3 the run is extended once by 25 further FAIR tasks and the rule for solves on all 50 is >= -2. At -4 or worse: not better.
2. Conversations (evo5: b10 against the candidate on four EvoCode-Bench tasks nobody looked at, its own prereg): output at most 0.90 together, and no more than 3 requirements more missed or broken.
3. No new fault: the full test suite passes, no trial of the candidate ends on an error of KaroX.
If one fails, nothing is pushed and the user is told which.

## The candidate, and a deviation said openly (2026-12-29, 10:45, before any trial)
By the text above this run should not start: evo3 ended "between" (output 0.935, bar 0.85) and `lean2` missed evo4's bar by 1% (0.859). It starts all the same. Those bars were there to save lane time, measured on tasks already
seen; what guards the release are the three conditions above, on tasks nobody looked at, and they stay as they are. The reasons to go on: `lean` 21 of 31 rounds whole against 13, `lean2` 15 of 15 against 10.
**Candidate = 6.0.0b11.dev14** (karox6b): all local commits, the repair of the run that ended at 200k tokens, and a shorter form of `lean2`'s text (KaroX keeps its prompt near 600 words):
"Add a small regression test that fails without your change, beside that code's tests, with a distinctive name that cannot collide. Without a test suite, keep one small test file." and
"Check each thing once, as cheaply as shows a fault; do not rework what passed. Leave temporary scripts only in the temp directory, for reuse."
This wording was itself never run before. karox6 = 6.0.0b10 as released.
Started 10:44 as run 52493815136. A look at the first job (10:52, b10 only, tasks 141 and 159) to see that the lane, the version and the effort are right also showed its two rewards (0 and 0); nothing was changed after it.
Condition 3, first half: the full test suite of the candidate's commit (KaroX eebe095) ran, see the result section.
**What counts as valid (written 13:50, 7 of 26 parts done; seen so far: the two rewards above, and that the candidate ran into the hour limit on 203 (vera), whose whole suite takes many minutes).** A trial that ends
at its time limit is a valid result: its reward, tokens and seconds count as they are. Invalid are only trials without a reward, without any answer of the model, or ended by the lane (429, 5xx, a refused key) or the runner.

## Result (run 52493815136, read 2026-12-29 19:31, 22 of 25 pairs): condition 1 is NOT met
From 18:31 local on GLM-5.3-Flash was not served by FreeInference (503 "No provider is currently available"): 305 lacks b10, 307 and 318 lack both arms. The look at 22 pairs was meant as an interim one; it settles the condition,
because three more pairs cannot bring the upper end below 1 (each would have to use a small fraction of b10's tokens). They are therefore not repeated. Script: `data/lean1_read.py`.
| candidate / b10, 22 pairs | geometric mean | 95% interval |
|---|---|---|
| output tokens | 1.06 | 0.87 to 1.31 |
| seconds | 0.89 | 0.67 to 1.18 |
| calls | 0.98 | 0.80 to 1.20 |
Solves: b10 10, candidate 11 of 22 (the guard is met). The product of one pair swings between 0.4 and 3.6 with either build: 25 pairs of one attempt cannot see a gain below about 20%.
**So the candidate is as good as b10 on single tasks, not better, and nothing is released.** The saving of the short text shows only where a project is built up over many requests.
evo5 runs all the same: it tells whether the gain in conversations is real on unseen tasks. Its result does not change the verdict on condition 1; whether a gain in conversations alone is worth a release is the user's decision.
