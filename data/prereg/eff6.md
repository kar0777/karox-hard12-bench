# Pre-registration: eff6 - what drives KaroX's huge reasoning calls ($0, FreeInference, after kxc13)

Written 2026-12-16 before any call.

**Observation (codex12, GLM-5.3-Flash, same reasoning_effort=max for both arms):** visible output per call is equal (KaroX 153, Codex 149 tokens), reasoning per call is 3.5x (519 vs 149). KaroX has 163 calls with >= 2k reasoning tokens (56% of its reasoning), Codex 6, max 3.8k; KaroX up to 22k-33k. Huge calls follow reading code and usually end in another read; the texts are design deliberation ("every consumer", "Hmm... wait", guessing the upstream fix). The earlier probe (eff_probe, 24 random states) found no prompt effect, but it did not sample these states.

**States.** From codex12 KaroX sessions: assistant turns whose recorded reasoning was >= 5,000 tokens (approx. >= 15,000 chars). 20 states, at most 2 per task, seed 16. The request is rebuilt exactly as eff_probe does (KaroX tools, history with full reasoning).

**Conditions, 2 samples each:**
- A: as shipped (KaroX base prompt). Control: selection on a huge outcome regresses to the mean, A measures that.
- B: Codex's base prompt instead of KaroX's.
- C: KaroX prompt without the two lines "Read the relevant code, its callers, ..." and "Fix the cause, not only the reported example, where every affected input passes through ...".

**Primary.** Reasoning tokens per call, geometric-mean ratio B/A and C/A over states (bootstrap 10,000, seed 12). A ratio counts only if the upper bound < 0.8. Also: share of A resends that are huge again (>= 5k): if small, the tail is mostly sampling noise.

**Decision.** If C/A < 0.8 (upper bound): a prompt change becomes a candidate, tested live on held-out tasks under its own prereg (solves must not fall). If only B/A: look for the responsible part of Codex's prompt. If neither and A resends are rarely huge: the tail is noise; next candidate is a runtime mechanism (e.g. a reasoning budget), not the prompt.

## Addendum 2026-12-16 06:50 UTC, before any call: lane Dahl instead of FreeInference

kxc13 holds the 1-concurrent FreeInference key for ~1.5 days, and a side probe there would starve Codex. The probe therefore runs on Dahl (same model GLM-5.3-Flash, GitHub only, workflow eff6.yml, script scripts/eff6_dahl.py, requests prebuilt in probes/eff6_states.json.gz), 3 samples per state and condition. Dahl cuts every reply at 8,192 output tokens, so reasoning is censored there: the primary uses reasoning characters of the streamed reply (cap applies equally to A, B, C) and reports the share of replies that hit the cap. Thresholds and decision rule unchanged.

## Result 2026-12-16 (run 49731173369, Dahl; first attempt 49729247906 lost to 429s)

164 of 180 replies (some Dahl keys ran out of token quota, HTTP 402), all 20 states covered; no 8,192 cap seen (max 12,441 reasoning tokens). Script `data/eff6_eval.py`.
- A (as shipped) resends: mean 2,434, median 1,585 reasoning tokens; only 18% huge (>= 5k) again, although every state was selected for a huge recorded reply. Within one state A ranges e.g. 929..8,075. **The tail is mostly sampling noise.**
- B/A (Codex prompt) **1.28 [1.05, 1.57]**: Codex's prompt makes it worse, not better.
- C/A (without the callers / every-affected-input lines) **0.69 [0.44, 1.04]**: upper bound > 0.8, does not count.
- **Decision (rule above):** no prompt change; next candidate is a runtime mechanism against the random tail (a reasoning budget), tested live on held-out tasks under its own prereg. C stays a weak lead.
