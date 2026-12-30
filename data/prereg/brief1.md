# brief1: the page tools in one sentence each (GLM-5.3-Flash, FreeInference, $0; written 2026-12-30 before any trial)

**Idea.** In a repository without pages on top, `browser` and `page_screenshot` are sent as one sentence and without arguments; the full text comes back when the model calls them empty. About 2,000 tokens less per request.
**Risk to rule out.** The model no longer reaches for the tool, or calls it wrongly and gives up.
**Arms.** dev33 (KaroX a12ec69, full texts) and dev34 (KaroX f5bb22e, one sentence). `scripts/brief_probe.py`, workflow `briefprobe`, three tasks with a page deep in a Python project, 4 attempts each, arms alternating.
**Measures per attempt.** Right answer; a page tool answered without an error; requests; input tokens.
**Rule.** KEPT if, of 12 attempts, dev34 has at least (dev33 - 1) right answers and at least (dev33 - 1) attempts with a page tool that worked. Else TAKEN OUT. It says nothing about the price of real work: that is only the tokens saved per request.

**Fault of the check (run 52827174606).** `fault` counted all 8 attempts of both arms as wrong: the text it looked for also stands in repaired code. The check now runs prices.js and reads the table. Only `fault` is run again, 4 attempts per arm; the other 16 attempts stand; the rule is unchanged.

## Result (runs 52827174606 for count and tabs, 52829089989 for fault)
Right answers 12 of 12 in both arms; attempts with a page tool that worked 12 of 12 in both. **KEPT.**
The price of it where a page is the work: 88 requests against 68, input tokens 352k against 346k (each tool is asked once for its text). Where no page is touched every request is about 2,000 tokens smaller; that was not measured on whole sessions here.
