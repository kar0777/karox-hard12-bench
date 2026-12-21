# Why KaroX trails Claude Code on Haiku time ($0 analysis, 2026-12-21)

Data: duel89h + duel1012h, 164 paired tasks, Haiku 5.5 (KaroX dev8 / dev6 vs Claude Code). Scripts: gap_audit.py, test_scope_audit.py.

- Total agent time is nearly equal: KaroX 11.2 h, Claude Code 10.9 h. KaroX solves 115 vs 105.
- By task length (Claude Code's time):
  - < 3 min, 121 tasks: geo KaroX/CC 1.50; median 93 s vs 66 s (tests 42 vs 24 s, model 36 vs 29 s); sum 4.7 h vs 2.6 h; solves 87 vs 80.
  - 3-8 min, 21 tasks: geo 0.93; solves 14 vs 11.
  - > 8 min, 22 tasks: geo 0.57 (KaroX faster); sum 4.7 h vs 6.5 h; solves 14 vs 14.
- The geo-mean time loss is the short tasks: one extra test run per task (median 4 vs 3) and a few whole-suite runs where Claude Code ran one file (faststream-2876 20 min of tests vs 0.5; pydicom-2361 18 vs 0.5; pipecat-5760 14 vs 0.3).
- Test invocations: KaroX 1289 vs 954 (+35%), commands with several runs 331 vs 181, `git stash` baselines 214 vs 106. Per scope KaroX spends more: whole-suite 2.28 h vs 1.51 h, single file 2.41 h vs 1.62 h.
- Not causes: startup (3.0 s vs 3.3 s to first request), final summary length (618 vs 622 tokens), output tokens per task (median 7.3k both), calls per task (14 vs 15).
