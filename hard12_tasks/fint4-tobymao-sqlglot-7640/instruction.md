You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Sqlite ParseError: Invalid expression / Unexpected token. for WINDOW

## Fully reproducible code snippet
When I'm trying to parse the query below, a error occurs:
```python
import sqlglot
sql = """SELECT 1 WINDOW a AS (PARTITION BY fake_column);"""
ast = sqlglot.parse_one(sql, read = "sqlite")
print(ast.sql())
```
error messages:
```
sqlglot.errors.ParseError: Invalid expression / Unexpected token. Line 1, Col: 17.
  SELECT 1 WINDOW a AS (PARTITION BY fake_column);
```

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything, and reports:

- sqlglot/parser.py, _parse_alias: the lookahead requires self._next.token_type in ID_VAR_TOKENS, but a quoted window name is an IDENTIFIER token, which _parse_id_var handles separately through _parse_identifier and not through that set. So `SELECT 1 WINDOW "a" AS (PARTITION BY fake_column)` in sqlite is not recognised as a window clause: WINDOW is still consumed as the alias of 1 and the original 'Invalid expression / Unexpected token' ParseError remains. Accept TokenType.IDENTIFIER as well.

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
