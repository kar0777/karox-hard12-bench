# brief1: the page tools in one sentence each (GLM-5.3-Flash, FreeInference, $0; written 2026-12-30 before any trial)

**Idea.** In a repository without pages on top, `browser` and `page_screenshot` are sent as one sentence and without arguments; the full text comes back when the model calls them empty. About 2,000 tokens less per request.
**Risk to rule out.** The model no longer reaches for the tool, or calls it wrongly and gives up.
**Arms.** dev33 (KaroX a12ec69, full texts) and dev34 (KaroX f5bb22e, one sentence). `scripts/brief_probe.py`, workflow `briefprobe`, three tasks with a page deep in a Python project, 4 attempts each, arms alternating.
**Measures per attempt.** Right answer; a page tool answered without an error; requests; input tokens.
**Rule.** KEPT if, of 12 attempts, dev34 has at least (dev33 - 1) right answers and at least (dev33 - 1) attempts with a page tool that worked. Else TAKEN OUT. It says nothing about the price of real work: that is only the tokens saved per request.

**Fault of the check (run 52827174606).** `fault` counted all 8 attempts of both arms as wrong: the text it looked for also stands in repaired code. The check now runs prices.js and reads the table. Only `fault` is run again, 4 attempts per arm; the other 16 attempts stand; the rule is unchanged.
