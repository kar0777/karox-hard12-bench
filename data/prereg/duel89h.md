# Pre-registration: duel89h — KaroX dev8 (rt1) vs Claude Code on Haiku, pool8+9 (written 2026-12-20 before any run)

**Why.** KaroX dev6 vs Claude Code over 169 tasks: solves +15 [+6, +24], cost 0.65, time 1.13 [1.00, 1.28], and Neon quality -0.56 [-0.97, -0.15]. dev8 (rt1: one regression test per fix) gave +1.23 Neon against dev6, at about +14% time and +28% cost. The comparison with Claude Code is so far only indirect. This run measures dev8 against Claude Code directly, on the pool that rt1 used (dev8's solves there are known: 54 of 79).

**Arms (same job).** karox6 = wheel 6.0.0b8.dev8; claude_code. Upstream anthropic.

**Tasks.** The 79 FAIR ids of pool8+9: 321,324,327,328,331,332,337,338,340,341,342,343,347,348,349,352,355,356,358,359,361,363,366,369,372,376,379,382,384,385,390,392,393,394,395,397,398,399,403,406,410,411,416,417,420,422,424,425,428,429,430,434,438,441,442,449,450,454,455,456,460,461,463,464,466,468,470,471,474,478,479,480,481,483,484,485,486,487,490. Attempts 1, chunk 5, parallel 10. About $4.

**Validity.** As duel13h.

**Measures (descriptive).**
- Solves KaroX-CC.
- Time, cost and calls ratios; CPU and memory.
- Blind Neon review of both-solved pairs: mean mergeable KaroX-CC.
- Patches with a test file.

**Reading.** dev8 is "better than Claude Code on everything but time" if all hold: solves CI lower bound >= -2; cost upper bound < 1; Neon mean > 0 with lower bound > -0.3.

## Result 2026-12-20 (run 50587745890, 79/79 valid)

**Solves:** KaroX dev8 54 vs Claude Code 55, -1 [-5, +3].
- Only KaroX: psyclone-3468, sympy-30273.
- Only Claude Code: a2a-python-1122, vera-1007, pyjanitor-1639.
- dev6 also solved 54 of these tasks in rt1, so this pool shows no solve lead for either version.

**Cost and resources (KaroX / Claude Code):**
- Time **1.44 [1.22, 1.71]**.
- Cost 0.78 [0.69, 0.87]. Calls 1.06. CPU 1.12. Peak memory 0.30.
- Model latency: KaroX 2,754 s vs Claude Code 2,385 s. The time gap is KaroX's test runs (12,171 s) and job_output waits (4,329 s).

**Blind Neon review** (52 both-solved pairs, D:/review-d89-neon and D:/review-d89b-neon): KaroX better 36, Claude Code 13, tie 3. KaroX-CC **+1.04 [+0.50, +1.54]**. Patches with a test file: KaroX 50 of 52, Claude Code 24 of 52.

**Reading by the pre-registered rule: not met.** Quality and cost pass. Solves are not met: the CI lower bound is -5, against a required >= -2.

With dev8, KaroX's patch quality goes from -0.56 behind Claude Code (dev6) to +1.04 ahead. Cost is still about 22% lower and memory about 70% lower. Two things remain open: KaroX is clearly slower (1.44 here), and on this pool it has no solve lead.
