You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Bug: graph-based resolution fails when dependency has new parent or different req_type

## Problem

In repeatable build mode (`bootstrap --previous-bootstrap-file`), fromager falls back to PyPI for packages that exist in the previous graph when they are encountered via a new parent or a different `req_type`. This causes newer versions to be built instead of reusing the pinned versions from the graph.

## Root Cause

`RequirementResolver._resolve_from_graph()` performs a parent-specific, req_type-specific lookup in the previous graph. When either condition doesn't match, it returns `None` and the caller falls back to PyPI:

1. **New parent**: A dependency exists in the graph under parent A, but is first encountered via parent B (not in the graph). The lookup searches for B's outgoing edges — finds nothing — returns `None`.

2. **Different req_type**: A dependency exists as a `build-system` edge but is now encountered as an `install` edge (or vice-versa). `get_outgoing_edges()` filters by exact `req_type` — misses the match — returns `None`.

## Real-World Example

From a build pipeline:

- Previous graph: `setuptools-scm==9.2.2 --[install]--> packaging==25.0`
- New bootstrap adds `wheel` (not in prev graph), which requires `packaging>=24.0`
- Graph lookup for `packaging` under parent `wheel` fails → PyPI fallback → `packaging==26.0`
- Result: two versions of `packaging` (25.0 and 26.0) built in the same run

Same pattern caused duplicate `maturin` versions (1.11.5 and 1.12.6).

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything, and reports:

- src/fromager/requirement_resolver.py, _resolve_from_graph: the fallback runs only when the parent/req_type lookup found no candidates, not when those candidates fail the requirement. Example: previous graph has A --install--> packaging 25.0 and B --install--> packaging 26.0; A now requires packaging>=26. The first lookup yields [25.0], the fallback is skipped, resolving returns None and the caller goes to PyPI, possibly building 26.1. It should try the exact candidates first and, if none satisfies the requirement, search all graph edges and reuse 26.0.

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
