You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

`rs_nth_root` drops terms below the requested precision

`rs_nth_root` drops terms below the requested precision in these two examples:

```python
from sympy import QQ
from sympy.polys.puiseux import puiseux_ring
from sympy.polys.ring_series import rs_nth_root, rs_series_inversion

R, x = puiseux_ring("x", QQ)
p = x + x**2

print(rs_nth_root(p, -1, x, 3).as_expr())
print(rs_series_inversion(p, x, 3).as_expr())
print(rs_nth_root(x**4 + x**5, 2, x, 3).as_expr())
```

Actual output:

```text
-1 + 1/x
-x**2 + x - 1 + 1/x
0
```

The reciprocal should include `x - x**2`, as `rs_series_inversion` does. The square root should return `x**2` at precision 3.

<img width="1185" height="595" alt="Image" src="https://github.com/user-attachments/assets/7239c27e-a11c-4e83-8815-ced402a87c85" />

Reproduced locally without modifying source files:

```text
SymPy version: 1.15.0.dev
Git commit: a23073ee516bbf60863dc8b82a8446b15e6348f4
sympy.__file__: C:\Users\HP\GSOC\sympy\sympy\__init__.py



```

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything and without seeing the rest of the project, and names what is most likely wrong, if anything is:

- Unseen rs_nth_root logic may mishandle rational QQ precision in helpers or prec <= 0 cases (e.g. negative n with prec=0, or non-unit constant term).

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
