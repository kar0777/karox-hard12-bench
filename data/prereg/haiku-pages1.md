# haiku-pages1: released KaroX 6.0.0b8 against Claude Code 2.1.358 on Claude Haiku 5.5, web pages (written 2026-12-26, before any page of it and before attempts 5 and 6 of Claude Code were seen)
Asked by the user: a proper bench, both sides fair. Checked before: effort is `medium` on both sides (KaroX sends none and medium is the API's default for this model; Claude Code writes `medium` into its session). Same model, API,
task text, machine type, Chrome, internet, full command rights, limit 50 minutes, all in one run with the arms mixed, four machines at a time. Every CLI keeps its own defaults; nothing of ours is set on Claude Code but the model,
the key, no self-update and a longer network timeout. KaroX gets its prices and a $2 stop, which its model is not told.

Arms
- karox: 6.0.0b8, answer limit 64,000 (its default). claude_code: 2.1.358, its own limit.
- karoxlong: the same with `--max-output-tokens 128000`. Question: should the default go up?
Pages
- aquarium: 4 per arm (Claude Code: attempts 5 and 6 of run 52006439710, same settings, and 7 and 8 here).
- gantt, invoice, solitaire, golf, sheet, bikes: 1 per arm, karox and claude_code only. They have scripted checks (desktop/check.py), as in plain1.

Measured: A. time, per task mean over mean, seven ratios, geometric mean; a run without a page counts 3000 s. B. checks passed on the six pages, a missing page counts 0. C. list-price cost, all runs. D. pages delivered.
E. aquarium looks: shown to the user, who judges; blind Gemini Neon when its quota is back.
Rule (karox against claude_code)
- LEADS: time at most 0.90, checks not fewer, pages not fewer. LEVEL: time at most 1.10 and checks at most 3 fewer. BEHIND: time above 1.25 or more than 3 checks fewer. In between: NOT SHOWN.
- Limit: karoxlong replaces 64,000 as the default only if it delivers all 4 pages, its mean time is at most 1.10 of karox and it is not worse by eye. A tie keeps 64,000.
Known limits: one page per checked cell; KaroX's 64,000 was chosen after seeing dev51 on the aquarium (32,000 was cut), and its page tools were made after faults on golf and others: a head start on these tasks.
KaroX's aquarium pages of dev51 and dev52 and Claude Code's attempts 1 and 2 (limit forced by our script) do not count here.

## Result (2026-12-26, runs 52007073113 and 52006439710, 24 of 24 pages, no page or console errors on the aquariums)
A. Time: 0.80 of Claude Code (aquarium 0.94, bikes 1.27, gantt 1.34, golf 0.41, invoice 0.82, sheet 0.72, solitaire 0.53). One page per task but the aquarium, so a single ratio means little.
B. Checks as the script gave them: KaroX 87 of 93, Claude Code 91 of 93. Four fewer: by the letter of the rule BEHIND.
   Every failed check was then looked at by hand on both sides (as in plain1):
   - KaroX solitaire, 4 checks: the script counted card elements; the page draws only the top card of the stock and of a foundation and plays right. By what is visible 17 of 17, Claude Code's page 17 of 17 too (check_visible.py).
   - Claude Code golf, 1 check: the script hits again while the next hole opens; with a player that adapts its power the hole ends and the next one comes (golfdbg.py). Page right.
   - KaroX gantt, 1 check: real fault, but not the one first written here (corrected 2026-12-27): a click opens the panel, before and after a drag; the page lacks the `data-testid="panel"` the task asks for, so the check cannot see it. The score stays. Both invoices, 1 check: real fault, a new year does not start at 0001.
   So by hand KaroX 91, Claude Code 92 of 93: LEVEL. These corrections were made after the results were seen.
C. Cost at list price: $0.57 against $1.12 for ten pages each. All of it from four pages where Claude Code's prompts passed 100,000 tokens (5x price); on the aquarium KaroX costs more, $0.26 against $0.22.
D. Pages: 10 of 10 and 10 of 10. E. Looks of the aquariums: for the user to judge.
Limit: karoxlong delivered 4 of 4, mean 411 s against 405 s, cost $0.32 against $0.26 (one run passed 100,000 prompt tokens). No gain to see: a tie, 64,000 stays.
KaroX was cut at 64,000 in 4 of its 10 runs and went on from its own thinking each time.
