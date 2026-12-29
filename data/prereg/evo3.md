# Pre-registration: evo3 - short tests in conversations (written 2026-12-29, 00:47, before any run of these arms)

**Why.** First conversation done by both programs on the same lane (d10_w12, GLM-5.3-Flash): both 7 of 7 rounds, Claude Code 548 s and 103k output tokens, KaroX 1,067 s and 196k. The lane was equally fast for both (5.3 and 5.4 s per 1,000 output tokens): time is output. KaroX wrote 155k characters of tests, Claude Code 45k; over its four conversations KaroX wrote as much test text (585k) as product code (565k), a new test file of 10-29k characters for almost every request.
**A fault of our own.** The KaroX arm of evo1 sent no effort level (`evo/drive.py` starts the session directly); the product sends `high` for this model. evo1's times and tokens are therefore not KaroX's; its scores stand as "KaroX without an effort level". evo2 (against Claude Code) is read with arm `kh` below, on the tasks both have.

**Arms.** `kh`: 6.0.0b11.dev11, effort high, the product as it is. `lean`: dev12, the same but for the sentence on tests in the prompt: "Keep it small: the few cases that would catch a wrong or missing change, added to the test file that already covers this code where there is one, not a test for every input you tried. Leave no temporary scripts in the project; scripts and data in the temp directory may stay, and a later request can use them again." (before: "Delete temporary scripts before finishing.")
**Tasks.** d10_w12 and d11_w9 (seen, needed for the comparison with Claude Code), d7_w5 and d6_w1 (never looked at). One attempt, one after another, the order of the arms alternates.
**Read.** Output tokens, seconds, failing test cases, rounds passed whole, requirements missed or broken; characters of tests, product and probes. For the finished projects of both arms: do they have tests at all.
**Rule.** `lean` goes on (to a check on single tasks with solves and blind review, which costs money and needs the user's yes) if over the valid pairs output is at most 0.85 and time at most 0.90 of `kh`, and it fails at most 5 test cases more in all, counting a requirement that stays wrong once. Dropped if output is above 0.95 or it breaks or misses 3 requirements more. Between: said as it is. Four pairs are a hint, not a proof; the prompt is not changed on them alone.

## Changed before any run started (2026-12-29, 01:02; run 52411330968 was still waiting and is replaced)
The second conversation of Claude Code came in (d10_w8): 904 s and 86k output tokens against 2,386 s and 310k, one requirement missed by each. Its first request took Claude Code 45 calls, KaroX 162: KaroX wrote five test files (47k characters), then an end-to-end script of 17k characters which it wrote out whole two more times, then separate probes, and after everything passed about 35 more calls of reworking and checking again. Tests are only one of the layers, so the text of `lean` now says:
"When the project has tests, add a regression test that fails without your change, beside the existing tests of that code, with a distinctive name that cannot collide with other suites. Keep it small: the few cases that would catch a wrong or missing change. When it has none and the task asks for none, do not build a suite: run the program itself on a few inputs that cover what was asked." and "Check each thing once, in the cheapest way that would show it wrong. Do not check the same behaviour again by other means, and once the checks pass do not rework code that works. Leave no temporary scripts in the project; those in the temp directory may stay, a later request can use them again."
Arms, tasks and rule stay. The two unseen tasks count most: the text comes from the other ones.

## A fault in the tests of d7_w5, and how it is scored (written 2026-12-29, 04:20; `lean` known, `kh` still running and not seen)
`lean` on d7_w5: 16 of 147 cases at the end. All of it has one cause: `tests/test.sh` builds every package whose folder is called `meshd` into `./meshd`. The agent has the program in `cmd/meshd` and a library in `internal/meshd` (usual in Go, nothing in the task forbids it); the library comes last, replaces the program, and the start ends with "Permission denied".
Repair: the recorded tool calls of the session are played again in the same container without a model (`evo/drive_replay.py`), and the same tests run after each round with one change: only `main` packages are built (`go list -f '{{if eq .Name "main"}}...'`). This is done for BOTH arms, whatever `kh` turns out to be, and the replay with the UNCHANGED tests must give the first score again, or the replay is not used. The comparison on d7_w5 uses the repaired score; the original one is reported next to it. Tokens and seconds are those of the real runs.

**Replay of `lean` on d7_w5 (run 52438796777, 05:37, `kh` not finished).** With unchanged tests every case of all 8 rounds
has the result of the first run (16 of 147 at the end), so the replay counts. With the repaired build step: 44/45, 61/67,
73/79, 84/89, 111/116, 120/125, 130/135, 140/147; still 0 of 8 rounds complete. The failures: data through the proxy
(c033 and those that need it, from round 1 on) and the number of half-open probes (round 8).

**`kh` on d7_w5 (07:02).** First run 131 of 147; the replay with unchanged tests gives every case again, and so does the replay with the repaired build step (run 52452665772):
the fault does not touch `kh`. Comparison on d7_w5: `lean` 140, `kh` 131 of 147 (as run, without repair: 16 against 131).

**Interim, three of four pairs (07:03), nothing decided.** Output tokens / seconds / cases at the end / rounds whole:
| task | kh | lean |
|---|---|---|
| d10_w12 | 149,375 / 1,154 / all / 7 of 7 | 81,642 / 590 / all / 7 of 7 |
| d7_w5 | 290,909 / 4,546 / 131 of 147 / 0 of 8 (first round cut by the time limit) | 243,333 / 2,698 / 140 of 147 repaired / 0 of 8 |
| d11_w9 | 97,416 / 772 / 78 of 79 / 3 of 8 | 79,127 / 601 / 78 of 79 / 6 of 8 |
| together | 537,700 / 6,472 | 404,102 (0.75) / 3,889 (0.60) |

**Tests in the finished projects (three pairs).** `kh` wrote 4, 4 and 7 test files into the project; `lean` wrote none in two projects and only two temporary checks (`tmp_*_test.go`) in the third.
Claude Code wrote tests in both of these tasks it did (d10_w12, d11_w9). So part of the saving is a project without tests, a loss the hidden checks do not see. A middle way (one small test file) was not tried.

**`lean` on d6_w1 (08:14, `kh` not started):** 596,706 output tokens, 6,158 s, 464 of 464 cases, 8 of 8 rounds.
Tests, recounted with files written by shell commands (the first count missed them): unchanged for the three pairs above; on d6_w1 `lean` left 9 test files. So on the hardest task it did write tests, on the three smaller ones not.

## Result (2026-12-29, 10:10, all eight runs of 52413426119 in): BETWEEN, the rule for going on is not met
| | output tokens | seconds | steps | missing or broken requirements | rounds whole |
|---|---|---|---|---|---|
| `kh` d6_w1 | 532,999 | 6,338 | 603 | tx-delete; in round 7 merge-compaction, merge-multi-sstable, merge-persistence broken | 3 of 8 (460 of 464 at the end) |
| `lean` d6_w1 | 596,706 | 6,158 | 685 | none | 8 of 8 (464 of 464) |
| four pairs, `lean` / `kh` | 0.935 (1,000,808 / 1,070,699) | 0.78 (10,047 / 12,810) | 0.87 | fewer | 21 of 31 against 13 of 31 |

Output 0.935 is above the bar of 0.85, so `lean` does not go on by this rule; it is not dropped either (that needs above 0.95). Time (0.78) and correctness are better.
**What makes d6_w1 a poor measure of output.** `kh` was cut short in five of its eight rounds: three times by the time limit, twice by a fault of KaroX. At 200k tokens KaroX asks the model for a
checkpoint; the model replied with nothing, and KaroX ended the run (once on code that did not build). So `kh` wrote less than the work needed. This is a reason to doubt the ratio, not to leave the pair out: three pairs
without it give 0.75, and that is said only next to the number of the rule. The fault can strike either arm (it is in b10 too) and is repaired in the candidate (KaroX b1e1719).
**Next as written before:** evo4 (`lean2`) decides by its own rule whether there is a candidate.
