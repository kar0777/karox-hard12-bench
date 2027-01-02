You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

[BUG] `check_column` can't handle generator type `column_names`

# Brief Description

<!-- Please provide a brief description of your bug. Do NOT paste the stack trace here. -->

The map-like generator type of `column_names` could only use once.
The `check_column` consumes `column_names` data.
So `column_names` would be empty for the next steps.

_Originally posted  in https://github.com/pyjanitor-devs/pyjanitor/pull/1014#discussion_r803239163_

# Minimally Reproducible Code

<!-- If you provide minimal code that reproduces the problem, this makes it easier for us to debug what's going on.

Minimal code should be trivially copy/pastable into a Python interpreter in its entirety. Be sure to include imports.
-->

```python
>>> import pandas as pd
>>> import janitor

>>> df = pd.DataFrame(columns=range(2))
>>> columns_range = range(2)
>>> janitor.utils.check_column(df, columns_range)
>>> columns_range
range(0, 2)

>>> columns_map = map(lambda x: x, range(2))
>>> janitor.utils.check_column(df, columns_map)
>>> <map at 0x1635c76d2e0>
>>> list(columns_map)
>>> []
```
