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
