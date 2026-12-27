# Pre-registration: comp90 — does KaroX still solve a task after its history was shortened at 90K tokens? (written 2026-12-26 before the run)

**Why.** dev49 shortens the conversation at 90 % of a model's price step (90,000 tokens on Haiku 5.5; elsewhere at 320,000). On recorded sessions that makes long runs 1.6-4.5 times cheaper, but no recorded run was ever shortened this early (the few real ones: 320K down to about 70K). The A/B on this was tried once (devab1) and died on a request limit. Question: does the agent lose the thread?

**Step 1, no run (`data/comp90/`).** Ten recorded GLM sessions of ten different tasks, cut where the request first passes 90K tokens (at least 25 steps were still to come), shortened by KaroX's own code with GLM-5.3-Flash. The model then writes the state of the work for a colleague: twice from the full history (this gives the noise) and once from the shortened one. Gemini Neon checks the three notes against the history, blind and shuffled.
Rule, fixed before the judging: the shortened history is **fine** if its mean score is at most 1 point (of 10) below the mean of the two full ones and it has no more than one extra important missing fact per case; if worse, the lost kinds of facts are looked at and the checkpoint is changed before any run.

**Step 2, one run on the free lane.** `karox6` alone, wheel 6.0.0b8.dev50, `--compact-at 90000`, FreeInference GLM-5.3-Flash (effort max), 1 attempt, one task at a time, $0. No second arm: the lane takes one request at a time, and the comparison is with known results.
Tasks: the eight FAIR ones that GLM solved in every earlier KaroX trial (2 of 2 or 4 of 4 in tkglm and fc1g2) and in which a trial passed 90K tokens: 666, 810, 660, 564, 618, 575, 688, 530. Seven of them passed it by a margin in at least one trial.
Read: C = the valid tasks in which a `summary` compaction took place, and how many of them are solved.
Rule: **kept** if at most one of C is lost; **looked at** if two are; **the 90K limit goes** (back to 320K for Haiku too) if three or more are lost and the logs show that forgotten facts are behind at least two. Each loss is read in the log whatever the count. If C < 4 the run says little and is called so. Time and tokens are only described: the earlier trials ran on another lane.

A task is void if KaroX never reached the model or ended on a provider error.

## Result of step 1 (2026-12-26): not fine by the rule, and half of the gap was the probe's own fault

Ten sessions, two blind passes: score of the full history 6.65 and 6.70, of the shortened one 5.60 (−1.07, the limit was 1); important missing facts 2.0 against 3.15 (+1.12, the limit was 1); wrong statements 3.1 against 4.1. Worse in 8 cases of 10.
Two faults of the probe, found in the judges' lists: (1) the session was rebuilt on my Windows computer, so the model read "Git Bash on Windows, not a git repository" and passed it on (0.55 of the wrong statements per note with the full history, 1.0 with the short one); (2) "does not mention the ban on changing benchmark tests" was counted, though KaroX keeps the task text word for word (0.7 and 1.0 of the missing facts). Without them the gap is about +0.5 wrong and +0.8 missing: smaller, but there.
What was really lost: failed attempts with their exact result (API probes that would be repeated), temporary files that still exist, the parts of a requirement that were only looked at, and the line between what an output showed and what was only assumed.

## Step 1b, registered before it ran: a better checkpoint, on ten other tasks

**Change (one bundle, no word from any task).** The instruction gets a section "Dead Ends" (what was tried, the exact result), asks for temporary files that still exist and for requirements that were only looked at, and wants "(assumed)" on whatever no source or output showed; and 31,500 tokens of the newest messages stay word for word instead of 18,000.
**Probe.** Ten sessions of the ten next tasks in the same shuffled list, none of them used above. The environment text is the one of the bench (Linux, /testbed, a git repository), and the judges are told that the colleague has the task text too. Three notes per case: full history, today's checkpoint, new checkpoint. Two blind passes.
**Rule.** The new checkpoint is taken if its mean score is at least 0.5 above today's and it does not have more wrong or missing facts. If so, and if it is at most 1 point and one missing fact behind the full history, step 2 runs with it. If it is not better, nothing changes and step 2 is decided anew.

**State of step 1b (2026-12-26, 15:35).** All 30 notes are written; none is judged: Gemini's quota ran out in the first pass, no line of a result exists. The notes and the keys stay as they are, the judging starts anew when the quota is back. Until then the new checkpoint is not in KaroX.

**Result of step 1b (2026-12-27, two blind passes of Gemini Neon, 30 notes): NOT TAKEN.** Mean score full history 8.3, today's checkpoint 8.0, the new one 7.6 (-0.4 against today's; the rule asked for +0.5); wrong statements 1.7, 2.25, 2.45; missing facts 0.4, 0.5, 0.45. Better in 3 cases of 10, worse in 6.
KaroX keeps its checkpoint. On these ten tasks, with the faults of the first probe mended, today's checkpoint is 0.3 points behind the full history (step 1 had said 1.07). Step 2 does not run with the new text.
