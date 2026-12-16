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
