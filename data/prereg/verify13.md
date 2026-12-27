# verify13: the same question for dev2, new breaks ($0, no model)

Written 2026-12-27 before the run. Builds 6.0.0b10 and 6.0.0b11.dev2 (`finalcheck` 04cf161). Cases: the 8 tasks of verify12 where b11 ended early, and 14 others
with related_tests widened to their whole test directory (as models do), timeout 1500 s for both builds. Breaks: seed 13 instead of 12, up to 6 per task.
b10 runs twice on the unbroken change. A break counts when b10 says FAILED and its main run shows a failing test that neither unbroken b10 run showed, or a
stop at the time limit that they did not have.

**Rule, fixed now.** GO when all hold: (1) no task where both unbroken b10 runs pass and b11 fails; (2) wall time of the unbroken runs on tasks where b11
ended early at most 0.75 of b10 (mean of two); (3) b11 says FAILED on at least 95% of all counted breaks and at least 90% where it ended early.
Every miss is named with its test. A second NO-GO on (3) is taken as it is: then the limit goes to 240 s or the feature stays out, no third set of breaks.

**Result 2026-12-27 (run 52130249493, 21 of 22 tasks; the last one has at most 6 breaks and cannot turn it): NOT GO at 120 s, by (3).** (1) holds: 20 tasks agree,
crosstl fails in both builds. (2) 0.34 (4994 -> 1709 s). (3) all breaks 70/75 = 93.3% (needed 95%), ended early 42/47 = 89.4% (needed 90%). Misses: four in
one function of mempalace-3087 (`_merge_bm25_union_candidates`, 1-4 failing tests of 8922, in `tests/test_search_distance_cutoff.py`), one in conan-19324 (2 of 5730).

## verify13b: 240 s, as the rule says

Written before the run. Build 6.0.0b11.dev4 = dev3 with the limit at 240 s and the default time limit at 330 s (180 would cut the run first), nothing else;
the order of the tests is not touched, that would be fitting to these misses. The 13 tasks with an early end at 120 s (or, faststream, unknown), the same
seeded breaks, b10's side from verify13. **Same three bars, over all 22 tasks** (the tasks without an early end keep their verify13 result). Passes: the limit
becomes 240 s. Does not: the early end goes out; what stays is reporting what ran at the time limit and naming a hanging test.
On the 135 recorded checks 240 s saves 798 s of 5006, 120 s would have saved 1562 s.

**Result of verify13b 2026-12-27 (run 52152456308, 12 of 13 tasks): NOT GO at 240 s either, by (3).** mempalace-3087: the same four breaks missed again (3900 of
8922 tests in time). Conan got other breaks than in verify13 (the planting has a time limit) and is left out. Without it 4 breaks were missed where the check ended
early; even with every break of faststream found at most 86% there (needed 90%). (1) holds, (2) 0.42. The early end is out of KaroX (its D-031; code in the
local branch `early-end`). Kept: results of a run killed at the time limit, and a test hung by the change fails the check.
