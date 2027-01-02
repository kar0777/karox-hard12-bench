You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Delete still drops NaN rows from files that have no NaN counts

### Apache Iceberg version

main (development)

### Please describe the bug 🐞

follow up to #4130

#4401 made the writer record nan counts so files written on main are fine now but `delete` still drops NaN rows from any data file that has no nan count for the column. thats every file added with `add_files` (pyarrow has no nan count in the parquet stats, see #4396) and every float or double file written by 0.12.0 or older

repro on main (ec88b1b4)

```python
import tempfile

import pyarrow as pa
import pyarrow.parquet as pq
from pyiceberg.catalog.sql import SqlCatalog

warehouse = tempfile.mkdtemp()
catalog = SqlCatalog("default", uri=f"sqlite:///{warehouse}/catalog.db", warehouse=f"file://{warehouse}")
catalog.create_namespace("default")

schema = pa.schema([("id", pa.int64()), ("v", pa.float64())])
pq.write_table(pa.table({"id": [1, 2, 3], "v": [1.0, float("nan"), 2.0]}, schema=schema), f"{warehouse}/data.parquet")

tbl = catalog.create_table("default.t", schema=schema)
tbl.add_files([f"{warehouse}/data.parquet"])

print("nan_value_counts ", tbl.inspect.files().to_pylist()[0]["nan_value_counts"])
print("scan v < 5       ", sorted(tbl.scan(row_filter="v < 5").to_arrow()["id"].to_pylist()))
tbl.delete("v < 5")
print("left after delete", sorted(tbl.scan().to_arrow()["id"].to_pylist()))
print("operation        ", tbl.current_snapshot().summary.operation)
```

output

```
nan_value_counts  []
scan v < 5        [1, 3]
left after delete []
operation         Operation.DELETE
```

expected `[2]` after the delete. `NaN < 5` is false so the scan leaves row 2 out and the delete should keep it. instead the whole file gets dropped based on metadata and the NaN row goes with it

same thing with a table written by 0.12.0 and deleted from on main, the NaN row is gone. `>` `>=` and `<=` drop it the same way and `=` / `in` do too when all the non NaN values are the same. `overwrite` with an `overwrite_filter` goes through the same path. i see it on 0.12.0 too and on every release back to 0.7.1

the cause is still `_StrictMetricsEvaluationVisitor._can_contain_nans` in `pyiceberg/expressions/visitors.py` which treats a missing nan count as no NaN. parquet leaves NaN out of the min/max so the bounds look like `[1.0, 2.0]` and the strict evaluator returns `ROWS_MUST_MATCH`. #4401 fixed it for new files by writing the counts but that cant help files that already exist, and the add_files path has no count to read

suggested fix is to treat a missing nan count on a float or double column as unknown in `_can_contain_nans`, like the inclusive evaluator already does for a missing null count. files written on main have counts so they still get dropped by metadata. files without counts get rewritten instead which keeps the NaN rows. i have a patch with tests ready and can open a PR

### Willingness to contribute

- [x] I can contribute a fix for this bug independently
- [ ] I would be willing to contribute a fix for this bug with guidance from the Iceberg community
- [ ] I cannot contribute a fix for this bug at this time

