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

- parsers/snowflake.py, _build_trunc: input_type_preserved is set only if the argument is already temporal at parse time. For `TRUNC(d, 'MONTH')` with d a column, build_trunc returns DateTrunc because the unit is text, but d is untyped then, so the flag is never set. After annotate_types with schema d DATE, DuckDB datetrunc_sql still emits plain DATE_TRUNC('MONTH', d), a TIMESTAMP. DATE_TRUNC('MONTH', d) does get the cast. Set the flag for every DateTrunc; the generator already checks the type.
- parsers/snowflake.py, _date_trunc_to_time: `DATE_TRUNC('HOUR', d)` where d is a DATE column (not a literal CAST) becomes TimestampTrunc, and the flag is set for TimestampTrunc only when the unit is a date unit. Even after annotate_types marks d as DATE, DuckDB timestamptrunc_sql emits DATE_TRUNC('HOUR', d) without a cast, giving a TIMESTAMP. The issue explicitly requires a time part on a known DATE to return DATE: CAST(DATE_TRUNC('HOUR', d) AS DATE).

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
