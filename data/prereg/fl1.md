# fl1: the browser repairs and the file line on the free lane (written 2026-12-27, before the run)
KaroX 6.0.0b10.dev1 (local, not released) against 6.0.0b8.dev52 (its browser tool is the one of b8 and b9). GLM-5.3-Flash, free lane, one job at a time, $0.
Shown before for free: of 96 failed browser calls recorded in earlier runs 18 worked on replay with the old code, 88 with the new. What a replay cannot show is whether a model uses the new
file line (`[[file:PATH]]` in a reply stands for the text of a file it wrote), and whether something new breaks.

Runs: aquarium 3 pages per arm, alternating (its task asks for the whole file as the reply, so the page is written twice); gantt, sheet, invoice one page each with the new build only (their tasks do not ask for the file).

Measured
A. Aquarium: does the new build use the line; is the reply then the whole page, byte for byte the file in the folder; output tokens and seconds of the last step, both arms.
B. Browser and page_screenshot calls: how many end in an error, and why, both arms.
C. Every page: opens without console errors; the scripted checks for gantt, sheet, invoice. D. Share of the thinking seen (below 0.8 the page does not count).

Rule
- The file line stays if on at least 2 of the 3 aquarium pages it is used and the reply is the whole page, on none of them the user gets a bare `[[file:` or half a page, and it appears on none of the other three tasks unasked.
  Not used at all: the hint does not work, it goes out again or is changed and tried again for free. One wrong reply: out until the cause is fixed.
- The browser repairs stay unless a new kind of failure shows up that the old build does not have.
- Total time is reported, not judged: three pages differ by up to 2.5 times. Nothing here says anything about Claude Code.

## Stopped after the first page (2026-12-27, run 52077206094), the hint is to be moved
aquarium karox-1: 981 s, 10 browser and 10 page_screenshot calls, no error, one page loaded again after an edit; the line was not used, the page was written out once more (12,654 tokens). The hint stood in message 7 of 86 and is
never mentioned in the model's thinking. The other pages would show the same hint again, so the run was cancelled. Before a new one, a probe on the last step of recorded sessions (`desktop/lineprobe`, free lane, 20 short requests):
the hint in the result of `write` only (as built), also in the system prompt, also in the result of the last edit, all three. GLM session three times each, two Haiku sessions (short, no edits) twice each.
Rule: the cheapest place that gets the line in at least 4 of 5 tries over all sessions it was tried on goes in; between equal ones the one without a line in the system prompt, which every session would pay for.
None does: the feature goes out.

**First probe (run 52079679996, 20 requests, 2 min): says nothing.** 16 of 20 replies went on (a screenshot, a script; two of them read the page, one "to deliver it verbatim"), as a model may; of the four answers two used the line (hint with `write` only 1 of 1, also in the system
prompt 1 of 2, all three 0 of 1).
**Second probe, written before it ran.** The same last step 8 times per cell, once with no tools on offer (the model has to answer now) and once with them. New cells: the model has just read the whole page to copy it, without and with the hint
in the result of `read`. Rule as above, on the replies that are answers in the cells without tools; the cells with tools only show that nothing turns round.
**Result (run 52080644734, 112 requests).** Answers without tools on offer that used the line: hint with `write` only 6 of 9, also in the system prompt 9 of 9, after the last edit 3 of 4, all three 4 of 5; after a read of the page 2 of 3, with a hint there 8 of 8.
(19 replies came back empty: the server's fault or the missing tools; the rest announced one more check.) Taken: the rule in the system prompt, as tried, next to the hint of `write`.
Not taken though it scored 8 of 8: the hint in the result of `read`. Without it the model found something to mend in the page it had just read in 5 of 8 tries; with it, in none.

## Second run (written before it): dev2 with the rule in the system prompt, the same nine pages, the same rule as above. karox-1 of the first run does not count.

**Interim (written before the remaining five pages were in).** Aquarium karox-1 (672 s) and karox-2 (487 s) used the line, the reply was the whole page, no browser error. gantt karox-1 wrote it unasked: "All checks pass. The full file is [[file:index.html]]." - and because the mark stood in a sentence
the user got it bare. By the rule above the line as it is in dev2 is out until the cause is fixed. Two causes, both fixed in KaroX 96df9ba: a mark among other words now shows as the plain path (code), and the rule in the system prompt now says "when the user asked for the full text" and
"in every other answer name a file by its path alone" (words).
**Third probe (written before it ran).** The last step of gantt, sheet and invoice (nobody asked for the file) and of the GLM aquarium session (asked), without tools on offer, 8 times each with the old and with the new words. The new words stay if the mark appears in at most 1 of 24 replies where nobody asked, never on a line of its own there
(that would put the whole file into the chat), and in at least 7 of 8 aquarium answers. Otherwise: only the code fix stays and the words are looked at again, or the feature goes out of the release.

**All nine pages (run 52082920651, dev2 against dev52, thinking share 1.0 to 1.09 everywhere).** Aquarium, three per arm: the new build used the line 3 of 3 times and the reply was the whole page each time (last step 14 to 44 tokens against 11,338 to 13,328); browser errors 0 against 8. Total time 1741 s against 2359 s (0.74; the pairs
0.67, 0.66, 0.95: three pages prove nothing about time), output tokens 133K against 205K. gantt 208 s, 21 of 21 checks; sheet 617 s, 21 of 22 (Shift+Down loses the first cell of the selection: a fault of the page; the model saw "Count: 2" where 3 was right); invoice 504 s, 19 of 21. The mark stood unasked in a sentence in gantt and sheet, not in invoice:
the line of dev2 fails its rule, the third probe decides about the new words. New kinds of browser errors: none (four refusals and corrections in invoice, two in sheet, one in gantt: outdated refs named with the fresh page, one call without `action`).
**Result of the third probe (run 52096148777, 64 requests).** Nobody asked for the file (gantt, sheet, invoice): old words 6 marks, two of them on a line of their own (the whole file would have gone into the chat), new words 3, none on its own line. Asked (aquarium), of the replies that are answers: old words 5 of 6, new words 2 of 4. By the rule the new words are out.
Likely cause: `[[file:index.html]]` looks like a link to a file, so the model uses it to name one ("complete in a single file: [[file:index.html]]"); more words beside it do not change what it looks like.
**Fourth probe, the last one (written before it ran).** Two marks that say what they do, with the old words: A `[[full text of PATH]]`, B `[[paste the text of PATH here]]`, in the system prompt and in the result of `write`. Per arm: sheet 10, invoice 12, gantt 4, aquarium 14 tries; empty replies of the server are asked again up to twice; only answers count, not announcements of one more check.
A mark is taken if it appears in at most 1 answer where nobody asked and never on a line of its own there, and in at least 4 of 5 aquarium answers (writing the page out again costs time but harms nobody, hence the threshold of the first probe). Both do: the one used more often in the aquarium answers. None does: the feature is taken out of 6.0.0b10 and only the browser repairs go in.
**Result of the fourth probe (run 52097453770, 80 tries).** Asked (aquarium): A 9 of 13 answers, B 13 of 14. Nobody asked: A 2 marks (gantt, invoice), B 2 marks (both sheet), all four on a line of their own, so that the whole file would have gone into the chat. By the rule neither is taken.
**Decision.** The file line is taken out of KaroX (kept on the local branch `file-line`); 6.0.0b10 has only the browser repairs, which passed their rule (no new kind of failure; on the aquarium pages 0 errors against 8). Not to be tried again with other words or marks: it saves 11,000 to 13,000 tokens where the whole file is asked for, which is rare in real work,
and a file in the chat that nobody asked for is worse. The way left, if ever: KaroX itself decides from the user's message, not the model.
