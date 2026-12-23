# desk4: is KaroX weaker at visual work? (written 2026-12-22, before the run)
Why: on the owner's aquarium KaroX dev27 looked weaker than Claude Code 2 and ZCode 1, but with 2 attempts per CLI on one task that may be chance.
Run: 4 new tasks (lighthouse, clockwork: Three.js; kanban, sales: plain front end) x karox dev27 (--final-check), claude_code 2.1.354, zcode x 2 attempts
= 24 runs, GLM-5.3-Flash on FreeInference, $0, one at a time, order of the CLIs rotated, 50 minutes at most per run. Lane as in desktop/README.md.

Measured
1. Blind picture score 0-10 per page: the same fixed views for every page of a task, drawn on the owner's PC, under random letters; the key is opened
   only after all scores are written down. Two judges: Claude and Gemini Neon. The score is the mean of the two.
2. kanban and sales: share of scripted checks passed, using only behaviour and data-testid values stated in the task. Written before any page is opened.
3. Console errors, run time, tokens. A run with no page, or one that hit the limit, scores 0. A run lost to the lane (quota, 429, 5xx) is void and repeated.

Rule
- BEHIND: KaroX's mean picture score is at least 1.0 below the better rival's on 3 or 4 of the 4 tasks, or its check share is at least 10 points lower on
  both front-end tasks. Then: read the logs for a cause in the harness itself, fix that, and test the fix on tasks other than these.
- NOT BEHIND: within 1.0 of the better rival, or above, on at least 3 of 4 tasks and no such gap in the checks. Then the topic is closed.
- Anything else: UNCLEAR, reported as such. 8 pages per CLI cannot show small differences, and "better rival" picks the higher of two noisy means,
  which leans against KaroX.

## Addendum 2026-12-23 00:50 (local), after 6 of 24 runs; no page or picture had been opened, only times, sizes and logs
Seen in the logs: KaroX sends no reasoning effort and takes the server's default; the model then thinks far less than under the rivals (kanban: 1.5k
characters against 68k in Claude Code and 269k in ZCode; lighthouse 31k, 136-171k, 306k). KaroX's own table gives "max" as this model's default. Earlier
duels were not affected: there every arm got the same explicit effort.
Second run, queued behind the first: `karoxmax` = the same build with `--effort max`, the same 4 tasks x 2. Its pages go into the same blind sheets.
- The rule above still judges `karox` as shipped.
- Thinking is taken as the cause if karoxmax's mean picture score over the 4 tasks is at least 1.0 above karox's and its check share is not lower.
  Then the default is changed and confirmed on tasks other than these. If not, the default stays and the cause is looked for elsewhere.
- These arms do not run interleaved with the others, so their times are only a rough guide.

## Result 2026-12-23 (runs 51175711717 and 51200303890, $0; scores in data/desk4_scores.json)
Void and repeated: kanban.zcode-2, clockwork.claude_code-2, sales.claude_code-1 (server errors). Stopped by the 50-minute limit: kanban.zcode-1 and
clockwork.karoxmax-2 (0 by the rule; "page" is the score of what they left).
| arm | lighthouse | clockwork | kanban | sales | mean by rule | mean page | checks | mean time |
|---|---|---|---|---|---|---|---|---|
| karox | 4.5 | 4.9 | 6.8 | 5.4 | 5.4 | 5.4 | 68/78 | 417 s |
| karoxmax | 8.4 | 3.1 | 8.5 | 6.9 | 6.7 | 7.2 | 67/78 | 1670 s |
| claude_code | 6.4 | 6.5 | 7.4 | 7.8 | 7.0 | 7.0 | 78/78 | 892 s |
| zcode | 7.0 | 8.0 | 3.9 | 8.5 | 6.8 | 7.7 | 74/78 | 1393 s |
- **KaroX as shipped: BEHIND** (at least 1.0 below the better rival on lighthouse, clockwork and sales).
- **Thinking as the cause: not confirmed by the rule.** The picture part holds (+1.3 by the rule, +1.8 by page), the check part does not (67 against 68).
  It is no lead either: with max thinking KaroX is level with Claude Code in looks, behind in the checks and about twice as slow. The default stays.
- 3 of 4 KaroX dashboards got refunds wrong (added or ignored), 0 of 4 of the rivals'. The logs show a slip of the model repeated in its own check
  script, no cause in the harness; 3/4 against 0/4 can be chance.
- Found on the way: the progress guard told the model to finish while it was testing its page (3 of 8 karox runs). Fixed in dev28, not measured here.
- Limits: 2 pages per cell; Claude recognised kanban.karox-1 from its log, so that one score of the two judges was not blind; karoxmax ran after the
  others, not between them. The rule means for kanban zcode and clockwork karoxmax are pulled down by the time limit.
