# Pre-registration: duel48h — KaroX dev48 (final_check on by default) vs Claude Code on Haiku (written 2026-12-26 before any trial)

**Why.** 248 recorded pairs (pools 8-13) gave KaroX/Claude Code agent time 1.14 for the builds recorded there; half of KaroX's time was whole test
suites. dev47/dev48 answer those with one `final_check`. Computed on the same records the ratio becomes 0.69 [0.58, 0.84]. That is a computation on
the data the mechanism was built from. This run measures it on tasks not used for it. The user agreed to it (about $7-8 real spend).
**Arms (same job):** karox6 = wheel 6.0.0b8.dev48, defaults, no flags; claude_code as in the earlier duels. Upstream anthropic (claude-haiku-5-5).
The post-run interview of the KaroX arm is off (it added ~5 s and tokens to KaroX only).
**Tasks:** 66 of the 91 FAIR ids of pools 5, 6, 7 (random.seed(1226), shuffled, first 33 = part A, next 33 = part B), 1 attempt, chunk 5, parallel 7.
These pools were used for KaroX development in November (other models, prompt work), never for final_check: independent for this question, not virgin.
- A: 151,155,156,158,160,165,166,175,179,182,192,193,194,198,209,224,230,232,235,240,242,245,262,263,266,277,279,290,291,300,303,309,311
- B: 142,145,146,149,150,161,163,169,173,185,188,196,197,214,215,226,238,246,248,251,255,256,268,270,275,281,283,287,289,294,301,310,317
**Smoke first:** tasks 608 and 820 (not in the set, not counted): both arms reach the model, KaroX's thinking arrives (reasoning gate), no KaroX tool error.
**Money.** Part B starts only if the spend of smoke + A at eval prices x 2.3 (the known underestimate) times two stays <= $8. This is the only thing read
from A before B; the result is read once, on A + B.
**Validity:** as duel1012h.
**Primary:** agent time KaroX/CC, geometric mean over valid pairs, bootstrap 10,000, seed 12.
- FASTER: upper bound of the 95% interval < 1. LEVEL: otherwise, if the point is <= 1.10. SLOWER: point > 1.10.
**Guard:** solves KaroX - CC. final_check stays the default (D-030) if solves >= -3 and the point estimate of time is <= 1.00.
It is switched off again if solves <= -5 or time > 1.15. Between: look at the trials, no automatic change.
**Also reported:** cost, calls, CPU, peak memory; total seconds; how often final_check was used and broad runs answered; seconds of calls > 100 s.
Quality on tasks both solve: blind Gemini Neon review afterwards ($0), descriptive.

## Audit of part A before its result is read (2026-12-26, asked for by the user)
Checked on all 33 tasks / 66 trials: same model id reported by the API for both arms, same max_tokens, one task checksum per pair, versions as planned
(dev48; Claude Code 2.1.353), no exceptions, no gateway retries or errors, thinking present in both, effort medium for Claude Code and the model default
(medium) for KaroX, prompt cache works in both, start-up to first call 3.0 s in both, every grading ended with a pytest summary, no missing test id is
marked PASSED in its log, no web, gh or git-history access in either arm.
Seen by the way (not avoidable in such an audit, no totals read): the outcome of one Claude Code trial (task 151), the number of trials with failing
tests over both arms together (26 of 66), and Claude Code's waits.
- Claude Code moves commands to the background after 120 s and waits for them in `sleep` calls (about 1,680 s in 8 tasks). This is its own behaviour: it stays in.
- The agents have no internet by design. On task graphistry-2255 Claude Code waited minutes for a pip download that could not succeed; KaroX gave up in 18 s.
**Added sensitivity check, fixed now:** the primary time ratio is also reported without graphistry-2255. The primary, its thresholds and the guard do not change.

## Part B before the result is read (2026-12-26; the user agreed to part B at the list-price forecast of about $3.1 for everything)
Same audit (`data/duel48h_audit.py`): clean. Two Claude Code trials ended on the 1 h limit (graphistry-2386, crosstl-3771) and one took 1,496 s
(iceberg-4280): whole test suites, stopped by its own background time limit, and `sleep` calls. No fault of the bench, so they stay in (valid by the rule).
In locating them the agent times of the 5 tasks of job c02 were seen (KaroX/Claude Code s: 46/51, 853/3602, 65/3602, 237/40, 36/1496); no solves.
**Added sensitivity checks, all against KaroX, fixed before the rest is read:** the time ratio without these three tasks, and the median of the ratios.

## Result (2026-12-26, runs 51913254406 and 51927263656, all 66 pairs valid, read once): FASTER; the guard holds, final_check stays the default
| KaroX dev48 / Claude Code 2.1.353, Haiku 5.5 | |
|---|---|
| **agent time (primary)** | **0.55 [0.41, 0.72]**; total 8,315 s vs 23,385 s; median 0.75; KaroX faster in 45 of 66 |
| solves | 46 vs 43 (+3, 95 % [-2, +8]): level |
| CPU, peak memory (57 pairs with stats) | 0.42, 0.30 |
| model calls, output tokens | 0.95, 1.01 |
| list price, typical task | 0.83 [0.73, 0.96] |
| list price, total | **$1.30 vs $1.04: KaroX dearer** |
- The three sensitivity checks: without graphistry-2255 0.55 [0.41, 0.71]; without the three longest Claude Code trials 0.62 [0.48, 0.79]; median 0.75.
- Descriptive: the lead comes from tasks with long test suites. Where Claude Code needs at most 120 s (36 tasks) the time is level: 0.94 [0.78, 1.13] (this
  cut is on the rival's time and so leans against KaroX). Part A 0.60, part B 0.51.
- The dearer total is one task: graphistry-2255, 42 KaroX calls over 100,000 tokens (up to 184,000), where Haiku 5.5 costs five times as much: $0.51, $0.14
  without the step. Claude Code never went over 90,000 on these tasks. The eval script's own cost ratio (0.70) does not know this step.
- Spend: $2.35 by the list, $2.41 with the smoke. Claude Code's own cost report for part A equals ours by the list ($0.565).
- final_check: used in 66 of 66 trials, 85 calls; calls over 100 s: 2,401 s in final_check, 240 s in bash.

## Blind review 2026-12-26 (Gemini Neon, high, $0; 41 pairs both solve; `duel48h_unblind.py`, `duel48h_review/`)
- KaroX better 24, Claude Code better 14, equal 3. Mean mergeable 8.0 vs 7.4: **+0.61 [+0.05, +1.17]**. X chosen 20 times, Y 18.
- One pair is a Claude Code trial cut at the time limit with debug code left in: without it +0.50 [-0.07, +1.02].
- Patches with a test file: KaroX 41 of 41, Claude Code 24 of 41. **On the 24 pairs where both added tests: 0.00 [-0.75, +0.79].** The lead is the tests, the code
  itself is level. In December's duels (dev6, before the regression-test rule) the same review gave -0.56.
- One reviewer model; the scores of two reviews are not directly comparable.
