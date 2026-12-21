# rerun_audit ($0, 2026-12-21) — where KaroX's extra test time goes (Haiku duels duel89h + duel1012h, 164 pairs)

Script: data/rerun_audit.py (test runs classified by what happened since the previous test run).

| class | KaroX | Claude Code | KaroX extra |
|---|---|---|---|
| first test run | 0.76 h | 0.46 h | +0.30 |
| after a code change | 1.61 h | 1.16 h | +0.45 |
| git stash baseline | 1.98 h (215) | 0.95 h (107) | +1.03 |
| no change, previous run green | 1.82 h | 2.03 h | -0.21 |
| no change, other | 0.30 h | 0.08 h | +0.22 |
| total | 6.47 h | 4.68 h | +1.79 |

- Total agent time 11.2 h vs 10.9 h: the test excess (16% of time) is the ceiling for any test-time lever.
- The largest part, stash baselines, was already attacked: --baseline-check (bc71/bc73h) cut stash time to 0.55x on Haiku,
  but test time only 0.94x (the model reinvests); P2 prompt line made it worse. tc1h (dev9, rt1 prompt) shows 1.7 stash
  runs per trial vs 1.3 in the duels: the regression-test prompt raises stash use.
- Test map (whole-suite runs after an edit): ceiling 0.77 h, realistic 2-3%: below the ±15% time noise. Not built.
- Conclusion: no single test-time harness lever can reach a measurable time win; do not run further test-time A/Bs.
