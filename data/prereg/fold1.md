# fold1: old big tool results as an excerpt (GLM-5.3-Flash, FreeInference, $0; written 2026-12-30 before any trial)

**Idea** (SoL-Pi's ObservationPack, arXiv 2609.20519): a tool result over 6,000 characters is sent whole in the next two requests; after that KaroX puts an excerpt and the path of the whole text in its place, but only when the
cached tokens saved in as many requests as were made so far are worth more than the text that has to go to the provider's cache again. Replay on old sessions, with 20% of the results fetched again: price 0.82 to 0.86 on GLM.
**Arms.** One wheel, 6.0.0b11.dev33 (KaroX a12ec69). karox6 = as it is; karox6b = `--fold`. Separate jobs, chunk 2, order alternating, parallel 1, one attempt.
**Tasks.** 24 of the 78 tasks which GLM solved at least once in two old attempts (tkglm) with 40 or more requests on average, drawn with seed 33: long sessions, where this can act, and solvable ones, where a loss shows. Not a picture of short tasks.
512,532,591,593,598,617,639,656,666,674,675,684,693,755,820,822,846,855,860,865,866,882,889,899
**Measures.** Price per session: new input 1, cached input 0.2, output 4 (also said for 0.1 and 0.287). A pair is valid when both trials have a reward and an answer of the model; a trial at its time limit is valid. Pairs vary by a factor of
two or more between equal builds, so 24 pairs cannot show 15% by themselves. Hence two measures:
A. the saving inside the `--fold` sessions: their price against the same requests with every shortened result left whole, the steps that read a shortened result's file again counted as extra price;
B. the pairs: geometric mean of price and requests, fold / plain, and solves.
**Rule, read once when all trials are in.**
- GO (candidate for a release, switched on where it pays): A <= 0.90, B price <= 1.00, B requests <= 1.10, solves fold - plain >= -2.
- DROPPED and taken out of KaroX: A > 0.95, or solves <= -4, or B price >= 1.10.
- Between: said as it is; stays off.
