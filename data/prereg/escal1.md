# Pre-registration: escal1 — can a strong model tell a cheap model's failed patches from its good ones? (2026-12-28, $0, before any answer)

**Why.** With the same model KaroX and Claude Code spend the same on output (53 % of the price) and on model time; no harness change makes that half. A cheap
model that does the work and hands the hard rest to a strong one could. It needs a signal WHEN to hand over. The earlier reviewer (spec1-3, dropped) was the
same weak model; this asks a stronger one.
**Data.** KaroX trials of duel48h (Haiku 5.5, 66 valid tasks, 46 solved, 20 not). The judge sees task text and patch only, never the outcome.
**Judge.** Gemini Neon, effort high, read-only, one pass; answers P(all hidden tests pass) 0-100 per task.
**Rule.** GO for building it if at the threshold where at most 20 % of the solved ones are handed over at least 50 % of the failed ones are too, and AUC >= 0.70.
NO-GO if AUC < 0.62. Between: a second pass with the mean of both decides by the same GO rule.
**Limits.** The judge has no repository. A GO allows a design and a paid confirmation, it proves no lead by itself.

## Result (2026-12-28, $0): NO-GO
Pass 1 AUC 0.657 (between the bounds, so the second pass was due), pass 2 0.720, mean of both 0.685 [0.53, 0.83]. At <= 20 % false alarms 45 % of the failed ones are caught.
Both conditions of the GO rule are missed (0.70 and 50 %), narrowly. A strong model that sees the task and the patch only is not a good enough signal for handing over.
Missed failures it was sure about (86-93): fabric-cicd-1165, haystack-13189, cyclopts-1010, pyfakefs-1350, hermes-webui-8417, pypsa-2189. Answers: data/escal1_answers.jsonl.
