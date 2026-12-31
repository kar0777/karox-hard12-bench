# clean1: is the divided code as good as the released one? (GLM-5.3-Flash, FreeInference, $0; written 2026-12-31 before any trial)

**Why.** Between 6.0.0b11 and main c054009 nearly every file of KaroX was divided or simplified; the behaviour was meant to stay. All tests, random input and the 71 situations agree. This is the check in live work before a release. No gain is expected or claimed.
**Arms.** karox6 = 6.0.0b11 as released. karox6b = 6.0.0b11.dev38 (main c054009). Same flags. Separate jobs, chunk 2, order alternating, parallel 1, one attempt.
**Tasks.** The 24 of fold1 (long sessions, each solved by GLM at least once before): 512,532,591,593,598,617,639,656,666,674,675,684,693,755,820,822,846,855,860,865,866,882,889,899. There the plain arm (dev33, before the division) solved 22.
**Measures.** Pairs in which both trials have a reward and an answer of the model; a trial at its time limit is valid.
1. Faults of KaroX itself: a crash, "internal error", a tool that "failed:" with a Python exception, a session without its end. Each one is read by hand.
2. Solves new - old. 3. Geometric mean of requests and price per session (input 1, cached 0.2, output 4), new / old.
**Rule, read once when all trials are in.**
- PASS: no fault in the new arm that the old one does not have, solves new - old >= -3, price and requests <= 1.25.
- FAIL: such a fault, or solves <= -5. The cause is looked for before any release.
- Between: the lost tasks and dear sessions are read by hand; without a cause in KaroX it counts as noise and is said so.
Equal builds differ by a factor of two in single pairs and by about 10 % in the mean of 24, and by 2 to 3 solves: PASS means "no large damage", not "equal to the percent".
