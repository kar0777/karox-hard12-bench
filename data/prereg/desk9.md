# desk9: KaroX that looks at its finished page, next to Claude Code, on new tasks (written 2026-12-24, before the run)
Why: in desk7 KaroX was level with Claude Code on checks, 1.6 lower on looks by page and took twice the time. look8 (free) said that claims from pictures of the
finished page make it look better (+0.84), and that a repair can also damage it. dev36 therefore
1. asks the same model for two things at once before finishing: a read of the new files (as in dev31) and a look at pictures of the page (whole page, dark if the
   page has a dark theme, 375 px), and gives the claims together with the pictures to the agent, once;
2. after the repair compares the pictures before and after, once, and reports only what became worse.

Run: karox36 (--final-check --fresh-read --fresh-look) and claude_code 2.1.354, GLM-5.3-Flash on FreeInference, one at a time, $0, 50 minutes at most, as in desk7.
4 new tasks x 2 attempts x 2 arms = 16 runs, order alternating. No task was used while dev34-dev36 were made.
Tasks: a week calendar, cinema seats, a drum machine (scripted checks) and a fairground carousel in 3D (looks only).
Checks: calendar 24, seats 20, sequencer 21. Written from the task text. A page made by another model (Gemini Neon) from the same text passes all of them; of its 35 copies
broken on purpose (desktop/probe/mut9.py) every one is noticed. At first one was not (a pattern that changes at the next step instead of the next bar), one made the
calendar checks stop without a result, and one was not really broken; all three were corrected before the run.

Measured
A. Checks passed, of 130 per arm (a run without a page or at the limit: 0).
B. Looks 0-10 by page, blind, two judges (Claude, Gemini Neon), as in desk7. The Claude judge opens no log and no page before the scores are written.
C. Inside each karox36 run: checks and looks (Neon only) on the copy from before the read and look, and on the final page.
D. Time, and tokens written.
E. Faults: as in desk7 a hunt by Gemini Neon with every claim tried in a real browser; it is reported and changes no verdict.

Rule
- LOOK HELPS: over the karox36 runs with a copy, the mean gain in looks (C) is at least +0.5, at most a third of the pages got worse by more than 0.5, and the checks lose
  at most 1 in sum. HARMS: the mean gain is below 0 or the checks lose 3 or more. Otherwise NOT SHOWN.
- LEVEL WITH CLAUDE CODE: at most 3 checks fewer (A) and looks at most 0.5 lower (B, a run at the limit counts 0). AHEAD: at least 4 checks more and looks not lower, or
  looks at least 0.5 higher and checks at most 1 fewer. Otherwise BEHIND.
- Time decides nothing here but is told next to the verdict; more than 1.5 times Claude Code's time is called a loss in time.
Limits known before: two pages per cell; the read and the look come together, so C says what both do, not the look alone; the tasks were written by the same hand as the
checks; the model is one that sees pictures.

Changed 2026-12-24 after seats.claude_code-1 and before any seats page of KaroX: this page refuses a seat at the click if a lonely seat would be left at that moment, so a
block cannot be filled seat by seat. The task says that a click chooses and that a booking is refused, so it is a fault, but one fault, and 8 of 20 checks fell for it
because they happened to click such seats. They now click others and take the message at the click as well; the fault has a check of its own ("a block can be filled
seat by seat"). seats 21 checks, 132 per arm. For both arms alike, in favour of Claude Code.
The keyboard check now also knows a plan that keeps the focus itself and names the seat with aria-activedescendant (this page does); before, only a focus on the seat counted.

## Result (2026-12-25, run 51637713129, 16 of 16 jobs, $0)
| arm | checks of 132 | looks by rule | looks by page | mean time |
|---|---|---|---|---|
| KaroX dev36 | 128 before the read and look, 130 after | 6.22 | 6.91 | 1964 s |
| Claude Code | 130 | 6.62 | 6.62 | 991 s |

- LEVEL WITH CLAUDE CODE by the rule: the same checks, looks 0.4 lower (allowed 0.5; the second KaroX carousel ran into the limit and counts 0, by page alone KaroX is 0.3
  higher). In desk7 it was BEHIND (3.0 lower by rule, 1.6 by page). Other tasks, two pages per cell: a sign, not a proof of progress.
- A loss in time: 2.0 times Claude Code.
- READ AND LOOK: NOT SHOWN by the rule. Mean gain in looks +0.38 (needed +0.5), no page worse by more than 0.5; +2 checks, both repaired faults measured again on the old
  copy (the check that dragging one showing of a repeated event moves all of them; a seat plan with 96 tab stops). By page: 0 or below on five of eight, +2.5 and +1.0 on the drum machines.
- Both arms fail the same check on all four seat pages: they refuse a seat at the click, so a block cannot be filled seat by seat. The reading of the model, not of the CLI.
- Looks per page (Claude, Neon): calendar KaroX 7/8, 7/8.5, Claude Code 5.5/6.5, 8/8; seats 6.5/8.5, 5/4 against 8/8, 6.5/6.5; drum machine 6.5/7.5, 7.5/7.5 against 8/8.5,
  6.5/6.5; carousel 8/8, 6/5 against 4/3, 6/6.5.
- Limits: the Claude judge had seen messages and the markup of one seat of two seat pages while repairing the checks; one look (seats 1) got no answer in 420 s, probably because
  the lane answers one request at a time and the read went first.
- Where KaroX's time goes, mean of 8: 1060 s until the page is ready (Claude Code: 991 s for everything), 292 s for the read and the look, 509 s for the repair, 102 s for
  the second look and what follows. The page itself takes no longer than in Claude Code; the stage at the end is the loss. Next: data/prereg/ease1.md.

### E. Fault hunt (2026-12-25)
Gemini Neon hunted on 18 pages under letters (calendar, seats, drum machine: KaroX before the read, KaroX, Claude Code; the carousel was left out). Every claim that can be
tried became an experiment, the same for all pages (`desktop/probe/probe9.py`, 57 of them); the reference pages pass all. The letters were opened after the experiments ran.
| faults that are there | KaroX | Claude Code | KaroX before the read and look |
|---|---|---|---|
| calendar, 2 pages | 11 | 9 | 12 |
| seats, 2 pages | 11 | 11 | 16 |
| drum machine, 2 pages | 12 | 24 | 12 |
| sum | **34** | **44** | 40 |

- Three of the 57 experiments were added after the letters were open, from the one hunt that had to be repeated (a Claude Code page); all three faults are on that page only.
  Without them it is 34 to 41.
- KaroX is ahead by the drum machines alone (tempo change in mid-bar, a pattern shown before its bar). Six pages per arm: a sign, no proof.
- Not tried, among others: the open hi-hat that is not cut off (claimed on both states of one KaroX page), sounds already queued when stop is pressed (three pages of both arms).
