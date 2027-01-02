# fintlive2: the repair turn and the limits of a review in real runs (written 2027-01-02, before the run, $0)

Not a measurement of quality. In the first four runs of fintlive no review found anything, so no repair turn was seen live, and the limits (16,000 tokens, 5 minutes) were added after its first task.
Five tasks that GLM-5.3-Flash failed in both tries of tkglm, so that there is something to find; karox6 6.0.0b16.dev2 (the branch at da32f3ed) with `--fint` and the same model as its own reviewer, one attempt, parallel 1.
Passes if in every run that changed files: one review request was made or a notice says why not; no review passes its limits; a finding leads to exactly one repair turn of at most the allowed steps; the run ends with a final text.
At least one repair turn has to be seen, else the question stays open. Solves are reported and decide nothing: the tasks were chosen for being failed.

## Result (run 53236082714, 2027-01-02): PASSED

| task | work, s | review, s | review tokens out | said | repair | solved |
|---|---|---|---|---|---|---|
| sqlglot-6573 | 159 | 136 | 13,891 | no fault | - | yes |
| scrapy-7259 | 1185 | 187 | 15,637 | two faults | 36 s, nothing changed | no |
| sqllineage-734 | 181 | 149 | 8,566 | no fault | - | no |
| copier-2686 | 492 | 300 | cut | stopped at the time limit | - | no |
| smart-open-945 | 241 | 42 | 6,651 | no fault | - | no |

- Both findings of scrapy-7259 were wrong: what they missed was already in the repository, outside the change the reviewer is shown. The worker checked both against the code, showed it and changed nothing, as asked.
- The time limit ended one review and the first answer stood.
- Of the four wrong changes the same model as reviewer named no real fault. Nothing new (fint1c): a model is a poor reviewer of itself. This is why fint asks for another, stronger one.
