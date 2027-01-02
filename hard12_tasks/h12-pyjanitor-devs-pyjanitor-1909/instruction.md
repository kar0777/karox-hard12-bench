You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

fill_missing_timestamps drops rows whose timestamps are not on the frequency grid

## Brief Description

`fill_missing_timestamps` drops every row whose timestamp is not on the frequency grid. The function gives no error or warning. The docstring says that the function returns the DataFrame unmodified when no timestamp is missing.

## System Information

- Operating system: Windows
- Python version (required): 3.13
- pyjanitor: `dev` at 7b0c470, pandas 3.1.2

## Minimally Reproducible Code

```python
import pandas as pd
import janitor.timeseries as jt

index = pd.to_datetime(["2020-01-01 00:00", "2020-01-01 00:30", "2020-01-01 01:00"])
df = pd.DataFrame({"v": [1, 2, 3]}, index=index)
print(jt.fill_missing_timestamps(df, "1h"))
```

The function builds `pd.date_range(first, last, freq="1h")` and calls `df.reindex` on it. `reindex` keeps only rows whose timestamp equals a grid point. The 00:30 row has no grid point, so it disappears from the result. No grid timestamp is missing in this example, so the docstring promises the input back unmodified.

Other inputs lose rows the same way. Index 00:00, 00:30, 02:00 with `"1h"` returns 00:00, 01:00 (NaN), 02:00. Monday dates with `"W"` (Sunday anchor) return an all-NaN frame. Month-start dates with `"ME"` return an all-NaN frame.

## Error Messages

There is no error. Output of the example above:

```
                     v
2020-01-01 00:00:00  1
2020-01-01 01:00:00  3
```

Expected: the 00:30 row is kept, or the function raises `ValueError` that names the number of off-grid timestamps and the first one. Raising is the option that keeps the returned index contiguous, as the `Returns` section describes.

