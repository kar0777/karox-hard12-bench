# Pre-registration: duel12g2 — replay of duel12g on the current KaroX build ($0)

Written 2026-12-11 before the run.

**Why:** across all runs, the current KaroX build has no measured deficit. The stealth runs were a tie on solves, on the TB-style slice and on agent time (KaroX/OpenCode wall 0.81-1.03 in clean same-job runs). The only speed deficits come from older builds on other models: Haiku pool11, dev70, 1.24x; GLM duel12g, dev78, 1.41x. This run repeats duel12g with the current build to see whether the GLM speed gap is still there.

**Setup** (identical to duel12g except the builds):
- Tasks: the same 36 FAIR ids of the pool12 holdout (`night_tasks.txt` numbers): 704 705 707 716 725 726 730 731 734 737 742 743 745 748 753 755 758 768 771 773 774 775 776 778 782 784 788 792 793 796 797 802 804 805 806 810.
- Arms side by side in one job: `karox6+opencode_v2+claude_code`.
- Lane: upstream `dahl2` (GLM-5.3-Flash). Claude Code goes through the `claude-haiku-5-5` alias.
- Run settings: attempts 1, parallel 6. That is 6 jobs of 6 tasks and 18 agents at once. duel12g overloaded the lane at 36; its re-run at 12 was clean.
- Builds:
  - KaroX: wheel `karox6-6.0.0b3.dev5`, identical to main 4e1c76e except the version string, with shipped defaults.
  - OpenCode and Claude Code: the versions the workflow installs today, recorded from the logs.

**Validity:**
- The trio_report.py rule applies: a task counts only if all three arms are valid.
- A voided task (provider 429 exhaustion or a mid-retry death) is re-run once.

**Primary: speed.** The measure is the KaroX/OpenCode agent wall time, as a geometric-mean ratio per valid task, with a 95% bootstrap CI over tasks (10,000 resamples, seed 12).
- CI lower bound > 1.0: the GLM gap is still there. Next step: step-count analysis (edit loop, probe-script size) and a mechanical fix judged on a fresh holdout.
- CI upper bound ≤ 1.10: the gap is closed on GLM. Stop speed work.
- Otherwise: inconclusive. Run 2 more attempts only on tasks where the arms' wall times differ by more than 1.5x.

**Secondary** (reported, not decisive):
- Solve rate per task with a bootstrap CI. A lead or loss counts only if the CI excludes 0; a single attempt is expected to be a tie.
- KaroX/Claude Code wall time.
- Model calls, tokens, CPU and peak memory.
