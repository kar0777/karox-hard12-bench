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
