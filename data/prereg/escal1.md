# Pre-registration: escal1 — can a strong model tell a cheap model's failed patches from its good ones? (2026-12-28, $0, before any answer)

**Why.** With the same model KaroX and Claude Code spend the same on output (53 % of the price) and on model time; no harness change makes that half. A cheap
model that does the work and hands the hard rest to a strong one could. It needs a signal WHEN to hand over. The earlier reviewer (spec1-3, dropped) was the
same weak model; this asks a stronger one.
**Data.** KaroX trials of duel48h (Haiku 5.5, 66 valid tasks, 46 solved, 20 not). The judge sees task text and patch only, never the outcome.
**Judge.** Gemini Neon, effort high, read-only, one pass; answers P(all hidden tests pass) 0-100 per task.
**Rule.** GO for building it if at the threshold where at most 20 % of the solved ones are handed over at least 50 % of the failed ones are too, and AUC >= 0.70.
NO-GO if AUC < 0.62. Between: a second pass with the mean of both decides by the same GO rule.
**Limits.** The judge has no repository. A GO allows a design and a paid confirmation, it proves no lead by itself.
