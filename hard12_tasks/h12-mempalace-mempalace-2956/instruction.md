You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Entity tunnels have no off-switch: 8,957 kind=entity records inflate graph_stats 20x

## What happened

`miner.py::_compute_entity_tunnels_for_wing` materializes one cross-wing tunnel per shared entity. On a palace where wings were created per mine date (e.g. `2026_06_27`, `2026_06_28`, `izvori`), this produced **8,957 `kind=entity` tunnels** whose endpoints are `entity:<name>` rooms inside wings that later ceased to exist.

Measured on a live palace (3.11.0) before cleanup:

| metric | value |
|---|---|
| records in `tunnels.json` | 9,417 |
| `kind=entity` | 8,957 (542 distinct entity names) |
| `kind=explicit` (real tunnels) | 460 |
| entity tunnels with both endpoints in live rooms | **0** |
| live `(wing, room)` pairs | 387 |

Consequences:

1. `graph_stats.explicit_tunnels` reported 9.4k instead of 460 — a 20x overstatement of the palace graph.
2. `mempalace audit` "tunnels" score and any topology metric computed over `_load_tunnels()` inherit the same inflation.
3. The mesh is a **closed world**: all 8,957 endpoints live in `entity:*` rooms in dead wings, so 0 of them are reachable from any live room. Retrieval is unaffected (verified: 50/50 top-5 hits in live rooms, 0 mesh tunnels), but every graph metric is wrong.

`mempalace tunnels prune` removes 8,882 of them (12 generic tokens, 8,847 dangling endpoints, 23 duplicate spellings) — **75 survive** because `prune` only classifies an endpoint as dangling when the *wing* is missing, and those 75 point at wings that still have a few drawers.

## What would fix it at the source

There is a config knob for topic tunnels (`topic_tunnel_min_count`) but **none for entity tunnels**, so a user cannot turn the per-entity materialization off. Suggestion:

- add `entity_tunnels` (bool, default `true` for compatibility) / `MEMPALACE_ENTITY_TUNNELS` env, checked at the top of `_compute_entity_tunnels_for_wing`;
- optionally: skip entities whose endpoint wing has no live drawers (a wing with 0 drawers cannot receive a traversal anyway).

Workaround currently in use: local patch returning 0 from `_compute_entity_tunnels_for_wing`, plus `mempalace tunnels prune`-style cleanup that retires the records into `tunnels.retired.jsonl` instead of deleting them. That patch is lost on every upgrade, which is why an upstream knob would be the real fix.

Happy to send a PR with the knob + test if that's the shape you want.

