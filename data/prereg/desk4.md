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
