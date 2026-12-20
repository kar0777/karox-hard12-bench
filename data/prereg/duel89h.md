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
