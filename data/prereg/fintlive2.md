# fintlive2: the repair turn and the limits of a review in real runs (written 2027-01-02, before the run, $0)

Not a measurement of quality. In the first four runs of fintlive no review found anything, so no repair turn was seen live, and the limits (16,000 tokens, 5 minutes) were added after its first task.
Five tasks that GLM-5.3-Flash failed in both tries of tkglm, so that there is something to find; karox6 6.0.0b16.dev2 (the branch at da32f3ed) with `--fint` and the same model as its own reviewer, one attempt, parallel 1.
Passes if in every run that changed files: one review request was made or a notice says why not; no review passes its limits; a finding leads to exactly one repair turn of at most the allowed steps; the run ends with a final text.
At least one repair turn has to be seen, else the question stays open. Solves are reported and decide nothing: the tasks were chosen for being failed.
