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

## Result 2026-12-19

Run 50264668159 (FreeInference, wheel 6.0.0b8.dev4, 4 jobs all green). `python -I fg2_eval.py fg2_run` (kxc13 logic, arms read per trial because both run in one job).

**Validity.** 36/36 valid. pipecat-3763 first looked void (Harbor recorded ApiRateLimitError), but in both arms KaroX's own log ends with run_finished "time limit 3550s". The kxc13 rule says a time limit is valid, but `kxc13_eval.py` checked Harbor's exception before that. Fixed in `kxc13_eval.py` and `fg2_eval.py` (`time_limited()`), so its re-run 50415049739 was cancelled and is not used. kxc13 numbers do not change with the fix. nicegui-5602 (karox6 time limit, NetworkConnectionError afterwards) is valid by the same rule. Reasoning gate PASS for both arms (mismatch 0, collisions 0, missing 0%).

**Speed and solves (B/A, 36 tasks).**

| Measure | B/A [95% CI] |
|---|---|
| Agent time | **0.69 [0.58, 0.81]** (totals 28,100 s vs 41,670 s) |
| Cost | 0.78 [0.66, 0.93] |
| Calls | 0.85 [0.76, 0.96] |
| Output tokens | 0.86 [0.74, 1.00] |
| CPU-s / peak memory (32 tasks) | 0.29 / 0.52 |

Solves: B 29, A 28, diff +1 [0, +3] (B gained haystack-10189, lost none).

**Patch quality.** 28 valid both-solved pairs, `fg2_blind_build.py` -> `D:/review-fg2v-*`, key `fg2_blind_key.json`, `fg2_unblind.py`. A first review attempt is discarded: another session built the same folders at the same time, so its key, patches and reviews could be mixed (kept as `fg2_blind_*.mixed.*`).

| Reviewer | default better | flag better | tie | mean B-A [95% CI] |
|---|---|---|---|---|
| Codex gpt-6.3-astra | 14 | 13 | 1 | +0.18 [-0.57, +0.96] |
| Gemini Neon | 8 | 19 | 1 | +0.86 [+0.07, +1.68] |

Test file in the patch: A 27/28, B 28/28 (v1 had 19/24).

**Decision: INCONCLUSIVE.** The time bound (< 0.85) and solves hold. For both reviewers the mean is >= -0.3, but astra's lower bound -0.57 misses -0.5. No REJECT condition is met: both upper bounds are > 0. No default change. v2 fixed what made v1 WORSE (tests, sibling paths): Neon now prefers the flag, and astra is even.
