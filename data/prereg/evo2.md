# evo2: KaroX and Claude Code in long conversations (written before any Claude Code result)

Same model (glm-5.3-flash, free FreeInference lane), same containers, same messages, one conversation per task, one request at a time.
KaroX: arm `base` of evo1 (6.0.0b11.dev9, final_check on, default settings). Claude Code 2.1.358: own defaults, the lane's native Anthropic
endpoint, `claude -p --resume`, settings as in desktop/run.py. 1200 s per round for both.
Tasks: the four of evo1 (31 rounds); further tasks from evo/tasks.txt in their order with both arms while time allows (until 07:00).
Known before this file: KaroX passed 7 of 7 rounds on d10_w12.

Measured: whole rounds passed, mean case share, new requirements missed, old ones broken, time, tokens.
Reading: per task the share of rounds passed; "ahead" only if the sum differs by >= 10 % of the rounds AND no task pattern is due to an
infrastructure fault (status other than completed is looked at by hand; a broken lane = the round is run again, not counted).
Fewer than 8 tasks = a hint, not a result. The time of the two arms is comparable only roughly (the lane's speed changes over the night).

## Result on the first four tasks (2026-12-29, runs 52386834989 and 52390466588): equal in correctness, KaroX 2.3 times as slow; KaroX's setting was not the product's
| 31 rounds | Claude Code 2.1.358 | KaroX dev9, no effort level sent |
|---|---|---|
| rounds whole | 17 | 18 |
| test cases | 3103 of 3118 | 3104 of 3118 |
| requirements missed when new / broken later | 4 / 0 | 3 / 0 |
| seconds | 3,400 | 7,972 |
| output tokens | 384k | 1,000k |
| steps | 634 | 1,117 |
| input tokens | 48.6M | 124.7M |
Rounds passed differ by 3 % (10 % asked): nobody is ahead in correctness; two of the missed requirements (`audit-batch`, `imports-circular`) are the same for both. The lane was about equally fast in output (d10_w12 5.3 and 5.4 s per 1,000 tokens, d1_w5 10.6 and 10.2, d10_w8 10.5 and 7.7, d11_w9 8.8 and 7.6), so the time is what the model writes.
Fault: the product sends `high` for this model, `evo/drive.py` sent nothing. The time of KaroX has to be read from arm `kh` of evo3. Fewer than 8 tasks: a hint, as registered.
