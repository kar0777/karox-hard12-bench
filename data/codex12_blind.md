# Blind patch review: KaroX 6 vs Codex on codex12 (2026-12-16)

Exploratory (not preregistered), on the 25 tasks both solved in codex12 (KaroX b7 run 49013585062, Codex 0.174 run 49184066437; GLM-5.3-Flash, same gateway profile). Patches labelled X/Y at random (key `codex12_blind_key.json`, script `codex12_unblind.py`), reviewed independently by Codex gpt-6.3-astra and Gemini 4 Neon with the same maintainer prompt (correctness beyond tests, root cause, completeness, scope, tests, clarity).

| Reviewer | KaroX better | Codex better | Mergeable KaroX | Codex | KaroX - Codex [95% CI] |
|---|---|---|---|---|---|
| Codex gpt-6.3-astra | 24 | 1 | 8.92 | 6.92 | +2.00 [+1.52, +2.52] |
| Gemini 4 Neon | 22 | 3 | 8.72 | 6.00 | +2.72 [+1.96, +3.44] |

The reviewers agree on 21 of 25 tasks, all for KaroX. KaroX adds tests in 25/25 patches, Codex in 15/25 (median added lines 96 vs 18). On the 15 tasks where both add tests KaroX still wins 14:1 (astra) and 12:3 (Neon), mean +1.60 / +1.87: reasons cite more code paths covered and tests of the failure's consequences.

Confirmed on held-out kxc13 (2026-12-17, 22 both-solved pairs): astra 19:3, +1.27 [+0.41, +2.00]; Neon 18:4, +1.86 [+0.68, +2.91]; see prereg/kxc13.md.
