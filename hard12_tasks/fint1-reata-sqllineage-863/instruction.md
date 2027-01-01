You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Column lineage for UNION [ALL] BY NAME matches columns by position instead of by name

**Describe the bug**
* `UNION [ALL] BY NAME` (Snowflake, DuckDB, BigQuery) and `UNION ALL CORRESPONDING` (BigQuery) combine queries by column name, not by position. sqllineage treats them like a plain `UNION ALL` and maps the columns of the second query by position, so the column lineage is wrong whenever the queries list their columns in a different order.

**SQL**
```sql
INSERT INTO tgt
SELECT a, b FROM t1
UNION ALL BY NAME
SELECT b, a FROM t2;
```

**To Reproduce**
```shell
sqllineage -f test.sql --dialect=snowflake -l column
```
```
<default>.tgt.a <- <default>.t1.a
<default>.tgt.a <- <default>.t2.b
<default>.tgt.b <- <default>.t1.b
<default>.tgt.b <- <default>.t2.a
```

The output is the same with `--dialect=duckdb` and `--dialect=bigquery`, with `UNION BY NAME` (Snowflake, DuckDB), and with `UNION ALL CORRESPONDING` (BigQuery).

**Expected behavior**
```
<default>.tgt.a <- <default>.t1.a
<default>.tgt.a <- <default>.t2.a
<default>.tgt.b <- <default>.t1.b
<default>.tgt.b <- <default>.t2.b
```

From the Snowflake docs (https://docs.snowflake.com/en/sql-reference/operators-query), columns with the same name are matched, the queries may have a different number of columns, and the result columns are the unique column names from left to right (a column that only appears in a later query is added at the end, and is NULL for the rows of the other queries). DuckDB (https://duckdb.org/docs/stable/sql/query_syntax/setops#union-all-by-name) behaves the same way.

**Python version (available via `python --version`)**
 - 3.10.20

**SQLLineage version (available via `sqllineage --version`):**
 - 1.5.9 (also reproduced on master at 81909d9, sqlfluff 4.4.0)

**Additional context**
With `SELECT *` in the queries and a metadata provider, the expanded columns are also matched by position.

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything, and reports:

- sqllineage/core/parser/__init__.py, SourceHandlerMixin.end_of_query_cleanup: on INSERT INTO tgt (x, y) SELECT a, b FROM t1 UNION ALL BY NAME SELECT b, a FROM t2, t1 maps to tgt.x,tgt.y while t2 skips write_columns, mapping to tgt.a,tgt.b instead.
- sqllineage/core/parser/sqlfluff/extractors/cte.py, CteExtractor.extract: for SELECT * FROM c1 UNION ALL BY NAME SELECT * FROM c2 over CTEs c1(a,b) and c2(b,a), expand_wildcard runs with by_name=False, mapping c2.b->tgt.a and c2.a->tgt.b positionally.
- sqllineage/core/holders.py, SubQueryLineageHolder._replace_wildcard: on INSERT INTO tgt (x, y) SELECT * FROM t1 UNION ALL BY NAME SELECT * FROM t2 (with t1(a,b), t2(b,a) metadata), by_name=True disables positional target mapping, creating tgt.a,tgt.b instead of mapping to tgt.x,tgt.y.

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
