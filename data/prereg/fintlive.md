# fintlive: does the built mode work in real runs? (written 2027-01-02, before the run, $0)

Not a measurement of quality. Six tasks of duel48h, karox6 6.0.0b16.dev1 with `--fint` and the SAME free model (GLM-5.3-Flash) as its own second model, one attempt each, parallel 1.
Passes if in every run that changed files: one review request was made (or a notice says why not), its reply could be read, packing took under 30 s, a finding led to exactly one repair turn, and the run ended
with a final text. Solves are reported, but decide nothing: a model that checks itself is known not to help (fint1c: 0 of 10).

## Result (run 53227953665, 2027-01-02)

| task | work, s | review, s | review tokens out | said | repair | solved |
|---|---|---|---|---|---|---|
| pyserde-817 | 761 | 478 | 32,768 | nothing readable | - | yes |
| cyclopts-1010 | 169 | 208 | 10,805 | no fault | - | yes |
| darts-3327 | 215 | 283 | 18,090 | no fault | - | yes |
| pypsa-2189 | 283 | 60 | 4,003 | no fault | - | NO |
| mutmut-605 | 168 | 44 | 1,627 | one fault | 95 s, 9 steps | yes |
| toqito-2004 | 136 | 85 | 4,307 | no fault | - | yes |

NOT PASSED as written: in one of six runs the reply could not be read, because the reviewer spent its whole output on thinking. The first answer was kept, as it should be.
Since then a review ends at 16,000 tokens or 5 minutes; that is newer than this wheel and is tried in fintlive2. The other conditions held in all six.
- mutmut-605: the finding was real. The change called `math.isfinite` on whole numbers, which fails on a very long one that had worked before. The worker reproduced it, repaired it with one condition, added a test and answered again.
  The hidden tests do not look there, so the task counts as solved either way.
- pypsa-2189 was wrong and the reviewer, the same model, saw no fault. The stronger reviewer of fint2 and fint3 did.
- With a slow reviewer that thinks a lot the review can take longer than the work itself (two of six).
