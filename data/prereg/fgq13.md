# Pre-registration: fgq13 - is `--finish-after-green` patch quality acceptable? (blind review on kxc13)

Written 2026-12-17 before any review output of these pairs exists.

**Why.** kxc13 (held-out pool13, 45 valid): karox6b (`--finish-after-green`) vs karox6 solves 27 vs 27, agent time 0.56x, cost 0.59x. fag9r's blind review found the flag's patches slightly worse (both reviewers 16:9 for the default, mergeable -0.64, CI touching 0). The flag becomes a default candidate only if patch quality holds.

**Pairs.** Every kxc13 task both karox6 and karox6b solved (valid, final trials incl. re-run kxc13r). Patches = verifier/agent.diff, X/Y random (key `fgq13_blind_key.json`, kept apart), same prompt and reviewers as kxc13: Codex gpt-6.3-astra and Gemini 4 Neon via delegate, independent.

**Measure.** Per reviewer: wins, mean mergeable B-A (B = flag) with bootstrap CI (10,000, seed 12). Also pooled with fag9r (50 pairs per reviewer) as a secondary reading.

**Decision.** ACCEPTABLE if for both reviewers the kxc13 mean B-A lower CI bound >= -0.5 AND the pooled (fag9r + fgq13) mean B-A >= -0.3. WORSE if either reviewer's kxc13 upper CI bound < 0. Otherwise unclear (then: improve the flag's finishing step and re-test, not default).

## Result 2026-12-17: WORSE

24 pairs (`fgq13_unblind.py`). Codex gpt-6.3-astra: default better 14, flag 9, tie 1; B-A -0.62 [-1.38, +0.17]; pooled with fag9r (49) -0.63 [-1.12, -0.14]. Gemini 4 Neon: 15 vs 8, tie 1; B-A -1.04 [-1.92, -0.12]; pooled -0.84 [-1.41, -0.27]. Neon's upper bound < 0 -> WORSE. Tests present: default 24/24, flag 19/24 (median test lines 47 vs 37, added lines 81 vs 54). Reasons: missing regression tests and other paths of the same root cause (sqlglot joins/dialects, isort --check, otel env limits). The flag stays off; v2 under prereg fg2.md.
