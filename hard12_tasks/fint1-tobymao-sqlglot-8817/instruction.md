You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Snowflake -> DuckDB: DATE_TRUNC on a DATE returns a TIMESTAMP

**Fully reproducible code snippet**

`DATE_TRUNC` on a `DATE` returns a `DATE` in Snowflake but a `TIMESTAMP` in DuckDB, and the Snowflake to DuckDB transpilation passes the call through unchanged. Checked on `main` (feb0e08) with DuckDB 2.0.0:

```python
import duckdb, sqlglot

sql = sqlglot.transpile("SELECT DATE_TRUNC('MONTH', CAST('2024-05-09' AS DATE))", read="snowflake", write="duckdb")[0]
print(sql)  # SELECT DATE_TRUNC('MONTH', CAST('2024-05-09' AS DATE))

con = duckdb.connect()
print(con.execute(sql).fetchall(), con.description[0][1])
# [(datetime.datetime(2024, 5, 1, 0, 0),)] TIMESTAMP
```

On Snowflake the same query returns `datetime.date(2024, 5, 1)` as a `DATE` (checked on a live account, 10.38). The same applies to `TRUNC(<date>, 'MONTH')`, and to a time part on a date: `DATE_TRUNC('HOUR', <date>)` returns the date unchanged as a `DATE`.

Expected, when the argument is known to be a `DATE`: `SELECT CAST(DATE_TRUNC('MONTH', CAST('2024-05-09' AS DATE)) AS DATE)` or equivalent.

**Official Documentation**

- Snowflake DATE_TRUNC: "The returned value is the same type as the input value." https://docs.snowflake.com/en/sql-reference/functions/date_trunc
- DuckDB `date_trunc(part, date)` returns `TIMESTAMP`: https://duckdb.org/docs/stable/sql/functions/date

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything, and reports:

- sqlglot/parsers/snowflake.py, _date_trunc_to_time: for DATE_TRUNC('HOUR', d) with schema-annotated DATE column d, TimestampTrunc omits input_type_preserved since 'HOUR' is not a date unit, so DuckDB emits DATE_TRUNC('HOUR', d) returning TIMESTAMP instead of DATE.
- sqlglot/parsers/snowflake.py, _build_trunc: for TRUNC(d, 'MONTH') with schema-annotated DATE column d, input_type_preserved is only set if d is typed at parse time, so after annotate_types DuckDB emits DATE_TRUNC('MONTH', d) returning TIMESTAMP instead of DATE.
- sqlglot/generators/duckdb.py, timestamptrunc_sql: for DATE_TRUNC('MONTH', DATE_FROM_PARTS(2024, 5, 9)) or DATE_TRUNC('MONTH', CURRENT_DATE) via transpile without annotate_types, timestamp.is_type(*TEMPORAL_TYPES) is false, so DuckDB omits CAST(... AS DATE) and returns TIMESTAMP instead of DATE.

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
