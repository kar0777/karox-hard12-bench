# cache0 — $0 probe: harness cache for unchanged test re-runs (2026-12-19)

Idea: serve a test command's saved output when the same test core (no cd/timeout prefix, no pipe filter) already ran with no edit in between. Never tried (PROGRESS.md deferred only a failure diff between runs).
Upper bound from logs (`cache_audit.py`): duel13h 325 of 11,193 test s (7 hits), ts1 702 of 22,812 (27), fg3h 776 of 22,550 (28): about 3%.
Verdict: NO-GO. The re-runs change the selection (-x, another filter, baseline after git stash), so a cache rarely applies.
