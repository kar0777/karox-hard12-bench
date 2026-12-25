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
