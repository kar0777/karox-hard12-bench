You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Snowflake: OBJECT_CONSTRUCT_KEEP_NULL fails to parse a condition as a value (IS NOT NULL, =)

In the Snowflake dialect, `OBJECT_CONSTRUCT_KEEP_NULL` fails to parse when a value is a condition, such as `col IS NOT NULL` or `col = 1`. The same arguments parse with `OBJECT_CONSTRUCT`. Snowflake accepts both.

Checked on main (5faf382).

**Fully reproducible code snippet**

```python
import sqlglot

sqlglot.parse_one("SELECT OBJECT_CONSTRUCT('a', x, 'b', y IS NOT NULL) FROM t", read="snowflake")
# OK

sqlglot.parse_one("SELECT OBJECT_CONSTRUCT_KEEP_NULL('a', x, 'b', y IS NOT NULL) FROM t", read="snowflake")
# ParseError: Invalid expression / Unexpected token

sqlglot.parse_one("SELECT OBJECT_CONSTRUCT_KEEP_NULL('b', y = 1) FROM t", read="snowflake")
# ParseError: Invalid expression / Unexpected token

sqlglot.parse_one(
    "SELECT TO_JSON(OBJECT_CONSTRUCT_KEEP_NULL('a', x, 'b', y IS NOT NULL, 'c', z, 'd', w)) AS r FROM t",
    read="snowflake",
)
# ParseError: The number of provided arguments (5) is greater than the maximum number of supported arguments (4)
```

Expected: all of them parse, for example `SELECT OBJECT_CONSTRUCT_KEEP_NULL('a', x, 'b', NOT y IS NULL) FROM t`. Wrapping the value in brackets works around it.

**Cause**

`OBJECT_CONSTRUCT_KEEP_NULL` goes through `_parse_object_construct_keep_null` → `_parse_json_object` → `_parse_json_key_value`, which reads the value with `self._parse_bitwise()` (`parser.py`, `_parse_json_key_value`). That stops before `IS`, `=` and other comparisons, so the next token is unexpected. Inside a bigger expression, the parser recovers in the wrong place and reports the misleading argument-count error above.

A fix could parse the Snowflake form's values with `_parse_assignment()`, or read the arguments as a plain CSV of expressions, as `OBJECT_CONSTRUCT` does, and pair them into `JSONKeyValue`. I haven't checked whether other `JSON_OBJECT` dialects rely on `_parse_bitwise` stopping there.

**Official Documentation**

- https://docs.snowflake.com/en/sql-reference/functions/object_construct_keep_null

(Found and narrowed down with Claude, an LLM. The snippets above were run on main as shown.)

