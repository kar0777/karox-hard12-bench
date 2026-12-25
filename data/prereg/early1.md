# early1: the read and the look right after the first version (written 2026-12-25, before the run)
Why: KaroX tests a page twice: by itself (671 s in desk9), then again after the read and the look before the end (292 + 509 + 102 s). Claude Code needs 991 s for everything.
Idea: ask for both as soon as the page is written and the agent begins to test (`--fresh-early`, dev37). What they name is repaired in the round of testing that comes anyway;
before the end only the comparison of pictures from before and after remains. Not tried before: the reviewers dropped earlier read changes of existing projects at the end.

## Proof without a run ($0, `desktop/probe/early/`)
- All eight desk9 runs were replayed edit by edit from their logs (same bytes at the end). In seven of eight the page changes little between the first version and the read
  (19-95 of 740-1060 lines), so an early reader sees nearly the page the late one saw. In the eighth (carousel 2) two thirds were rewritten in 77 edits over 27 minutes.
- Checks along the way: the first versions pass 20/24, 1/24, 20/21, 8/21, 3/21 and none (drum machine 2); one crash at the start costs nearly all. The number then hardly
  grows any more: drum machine 1 is complete at 536 s and was read at 752 s, calendar 2 at its last state from 332 s and read at 452 s.
- The read of dev36 asked on the eight first versions (74-237 s each): seven answers, none for seats 1 (all 32,000 tokens spent on thinking). It names what the agent then finds by testing. Calendar 1: the event left behind by Escape (it costs 4 checks). Calendar 2:
  dragging always ends at 00:00. Seats 2: no seat can be chosen at all, the plan has many tab stops. Carousel 2: the crash, the ride that never stops, poles without size, two
  horses in one place, poles that end in mid-air, all in 74 s. This says that the claims are true and useful, not yet that time is saved.
- One thing changed because of it: when a script of the page breaks off, the reader spends its six claims on what follows from that (drum machines 1 and 2). So KaroX opens the page
  first and waits until it opens without an error (three tries, else before the end as so far).

## Run
Tasks of desk9 (calendar, seats, sequencer, carousel), GLM-5.3-Flash on the free lane, one job at a time, limit 50 min, $0.
- karox37: dev37 `--final-check --fresh-read --fresh-look --fresh-early`, two pages per task (8 jobs)
- karox36: dev36 as in desk9, one more page per task (4 jobs, in between), to see whether the lane is as fast as in the night of desk9. The eight desk9 pages are used again.

Measured
A. Time: per task the mean of karox37 against the mean of the three karox36 pages; the four ratios averaged. If the four new karox36 runs are more than 15% faster or slower
   than their desk9 twins, only the new ones count as the comparison.
B. Checks: share passed on calendar, seats and sequencer.
C. Looks 0-10, blind, one set per task with the karox37 pages, the desk9 pages of karox36 and of Claude Code; Gemini Neon twice and Claude once, as in desk9.
D. Faults: probe9 on the new pages plus a hunt on them; reported only (the old experiments come from old pages and favour new ones).

Rule
- GO (a duel with Claude Code on new tasks): time at most 0.80, checks at most 2 of 132 fewer, looks at most 0.3 lower.
- NO-GO: time above 0.90, or checks or looks beyond those limits. In between: INCONCLUSIVE, no third variant of the same idea without a new proof.
Limits known before: times of single pages differ by a factor of 2.5 within one task, so 0.80 is only about one and a half standard errors away from no effect. I know the
faults of these four tasks; the change names none of them. The first version does not become faster by this (388 s against 338 s of Claude Code).

Corrected 2026-12-25, minutes after the start: the text said that all eight probes had an answer; it was seven.
Check repaired 2026-12-25 during the run (found on seats.karox37-1): the keyboard check put the focus on a seat button by force, although the click had left it on the plan, which
marks the seat with `aria-activedescendant`; the page works, the check read the wrong element. Now it sets the focus only when the click did not. All eight seat pages measured
again: seven unchanged (the one with 96 tab stops still fails), this one 19 -> 20 of 21.

## Interim 2026-12-25 08:40 (9 of 12 jobs, nothing decided)
seconds       | dev37, page 1 and 2 | dev36 tonight | dev36 in desk9 | ratio
calendar      | 1213, 717           | 1595          | 2503, 1199     | 0.55
seats         | 1436                | 1364          | 1664, 1991     | 0.86
sequencer     | 1107                | 1494          | 1697, 1286     | 0.74
carousel      | 3000 (time limit)   | 2197          | 2374, 3000     | 1.19
Mean 0.83 so far; the lane is at 0.86 of its speed in desk9 (inside the 15%, all three dev36 pages count). Checks so far: dev37 24, 19 (measured twice; all five are about dragging events, the cause was not looked at), 20 of 21, 21 of 21; dev36 tonight 20 of 24, 20 of 21, 21 of 21 (desk9: 130 of 132).
dev37 has 84 of 90 so far, so at best 126 of 132 against 191 of 198 (127 of 132) for the three dev36 pages: one more lost check on seats, where every page so far lost one, is beyond the limit.
Missing: page 2 of seats, sequencer and carousel; the looks; the hunt for faults. `python D:/early/ev1.py get` and `time` go on from here.

## Result 2026-12-25 09:05: NO-GO by the checks; stopped after 10 of 12 jobs
Page 2 of seats came in: 992 s, 20 of 21. Time ratio 0.80 (calendar 0.55, seats 0.73, sequencer 0.74, carousel 1.19). Checks: at best 125 of 132 against 191 of 198 (127.3 of 132): more than
the two allowed, whatever the last pages bring. I cancelled sequencer 2 (running) and carousel 2 (waiting); they could not change the answer. Looks and the hunt for faults were not measured.
More important: every KaroX page of desk4 to early1 was made without the memory of its own thinking (see `mem1.md`), so all of them say little about KaroX as it should be.
