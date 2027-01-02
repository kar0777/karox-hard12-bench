# Pre-registration: fint4 — fint3 again on fresh patches, with the code of 6.0.0b16 (written 2027-01-02, before any review, $0)

**Why.** fint3 rests on 12 failed and 18 solved patches, and the same four were repaired as in fint2. Before b16 is released: does it hold on tasks that fint never saw, with the pack and the reviewer's text that ship?
**Data.** Recorded patches of Haiku in KaroX from duel1012h, duel13h and duel89h (247 with a patch, none of them in duel48h). All 28 failed ones of tasks that some recorded run of any agent did solve (46 more failed on tasks
nobody ever solved: about half of such tasks ask for something the issue does not say), and 28 of the 173 solved ones (seed 2). Shuffled, numbered S01 to S56.
**Reviewer.** Claude Opus 5.6 as subagents, seven patches each, blind: for each one file with exactly the message b16 sends (`_task` and `_pack` of karox6.core.review), and b16's own instructions.
**Repair.** As in fint3: GLM-5.3-Flash on FreeInference, one attempt, parallel 1, the product's FINDINGS text after the task, the patch uncommitted in the tree. Patches without a fault are not repaired.
**Check without a model first.** Each task to be repaired is graded as it is: the reward must be the recorded one, else it is left out.
**Measure.** R of 28 failed repaired, B of 28 solved broken; on tasks that can be solved G = (28 R/28 - 173 B/28) / 201.
**Rule, read once.** CONFIRMED if G > 0 and R >= 5. REFUTED if G <= 0 and B >= 2, or R <= 2: then the release notes and the guide say so, and fint is not recommended to anyone. Otherwise OPEN: stays an option, called unproven.
B = 1 already costs 6 of 28 repairs in G, so with this sample one broken patch decides; that is said here, not afterwards.
**Limits known before.** The repair starts a new conversation (the product goes on in the same one), and its model is not the one that wrote the patch. Nothing here says whether the pair is cheaper than a strong model alone.

## Result (run 53278743884, read 2027-01-02, $0): OPEN, not confirmed
All 18 tasks were graded as recorded without a model; all 18 trials ended by themselves. The reviewer named faults in 12 of 28 failed patches (fint3: 9 of 12) and in 6 of 28 good ones.
R = 5 of 28 repaired (pyjanitor-1639, vera-1007, nicegui-6543, a2a-python-1122, pipecat-4553; 8 to 36 % at 95 %), B = 1 of 28 broken (vera-287). G = (5 - 173/28)/201 = -0.006. CONFIRMED needs G > 0, REFUTED needs B >= 2
or R <= 2: neither, so OPEN: an option, called unproven, recommended to nobody. Scored by `scripts/score_fint4.py`.
vera-287: the reviewer's two faults were real, but the task did not ask for them; the repair rewrote where comments go and one hidden test failed. fint3 and fint4 together: 9 of 40 repaired, 1 of 46 broken.
Money: Haiku's whole work cost $0.021 a task here; a review by Opus 5.6 costs about $0.10 (5,800 tokens in, 4,000 out estimated), several times the work itself. A repair took 4.5 minutes in the middle (free GLM).
Seen after the plan was written: the reviews were made by 29390421; the pack was repaired since (renamed, deleted, cut files), which these 56 reviews did not have.
