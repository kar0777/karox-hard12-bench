# Pre-registration: rt1hg — regression-test sentence (dev8) vs dev6 on DSV4.1F-1017 (HeroGPU), 169 tasks (written 2026-12-20 before any run)

**Why.** On Haiku, rt1 and rt1r (164 tasks) gave Neon +1.23 [+0.87, +1.57], solves -3 [-11, +5] and time 1.14 [1.02, 1.28]. The time bar was missed, so the verdict was INCONCLUSIVE. This run asks whether the trade holds on a second model, the bench's own target model, with more tasks. The user asked for screening on cheap lanes first and Haiku only to confirm.

**Arms (same job).** A = karox6 wheel dev6; B = karox6b wheel dev8. Upstream herogpu (deepseek-v4.1-flash-1017, reasoning xhigh).

**Tasks.** All 169 FAIR ids of pool10-13 (`pools10_13.txt`). Attempts 1, chunk 5, parallel 8. Smoke cost was $0.03 per task per arm, so this run costs about $11.

**Validity.** As duel13h.

**Measures.** Solves B-A; time, cost and calls geo-mean (bootstrap 10,000, seed 12); patches with a test; blind Neon review of both-solved pairs (B-A).

**Decision.**
- **ADOPT CANDIDATE** if all hold: solves B-A lower bound >= -6; time upper bound < 1.20; Neon mean >= +0.3 with lower bound > 0.
- **REJECT** if any holds: solves upper bound < 0; time lower bound > 1.15; Neon upper bound < 0.
- Otherwise **INCONCLUSIVE**.
