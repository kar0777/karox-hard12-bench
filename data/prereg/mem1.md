# mem1: KaroX gets its own thinking back (written 2026-12-25, before the run)
Found in the logs, $0. Twice the time of Claude Code on the desktop pages is twice the thinking (457k against 201k characters a page). 40 of 1,076 thoughts hold 62% of it. The largest stand before the
first file is written: KaroX plans the page in full before `ls` or the todo list (45-129k characters) and then once more, in other words, before `write` (36-123k). Claude Code plans once; the step
after it, the `Write` itself, has about no thinking.
Cause: the server sends the thinking as `reasoning`, KaroX sent it back under the same name, and the server reads only `reasoning_content` and drops the rest without a word. After 25,915
tokens of output the next input was 116 tokens longer.
- Share of the thinking seen in the next input (`desktop/probe/mem/carry2.py`, steps with 1,500 tokens of thinking or more): field `reasoning` 0.02-0.03 (desk4, desk7, desk9, early1: 391 steps);
  field `reasoning_content` 0.97-1.02 (nine sets of the hard12 lanes). The hard12 results are not touched by this.
- Asked directly (`field.py`; a code word that stands only in the thinking): no thinking 189 tokens, `reasoning` 189, `reasoning_content` 850, both 850; the word comes back only with the last two.
- A note from the harness (a user message) after the thinking does not remove it (`field2.py`).
- It is a known trap: vLLM read only `reasoning` for a while (issue 38488), SGLang only `reasoning_content`, Cerebras and Groq answer `reasoning_content` with an error 400.
Change (dev39): the thinking goes back under both names; a name the server refuses is left out from then on. OpenRouter counts it once with both names (checked on a free model).
So desk4 to early1 compared Claude Code with a KaroX that forgot its plan at every step.

## Run
Calendar, seats, sequencer, carousel; GLM-5.3-Flash on the free lane, one job at a time, limit 50 min, $0.
- karox39: dev39 with the flags of dev36 (`--final-check --fresh-read --fresh-look`), two pages per task (8 jobs). dev39 also holds the clean-up of dev38.
- claude_code: one more page per task (4 jobs, in between): is the lane as fast as in desk9, and more pages for the comparison.
Compared with the twelve dev36 pages (desk9 and early1) and the eight Claude Code pages of desk9.

Measured
A. The mechanism: share of the thinking seen (expected 0.9 or more); characters of thinking before the first write and per page.
B. Time: per task mean of karox39 against the mean of the three dev36 pages, four ratios averaged; the same against the three Claude Code pages. If the new Claude Code pages are more than 15% off
   their desk9 twins, only they count for the second and the first is divided by that factor.
C. Checks: share passed on calendar, seats, sequencer. D. Looks 0-10, blind, as in desk9.

Rule. The repair stays in any case, it is a bug. The run decides what may be said about it:
- GO (duel with Claude Code on new tasks): time at most 0.80 of dev36, checks at most 2 of 132 fewer, looks at most 0.3 lower.
- NO-GO as a time lever: time above 0.90. In between: INCONCLUSIVE.
Limits known before: single pages differ by a factor of 2.5 in time; the input grows by the thinking, which costs a paid lane money (cached input) and is what every other CLI pays too.

## Result 2026-12-25 12:35 UTC (run 51753195202): INCONCLUSIVE as a time lever; the repair stays
A. The mechanism works. Thinking seen 1.0-1.07 on all eight KaroX pages, one plan per page. Characters of thinking per page 239k (457k on the desk9 pages; Claude Code 177k).
B. Time, seconds (dev39 | dev36, three pages | Claude Code desk9 | Claude Code now)

| page | dev39 | dev36 | CC desk9 | CC now |
|---|---|---|---|---|
| calendar | 870, 1038 | 2503, 1199, 1595 | 704, 822 | 816 |
| seats | 1488, 837 | 1664, 1991, 1364 | 1061, 676 | 816 |
| sequencer | 1203, 1175 | 1697, 1286, 1494 | 618, 914 | 575 |
| carousel | 1763, 1884 | 2374, 3000, 2197 | 1092, 2043 | 883 |

dev39 against dev36 0.69. The new Claude Code pages take 0.83 of their desk9 twins, more than 15% off, so by the rule 0.69 / 0.83 = **0.83**: between 0.80 and 0.90. Against the new Claude Code pages **1.68**.
C. Checks (all measured again with the same check.py): dev39 127 of 132, dev36 191 of 198 (127.3 of 132), Claude Code 195 of 198 (130 of 132). One of the five misses (keyboard, seats 2) is a page that
works for the hand but does not tell the browser where the marker stands; it counts as a miss.
D. Looks, blind, a fresh Claude and twice Gemini Neon (mean of Claude and the Neon mean): dev39 **6.8**, dev36 6.4, Claude Code 6.1 (three pages per task; the new ones alone 6.1).
   By task dev39 / Claude Code: calendar 6.9 / 7.0, seats 7.4 / 6.5, sequencer 5.9 / 7.1, carousel 6.9 / 3.9.
E. Not in the plan: the 57 experiments of the desk9 fault hunt (probe9, plus `desktop/dragprobe.py`). Failed per page: dev39 3, 1, 3, 6, 4, 5 (3.7); dev36 5.0; Claude Code 6.7, its new pages alone
   4, 5, 7 (5.3). The experiments were written from faults of the desk9 pages, so only pages made later are a fair pair: 3.7 against 5.3, six pages against three. A lead, no proof.
F. Second look (after the repair), judged by eye on pictures of 11 runs whose page at that moment was replayed from the edits: in 8 the repair had broken something visible and it was mended because of the
   look, in 3 no edit was needed. It stays.
G. A read with less effort (`desktop/probe/readeff`): `low` takes 61 s instead of about 200 s on five pages and names 6 of the 12 faults that `high` named, not the worst ones (an event drawn in all seven days,
   prices in the wrong place, contrast). `medium` thinks 30-32k tokens and once gave no answer. NO-GO.
H. What the end stage (fresh read, look, repair, second look) buys, not in the plan: the page kept when KaroX first said it was done against the final one.
   Time until then 0.90 of the new Claude Code pages by task (0.69, 0.66, 1.29, 0.97), with the stage 1.68. Checks the same (127 of 132). Failed experiments on five pages 22 before, 18 after.
   Looks, two blind Gemini Neon, seven pages: **7.2 before, 7.2 after** (calendar 6.0, 7.5 to 6.5, 8.0; seats 8.3, 8.8 to 7.0, 7.8; sequencer 7.5 to 7.5; carousel 7.8, 4.8 to 8.3, 5.5); Claude Code 6.5.
   The stage was tuned on a KaroX that forgot its thinking. Whether KaroX without it stands level with Claude Code is tested on other tasks: `plain1.md`.
