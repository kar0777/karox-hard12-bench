# Pre-registration: xdist1 — can KaroX make long test runs fast without the model noticing? ($0, written 2026-12-19 before any run)

**Why.** duel13h (Haiku): KaroX/Claude Code time 1.19; the model is 20% of KaroX's time, test commands and waits ~75%, and the gap is whole-suite runs of large projects (>180 s: 16 KaroX runs, 4,907 s, vs 1 for CC). Four earlier prompt/limit attempts to make the model run fewer tests failed (speed T, dev55, wait30, dev57). New idea, never tried: the harness runs a pytest selection on all cores (pytest-xdist from KaroX's own files, `--dist loadfile`) and reruns failures serially, so results stay exact.
**Probe.** 12 duel13h tasks with a long KaroX pytest run; the clean pytest part of the slowest command (probes/xdist1/cmds.json), on the original repo, serial vs `-n 4 --dist loadfile`, in the real task image on a 4-core GitHub runner. Workflow xdistprobe.yml.
**Go if** the summed time ratio parallel/serial <= 0.6 on tasks where both runs finished, and the pass/fail counts agree (or differ only by tests that also fail serially) in >= 10 of 12. Otherwise no-go: the idea is dropped.

## Result 2026-12-19 (run 50530400612)
| task | serial s | 4 workers s | counts |
|---|---|---|---|
| vera-287 | 88 | 70 | same |
| qwenpaw-8100 | 156 | 88 | same |
| copier-2548 / 2591 / 2646 (xdist already in project) | 115 / 158 / 147 | 170 / 212 / 200 | same (parallel SLOWER) |
| graphistry-2433 | 885 | 397 | +1 failed in parallel |
| hermes-9346 | 135 | 57 | +1 failed in parallel |
| pipecat-4301 | 48 | 23 | same |
| pypsa-2226 | 811 | 345 | same |
| uxarray-1478 | 170 | 19 | same |
| uxarray-1918 | 3 (collection errors) | 127 | serial broke, parallel ran |
| nicegui-6543 | 791 | 214 | +3 errors in parallel |
Summed time (11 tasks with a real serial run): 3,504 s -> 1,798 s, **ratio 0.51** (speed bar <= 0.6 met). Counts agree in **8 of 12** (bar >= 10 NOT met): parallel added failures/errors in graphistry, hermes, nicegui (the planned serial rerun of failures was not part of this probe) and uxarray-1918 is an anomaly. **Verdict by the rule: NO-GO** for "plain -n 4". Observed: big wins on the long suites (pypsa 2.3x, nicegui 3.7x, graphistry 2.2x), losses on copier (1.4x slower).
