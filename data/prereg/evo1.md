# Pre-registration: evo1 - conversations of many requests (written 2026-12-28, 22:20, before any result was seen)

**Why.** On single tasks KaroX and Claude Code spend and solve the same with a strong model. People work in conversations. EvoCode-Bench (MIT, UniPat-AI): 26 tasks, 227 user messages, the same workspace and conversation, after each message all tests so far. Its authors find that strong agents break what worked before and suggest "regression checks between rounds".
**Hypothesis.** KaroX's own prompt says to try inputs "in one throwaway command" and to "delete temporary scripts before finishing". Good for one task; in a conversation nothing is left that would catch the breaking of an earlier request.

**Lane.** GLM-5.3-Flash on FreeInference, free, one request at a time, KaroX 6.0.0b11.dev9. The reference solutions were run in the same runner first (evooracle); a round whose reference fails is left out.

**Step 1: what is lost at all (arm `base`, 4 tasks, 31 rounds).** Every failing requirement of a round is one of: new and missed, wrong since before, broken now (it passed after the round before).
Go on to step 2 only if "broken now" plus "new missed" are worth it: at least 10 % of the requirement checks failing, or at least 5 requirements broken by a later round.

**Step 2: the rule (arm `keep`, prompt only, `system_append`).** Text fixed here:
"This is a conversation: later requests build on earlier ones, and what earlier requests asked for still holds unless a later one changes it. Keep your checks instead of throwing them away: one runnable script outside the project (in the temp directory) that covers every request so far, a few checks for each stated rule, with expected values taken from the request. With each new request first read it for what it changes in earlier ones and update the checks, then make the change, and run the whole script before you finish."
The same tasks and then others until 07:00, both arms in turn.
**Read.** Main: the share of passed test cases per round (mean over rounds, then over tasks), and rounds passed whole. Also requirements broken by a later round, time and tokens.
**Rule.** GO (built into the chat prompt) if the mean case share rises by at least 3 points or whole rounds by at least 10 % of the rounds, tasks better more often than worse, and time at most 1.25 times. NO-GO if it does not rise. Between: said as it is, not taken.

## Result of step 1 (2026-12-29, run 52386834989, all four tasks valid): `keep` is not run
18 of 31 rounds whole, 3104 of 3118 test cases (99.6 %). Three requirements were missed when they were new (`audit-sanitization`, `audit-batch`, `imports-circular`) and stayed wrong, which costs 10 more rounds. **None was broken by a later round.** Both bars are missed (0.4 % of the cases fail, 10 % asked; 0 broken, 5 asked). The hypothesis is wrong for this model and KaroX: throwing its checks away does not make it break earlier work.
7,972 s, 1,117 steps, 124.7M input tokens (99.0 % from the cache), 1.0M output, 5 compactions; no round ended in an error.
The score per round punishes one early miss in all later rounds; the share of cases is the fairer number.
