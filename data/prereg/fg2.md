# Pre-registration: fg2 - `--finish-after-green` v2 (regression test + sibling paths before finishing)

Written 2026-12-17 before any v2 run.

**Why.** v1 of the flag halves agent time with no solve loss (kxc13: 27 vs 27, time 0.56x, tokens 0.70x) but blind reviews found its patches worse (fgq13: WORSE; pooled B-A -0.63 astra, -0.84 Neon). Reviewer reasons: no regression test (5/24 patches), other code paths of the root cause left unfixed. v2 (KaroX commits fd35d87 + review fixes, wheel 6.0.0b8.dev4) changes only the notice: it asks for a regression test when the diff has none, one check of sibling paths, and still forbids whole-suite reruns. The wording was written from pool9/pool13 reviews; pool12 was not used for it.

**Arms (side by side in one job, same wheel 6.0.0b8.dev4).** A = karox6 as shipped (flag off). B = karox6b + `--finish-after-green`.

**Tasks.** The 36 FAIR ids of pool12: 704 705 707 716 725 726 730 731 734 737 742 743 745 748 753 755 758 768 771 773 774 775 776 778 782 784 788 792 793 796 797 802 804 805 806 810. Attempts 1, FreeInference GLM-5.3-Flash, chunk 9, parallel 1, after tw13 frees the key.

**Validity and gate.** As kxc13 (one function, `kxc13_eval.py` logic; void tasks re-run once with both arms; reasoning gate mismatch 0, collisions 0, missing <= 5%).

**Measures.** Speed: per-task agent time geo-mean B/A, bootstrap 10,000 seed 12 (also tokens, cost, calls). Solves: paired B-A with CI. Quality: blind review of both-solved pairs, same prompt and reviewers as fgq13 (Codex gpt-6.3-astra, Gemini 4 Neon), mean mergeable B-A with CI per reviewer; tests present per arm.

**Decision.**
- DEFAULT CANDIDATE if all hold: time ratio upper bound < 0.85; solves B-A >= -2; for both reviewers mean B-A >= -0.3 and lower bound >= -0.5.
- REJECT if time lower bound > 0.85 (no real saving), or solves B-A <= -4, or either reviewer's upper bound < 0.
- Otherwise inconclusive.
A default candidate is switched on only after the user's approval of the release; README states the measured trade-off.
