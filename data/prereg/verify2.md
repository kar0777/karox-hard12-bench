# Pre-registration: verify2 — the real `final_check` tool in task containers ($0, no model; written 2026-12-21 before the run)

**Tool.** KaroX 6.0.0b8.dev10, flag `--final-check`: new tests on the change first (a failure ends the check); then the new
tests on the original code (session snapshot, work tree untouched) and the related tests on the change, side by side only
when the first run held <= 350 MB, >= 2 GB are free and there are >= 3 cores; above 700 MB together the original-code run is
stopped and repeated afterwards; related failures are re-run on the original code.
**Memory bar changed with the user's consent (2026-12-21):** from "<= 1.5x today's KaroX" to "always lighter than Claude Code".
**Probe.** 30 random tasks (seed 1222), none from verify1; fresh container each: serial, tool, serial, tool. Serial = the same
three runs one after another, written back file by file (verify1). Related tests = the directory of the changed tests.
**Void:** patch does not apply, a mode missing, or a run at its time limit.
**GO to a model test if all hold:**
(a) >= 15 counted tasks;
(b) failing sets of new tests now, new tests on the original code and related tests equal serial in >= 90% of the tasks whose
serial repeats agree;
(c) the work tree is unchanged by the tool everywhere;
(d) memory: recorded KaroX peak of that task + max(0, tool peak - serial peak) stays below Claude Code's recorded peak, except
in tasks where KaroX was already above; at most 1 task may flip;
(e) simulation over the 327 recorded trials (final phase becomes one call lasting [tool wall / longest serial run] x its longest
run): geo wall <= 0.75 at full use.
Half use was a stand-in for unknown compliance; compliance is now to be measured. With (e) = f, adoption needs a use rate
p with 1 - p(1 - f) <= 0.85.

Run 50899102512 measured nothing (`docker commit -q` is not an option); relaunched unchanged otherwise.

# verify3 — the same probe for 6.0.0b8.dev11 (written 2026-12-21 before its run)
A review of dev10 found 12 defects (relative or `uv run` interpreter in the snapshot, unknown results reported as passed, changed
code in `testing/` packages laid over the original, ...). dev11 fixes them and starts pytest differently, so dev10's result does not
carry over. 24 fresh tasks (seed 1223, none from verify1/2), rule (a)-(e) unchanged. The tool now passes
`--continue-on-collection-errors`, so serial does too.

# verify4 — 6.0.0b8.dev12 (written 2026-12-21, while verify3 was still running; 12 of its 24 tasks were seen)
Changes: all tests on the change share one pytest process, with the new tests on the original code beside it (two runs, not three);
the snapshot no longer goes missing when only file times differ from the git index (sqllineage-734 in verify3) and keeps
export-ignore files. 24 fresh tasks (seed 1224) + sqllineage-734. Rule (a)-(e) unchanged; for (b) the shared run must equal the
union of serial's new and related failures.

# verify5 — 6.0.0b8.dev13 (written 2026-12-21 before its run)
A second review found 10 more defects in dev12, mostly rare ones (tests compared by JUnit name although pytest's rootdir differs
between runs, ...). dev13 names every test by its path. 24 fresh tasks (seed 1225), rule (a)-(e) unchanged, as verify4 for (b).

**verify5 result (run 50910819957): NO-GO by (b), 16 of 20 equal.** (a), (c), (d), (e) hold (tool / longest run 1.08, CPU 0.98, simulated 0.69).
- kubeflow-13398, -13780: a real defect. For an editable namespace package the snapshot's import path was one level too deep, and
  `import kubernetes` found kfp/kubernetes. Fixed in dev15.
- scrapy-7259: serial restores tests/utils/decorators.py to the old version, so its old runs cannot load; the tool lays changed test
  helpers over the snapshot. Its verdict was right, but a changed file without tests counted as a failure. Fixed in dev15.
- django-ninja-1761: same test, two names (JUnit's starts at pytest's rootdir). Evaluator fixed: a serial name may be a suffix.
verify3 (dev11) and verify4 (dev12) were GO (23/24 and 20/22 equal; simulated 0.739 and 0.684).

# verify6 — 6.0.0b8.dev15 (written 2026-12-22 before its run)
24 fresh tasks (seed 1226) + the four above, rule (a)-(e) unchanged; scrapy-7259 is expected to differ for the reason given and counts
as differing. dev15 also has the 180 s limit with partial results (the probe passes 900) and no TERM=dumb.

**verify6 result (run 50920981320): GO, 24 of 25 equal** (3 void: serial suites over the time limit). Tool / longest run 1.08, CPU 0.94, no memory
flips, work tree clean 50/50, simulated 0.692. The fresh tasks alone: 21 of 21; scrapy-7259 differs as announced.
The evaluator as committed before the run printed 22/25 = NO-GO: it removed ".py" anywhere, so serial's `sdk.python.kfp` became `sdkthon.kfp`
and never matched the tool's path names. Corrected to remove the suffix only. The corrected evaluator was run on verify2-6: no other
row or verdict changes, and verify5 stays NO-GO with its real kubeflow defect still shown.

# verify7 — 6.0.0b8.dev17 (written 2026-12-22 before its run)
A third review found 11 more defects in dev16 (12 failing tests written first), four of them a "passed" or "verified" that was not earned:
a project's own `-x` hid later failures, a file that loads only alone, an original run that never started, a new test name that matches
nothing. dev17 fixes them. 24 fresh tasks (seed 1227), rule (a)-(e) unchanged. Also read, without a bar: the verdict text of every task whose
recorded patch solved it (a FAILED there is a false alarm unless the failing test really breaks), and where the "verified" sentence appears.

# verify8 — 6.0.0b8.dev18: false alarms (written 2026-12-22 before its run)
data/fc_verdicts.py: over verify2-6, final_check did not say "passed" for 23 of 88 patches that solved their task (dev10-15). Causes read from
the texts: an old failure in a test file given as a whole counted as new (most), over 100 failures, a comparison cut by the limit, a test
that skips alone. This run repeats every task without a "passed" on dev18 with the tool's own 180 s limit, one call each.
These tasks shaped the fixes, so it only shows that the fixes work; the unbiased rate comes from verify7's fresh tasks (dev17).
Expected: at most 6 FAILED among the solved ones; each one left is explained one by one. sqlglot-7549 must stay FAILED.

**verify8 result (run 50937332084, dev18): target missed**, 11 FAILED among 23 solved tasks (expected at most 6), 4 incomplete. Causes: old failures
came back as new when the new test's file got a second run after the time limit; "your change broke them" although the control
re-run had no time. Both reproduced in tests and fixed in dev19.

# verify9 — 6.0.0b8.dev19 (written 2026-12-22 before its run)
The 29 tasks of verify8 again, and 24 fresh ones (seed 1228) for an unbiased rate; one call each with the tool's own 180 s limit.
Expected: verify8's tasks at most 6 FAILED among the solved; fresh tasks: FAILED in at most 2 of the solved ones. sqlglot-7549 stays FAILED.

**verify7 result (run 50936003565, dev17): GO, 15 of 15 equal** (9 void: 6 over the probe's time limit, 3 without a usable patch); tool / longest run
1.08, CPU 1.02, no memory flips, simulated 0.690.
**verify9 result (run 50942878673, dev19): target met.** verify8's tasks: 3 FAILED among the solved (at most 6 allowed); fresh tasks: 2 (at most 2),
both true: the model's own new test fails in that container. One evaluator fix after seeing the output: the new text "(flaky, or your change
broke them)" is an incomplete verdict, the pattern had counted it as FAILED. Without it: 8 and 2.
Open: "your change broke them" for sqlglot-7549 and mempalace-1546 does not match why these tasks failed their hidden tests. diag1 checks whether
those tests depend on the place of the snapshot.

**diag1 (2026-12-22):** sqlglot-7549: test_execute_tables passes on the original in place, in a copy and in a snapshot, and fails twice on the change: a real
regression in a recorded KaroX patch, found by final_check. mempalace-1546: the tests fail on the original in place too and pass only in a
copy (they index into the path's parents): a false accusation. dev20 says "passed on a copy of the original code, so your change probably
broke them".

# verify10 — 6.0.0b8.dev24 (written 2026-12-22 04:15 before its run)
verify9's 53 tasks again, one call each. dev22-24 changed what counts as a new test (edited tests that still fail are FAILED now), how files are
compared and how the snapshot is written. Condition for starting the A/B with dev24: at most 5 FAILED among the solved (verify9: 5), and every
verdict that goes from passed or incomplete (dev19) to FAILED on a solved task is explained by a test that really fails on the change.

**verify10 result (run 50960692856, dev24): condition met.** 5 FAILED among the solved, the same five tasks as with dev19; no solved task went from passed or
incomplete to FAILED. One more unsolved task is FAILED now (conan-20088: an edited test that still fails). Evaluator: the pattern now knows the
wording "so your change probably broke them", checked on verify9 too (its counts do not change).

# verify11 — 6.0.0b8.dev26 (written 2026-12-22 06:02 before its run)
verify10's 53 tasks once more. dev25-26 (sixth review): a new test that did not run fails the check, inherited tests are judged by their own classes.
Condition for using dev26 in a later run: the same as verify10's; every change of a verdict against dev24 is read and explained. The A/B fc1g2 goes on
with dev24 unchanged.

**verify11 result (run 50976856710, dev26): condition met.** 52 of 53 verdicts as with dev24; vera-662 passed instead of "passed as far as it ran" (a faster
runner: 123 s instead of the 180 s limit). FAILED among the solved: the same five.
