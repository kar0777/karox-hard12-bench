You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

length_sort with native sort order puts a longer import first

`isort.code` with `length_sort=True` and `sort_order="native"` returns `import bbbbbbbbbb` before `import a`.

The length is written with `str(len(...))`, so a native sort treats `10` as coming before `1`. The default `sort_order="natural"` still orders by length. `from z import bbbbbbbbbb, a, bb` comes back with the long name first as well.

Expected: shorter imports first in both sort orders. `import a`, then `import bb`, then `import bbbbbbbbbb`.
