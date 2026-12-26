# desktop: KaroX as on an ordinary PC
`.github/workflows/desktop.yml` runs KaroX on a clean GitHub Linux machine, without Docker: the installed Chrome, bash, Node, Python, open
internet, KaroX's default settings (all tools, default effort and output size, no step or time limit of its own, destructive commands allowed because
the machine is thrown away). Pushing a change of `desktop/run.json` starts it. Differences from a real PC: no GPU (WebGL is drawn by the CPU), no
display to watch, no user skills or MCP servers. The key is taken out of the environment of KaroX's commands and every uploaded file is searched for it.

Why Linux (run 51146810895, 2026-12-22, `desktop/probe`): a glass Three.js scene takes KaroX's page_screenshot 2-4 s on the owner's PC (RX 570), 10-22 s
here (SwiftShader), but on the Windows machines Chrome loses the WebGL context and the shot hits its 90 s limit; in the smoke run there (51143346682)
glass came out black and the model gave it up. The Mac machine stayed in the queue.

## Aquarium on dev27, GLM-5.3-Flash (run 51151974195, 2026-12-22, 2 attempts, $0)
Both pages load without errors and run at 53-58 fps on the owner's PC; both replies are one HTML block. Judged by eye, both fail the clownfish part.
1: 326 s, 7 steps, 3 screenshots, all from the start camera; the bands come out orange (white multiplied by the body colour), spindle body, tiny fins.
2: 669 s, 76 steps, 21 screenshots, several close-ups; bands white, but tails, eyes and mouths float apart from the bodies, the floor is not covered
and the plants are blunt strips. The model saw a close-up with the loose parts and wrote "Good enough at normal distance". Steps 28-57 or so went into
one syntax error the browser reported with a line number only.

## Aquarium with ZCode and Claude Code (run 51161864744, 2026-12-22, same model, 2 attempts each, $0)
No page errors. By eye: claude_code-2 (205 s) cleanest fish, zcode-1 (533 s) good but round, claude_code-1 (604 s) fish swim through each other,
zcode-2 (594 s) shows no fish at all: they are created but never added to the scene. Both KaroX pages above are weaker on the fish than the first two.

## Four new tasks (data/prereg/desk4.md)
Lighthouse, clock movement, kanban, sales dashboard: KaroX dev27 is behind both rivals in blind picture scores; the result is in that file.

## KaroX dev29 (data/prereg/desk5.md)
Four new tasks and the four above again, KaroX only, now that it asks for a thinking level itself.
Result: pictures 5.5 -> 6.9 (Claude Code 6.7, ZCode 7.5), checks unchanged at 67/78 (rivals 78 and 74), 3x the time: not proven by the rule.

## KaroX dev31 and Claude Code on four new tasks (data/prereg/desk7.md)
Timeline, invoice, solitaire (scripted checks) and a snow globe (looks only). dev31 checks with real mouse and keyboard input and has its finished
files read once more against the task.
Result: checks 117 and 118 of 118, looks 5.8 and 7.4, time 1866 and 932 s: behind Claude Code. The fresh read helps: confirmed faults 51 -> 34 (Claude Code 31).

## A look at the finished page (data/prereg/look8.md, desk9.md)
Claims from pictures of the finished page, given to KaroX once, made 8 finished pages look better: +0.84 on average, two timelines worse, checks unchanged.
dev36 has this built in (`--fresh-look`) and compares the pictures again after the repair. desk9: dev36 and Claude Code on a week calendar, cinema seats,
a drum machine and a carousel.
Result: checks 130 and 130 of 132, looks by rule 6.2 and 6.6 (by page 6.9 and 6.6), time 1964 and 991 s: level with Claude Code, at twice the time. The page itself is ready
after 1060 s; reading, looking and repairing take the rest and gave +2 checks and +0.38 on looks (needed +0.5: not shown).
Fault hunt on six of these pages: 34 confirmed faults for KaroX, 44 for Claude Code (`probe/probe9.py`).

## Read and look at the start of testing (data/prereg/early1.md)
dev37 `--fresh-early`: the same two requests as soon as the page is written and opens without an error, so that one round of testing is enough. `probe/early/` holds the proof
made without a run: every desk9 page replayed edit by edit, the checks along the way, and the read asked on the first versions.
Result: NO-GO by the checks, time 0.80; stopped after 10 of 12 jobs.

## KaroX gets its own thinking back (data/prereg/mem1.md)
Until dev38 KaroX sent the thinking back under a name that the free server ignores, so every page of desk4 to early1 was made by a KaroX that forgot its plan at each step.
dev39 sends it under both names. `probe/mem/` holds the proof: what the logs show and the direct questions to the server.
Rule since then: no result of a new lane counts before `python desktop/lane_check.py SESSIONS` shows a share near 1.0; every KaroX job prints it at its end.
`scripts/lane_deep.py` asks a provider directly (thinking, tool results, pictures, effort, two requests at once); start it by changing `config/lane_preflight.json`.
2026-12-25: ReformBoss fails it (input 98 tokens whatever is sent, the model invents the output of the command): not to be used. OpenRouter passes with both names of the thinking, counted once.
2026-12-25, mem1 (`data/prereg/mem1.md`): with its thinking back KaroX dev39 needs 0.83 of the time of dev36 (after the lane), passes as many checks and looks 6.8 (dev36 6.4, Claude Code 6.1); it is still 1.68 times
slower than Claude Code. All of that is the stage after its own work (read, look, repair), which adds nothing to the looks (7.2 before and after). plain1 (`data/prereg/plain1.md`) runs KaroX without it on six other tasks.

## KaroX without the end stage against Claude Code (data/prereg/plain1.md)
2026-12-25, plain1, six tasks, 24 pages, $0: time 0.85 of Claude Code, looks 7.3 / 7.0, checks 173 / 179 of 186: BEHIND by the checks. Claude Code writes a test file and reruns it, KaroX did not.
Answer: dev43 `--page-tests` (`desktop/probe/pagetests`): tests GLM writes in one go catch 8 of 12 known faults.

## Aquarium on Claude Haiku 5.5 (2026-12-26)
The owner's aquarium task once more, KaroX 6.0.0b8.dev51 with its defaults, on Anthropic's own API, 2 attempts, at most $2 each. The owner judges the pages by eye; the version they like becomes the next release.
dev51 (run 51957335466): 332 s and 276 s, $0.05 and $0.04, no page errors. Both runs were cut at KaroX's own limit of 32,000 answer tokens while still planning; dev52 allows 64,000, two more attempts.
dev52 (run 51959347732): 417 s and 423 s, $0.06 each, no page errors. One plan ended by itself at 61,147 tokens, the other was cut at 64,000. By eye the fish and stones are better than on dev51, at about 1.4 times the time; two pages each prove nothing.
Claude Code 2.1.358, run 52001769339: 596 s, $0.08, a page; 1098 s, $0.13, NO page (four answers of 64,000 tokens, all thinking). Not a fair pair: run.py forced the 64,000 limit on it. Run 52005606494 was cancelled before its results were seen: `--max-budget-usd` tells the model its budget, KaroX's `--max-cost` does not. Attempts 5 and 6 run with nothing but its own defaults. Effort is `medium` on both sides (KaroX sends none, medium is the API's default for this model; Claude Code recorded `medium`). dev52's 64,000 limit was raised after seeing dev51 on this same task: a head start for KaroX.
