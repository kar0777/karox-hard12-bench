# Pre-registration: trio14 - KaroX vs Claude Code and OpenCode on DeepSeek V4.1 Flash, fresh December tasks (written 2027-01-02 before any counted trial)

**Why.** The user asked for a good comparison of the newest CLIs on the free InferDex lane; the result may be published.
**Arms (side by side in one job, same runner, same queue):** karox6 6.0.0b16 (released wheel, defaults), claude_code 2.1.358, opencode_v2 2.7.0. Model
`inferdex/deepseek-v4.1-flash-1214-1m` for all; the gateway sets the same effort (high), temperature, top_p and max_tokens for every arm.
**Tasks:** pool14: 120 candidates from PRs merged 2026-12-02..2027-01-02, 60 passed the model-free check (tests fail before, pass after the upstream fix),
all 31 of these judged FAIR are used. The fairness judges (two Claude subagents, 30 tasks each, one judge per task) saw the issue, tests and upstream fix, no agent results;
labels in `data/fair_pool14.json`. KaroX was never run on these tasks. 1 attempt.
ids: 907,909,910,911,912,920,922,925,926,928,929,930,932,935,936,938,940,942,943,945,946,947,949,952,956,957,958,959,961,962,966
**Smoke** (run 53321891417, tasks 608 and 820, not counted, seen before this was written): all arms reach the model, no failed calls, thinking gate passes.
Solved KaroX 1, OpenCode 1, Claude Code 0 (one 1 h limit). Claude Code's count of thinking tokens is lost in the bridge; the thinking itself is returned and replayed.
**Queue.** The lane allows 20 requests a minute for everybody, so calls wait in one first-come queue in the gateway. Agent time is reported net of that wait (union of the
waiting intervals of the arm). The raw time is reported too. The 1 h limit per task runs on raw time, which hurts the arm with most calls; the count of limits hit is reported.
**Validity (one rule for all arms, `data/trio14_eval.py`):** a trial is void if it never reached the model, was cancelled, has no verifier result, or is unsolved and its last model call
failed. Void trials are repeated once, whole task, all arms. A pair counts if both trials are valid. Time-limit trials are valid. Thinking gate: mismatch 0, missing <= 5 %.
**Primary (two comparisons: KaroX vs Claude Code, KaroX vs OpenCode), 95 % paired bootstrap, 10,000, seed 12:**
- solves: AHEAD / BEHIND if the interval excludes 0; otherwise "no difference shown" with the numbers.
- net agent time, geometric mean of ratios: FASTER / SLOWER if the interval excludes 1; otherwise "no difference shown".
**Secondary:** cost at the lane's list price (0.3 / 0.006 / 1.2 USD per 1M uncached input / cached input / output; nothing is actually paid), model calls, output tokens, CPU seconds, peak memory.
**Sensitivity:** net time over pairs without a time-limit trial; medians; net time over pairs both solve.
**Reading:** once, after the last job. While it runs only health is looked at (failed calls, job state), no solves.
**Publication rule:** whatever is published names the model, the number of tasks, the versions and also the measures where KaroX is worse.
**Limits known now:** 31 tasks detect only large differences in solves; one model; Python repositories; the CLIs speak to DeepSeek through a gateway, Claude Code through a Messages bridge.
