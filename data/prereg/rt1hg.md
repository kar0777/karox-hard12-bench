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

## Result (2026-12-20, run 50600420402)

- valid 167 of 169 (2 VOID: provider never reached / rate limit); reasoning gate PASS
- solves dev8 119 vs dev6 121: diff -2, 95% CI [-10, +6]
- agent time 1.08 [1.01, 1.15]; cost (HeroGPU prices 0.10/0.006/0.50) 1.11 [1.04, 1.17], totals $10.89 vs $10.08; CPU-s 1.16, peak memory 1.04
- Neon blind review, 112 pairs: B-A +1.79 [+1.52, +2.06], wins dev8 99 / dev6 12 / tie 1
- tests in solved patches: dev8 119/119, dev6 14/121

Verdict by the rule: INCONCLUSIVE. Time (upper 1.15 < 1.20) and quality pass the ADOPT bar; the solves lower bound -10 misses -6. No REJECT condition holds.
Real spend ~$21 at HeroGPU list prices, about 2x the $11 estimate (smoke tasks were easy).
