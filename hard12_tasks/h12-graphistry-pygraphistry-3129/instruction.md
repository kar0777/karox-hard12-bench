You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

[BUG] GFQL: predicates in the filters of call() steps do not survive JSON

### Describe the bug

A predicate in the filter of a `call()` step does not survive JSON, in either direction. `n()` and `e_forward()` do convert theirs.

- **Reading:** the `where_rows` example of `docs/source/gfql/spec/wire_protocol.md` matches no rows, without an error.
- **Writing:** `to_json()` keeps the Python object, so `json.dumps()` raises, and `gfql_remote()` cannot send the query.

It affects `where_rows`, `filter_nodes_by_dict`, `filter_edges_by_dict` and the three `*_match` filters of `hop`.

### To reproduce

```python
import json, pandas as pd, graphistry
from graphistry import n, ge
from graphistry.compute import rows, where_rows
from graphistry.compute.ast import from_json
from graphistry.compute.chain import Chain

g = graphistry.nodes(pd.DataFrame({"id": [1, 2], "score": [40, 60]}), "id").edges(pd.DataFrame({"s": [1], "d": [2]}), "s", "d")

wire = {"type": "Call", "function": "where_rows", "params": {"filter_dict": {"score": {"type": "GE", "val": 50}}}}
print(g.gfql([n(), rows(), from_json(wire)])._nodes["id"].to_list())
print(g.gfql([n(), rows(), where_rows({"score": ge(50)})])._nodes["id"].to_list())
print(json.dumps(Chain([n(), rows(), where_rows({"score": ge(50)})]).to_json()))
```

### Expected behavior

`[2]` twice, then JSON.

### Actual behavior

On `develop` at ef2f21e5:

```
[]
[2]
TypeError: Object of type GE is not JSON serializable
```

### Environment

Python 3.12.12, macOS arm64, pandas 3.1.2. The filters of `hop`, `filter_nodes_by_dict` and `filter_edges_by_dict` do the same on Polars 2.2.0.

### Cause and plan

`ASTCall.to_json()` and `ASTCall.from_json()` pass `params` through as they are.

I'm working on this. Plan: convert `filter_dict`, `source_node_match`, `edge_match` and `destination_node_match` in both methods with the helpers `n()` and `e_forward()` use, with a test per call on every engine. The fix is ready, and I'll open a pull request that links here.

