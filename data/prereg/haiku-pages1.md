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
