# en2g: KaroX 6.0.0b11.dev1 against 6.0.0b10 on tasks with long test suites (GLM, $0)

Written 2026-12-27 before the run. The live half of verify12: what does a model do when `final_check` ends after two minutes?
Lane FreeInference (GLM-5.3-Flash, one request at a time, so parallel 1), 2 tasks per job, one arm per job, one attempt.
Arm A karox6 = 6.0.0b10, arm B karox6b = 6.0.0b11.dev1, no flags. Tasks (163,209,193,145,173,591,155,564): the eight with the longest recorded checks
that are not whole-suite calls of sqlglot. They are burned for claims about solving; the run is about behaviour and time.

**Before reading results (D-029):** the lane passes thinking back in both arms (reasoning share per arm), no lane errors.
**Read:** B's checks that ended early; broad test runs by shell after them; agent time and time in final_check per pair; solves.
**Rule.** GO when, of the B trials with a passed check that ended early, at least 75% run no whole directory or suite afterwards with the code
unchanged, and B solves at least as many as A minus 1. Fewer than 3 such trials: reported, not decided. Time is reported only: 8 pairs prove nothing.

**Stopped 2026-12-27 after 2 of 8 pairs, no verdict.** The one B trial with a check that ended early (graphistry-2380) went straight on to run the rest by
shell: it read "ended after 4116 of 6685 tests, the others are for CI", computed 2569 missing tests and ran two suites in the background (agent time 1699 s
against 1716 s). The lane takes one request at a time, so the wording is tried first on recorded sessions (data/prereg/enw1.md), then this run starts anew
as en3g with the same tasks and rule. pypsa-2189: A solved, B not; B's check did not end early there (109 s), so the feature had no part in it.
