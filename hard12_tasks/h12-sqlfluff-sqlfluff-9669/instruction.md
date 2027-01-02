You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Formatting a block comment fixes LT02 but introduces LT05

### Search before asking

- [x] I searched the [issues](https://github.com/sqlfluff/sqlfluff/issues) and found no similar issues.


### What Happened

With `max_line_length = 150`, the comment starts at 148 characters. `sqlfluff format` adds four spaces to fix LT02, leaving a 152-character line and an unfixable LT05.

### Expected Behaviour

I’d expect formatting not to introduce a new line-length violation.

### Observed Behaviour

Before formatting, line 3 has LT02 but no LT05. After formatting, LT02 is gone and LT05 appears instead. Running `format` again leaves the line unchanged.

```text
Before: L:   3 | P:   1 | LT02 | Expected indent of 4 spaces. [layout.indent]
After:  L:   3 | P:   5 | LT05 | Line is too long (152 > 150). [layout.long_lines]
```

This happens with both the Rust and Python parsers.

### How to reproduce

Save this as `comment.sql` next to the `.sqlfluff` below. Line 3 starts in column 1 (29 copies of `word ` followed by `end`).

```sql
WITH src AS (
    /*
word word word word word word word word word word word word word word word word word word word word word word word word word word word word word end
    */
    SELECT 1 AS x
)

SELECT * FROM src
```

```sh
sqlfluff lint --rules LT02,LT05 comment.sql
sqlfluff format comment.sql
sqlfluff lint --rules LT02,LT05 comment.sql
```

### Dialect

Databricks

### Version

`sqlfluff, version 4.6.1` with `sqlfluffrs` 4.6.1 (Python 3.12.15, Linux x86_64). Also reproduced on 4.2.1 with `sqlfluffrs` 4.2.1.

### Configuration

```ini
[sqlfluff]
dialect = databricks
templater = raw
use_rust_parser = True
max_line_length = 150
```

### Are you willing to work on and submit a PR to address the issue?

- [ ] Yes I am willing to submit a PR!

### Code of Conduct

- [x] I agree to follow this project's [Code of Conduct](https://github.com/sqlfluff/sqlfluff/blob/main/CODE_OF_CONDUCT.md)

