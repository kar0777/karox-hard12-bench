You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

`isort: skip` not working when futures imports are present

## Bug summary
`isort: skip` seems to not work when there is a futures imports are present.


## Reproducible example

Running `isort test.py` on this example works well. No changes are made.

```python
# test.py
from foo import bar  # isort: skip
from bar import baz

baz + bar
```

When modifying the file to include a futures import:

```python
from __future__ import annotations

from foo import bar  # isort: skip
from bar import baz

baz + bar
```

isort now moves the marked import to the bottom.

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything, and reports:

- isort/parse.py file_contents: future_split_index is set to len(out_lines) right after the FIRST line of a skipped import, ignoring its continuation lines. Input: `from __future__ import annotations`, blank, `from foo import (  # isort: skip`, `    bar,`, `)`, `from bar import baz`. `    bar,` and `)` are appended to out_lines after the recorded index, so sorted_imports inserts `from bar import baz` between `from foo import (` and `    bar,`, producing a syntax error. The split index must lie after the whole skipped statement (closing parenthesis / backslash continuations).

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
