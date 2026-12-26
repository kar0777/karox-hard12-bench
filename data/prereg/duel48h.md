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
