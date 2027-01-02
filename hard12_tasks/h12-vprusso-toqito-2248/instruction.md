You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

factor_width, is_k_incoherent, and is_absolutely_k_incoherent give wrong answers for simple inputs

### Summary
```python
import numpy as np
from toqito.matrix_props import factor_width, is_absolutely_k_incoherent, is_k_incoherent

a, b = np.array([1.0, 1, 0, 0]), np.array([0.0, 0, 1, 1])
mat = np.outer(a, a) + np.outer(b, b)  # factor width 2 by construction
print(factor_width(mat, k=2)["feasible"], is_k_incoherent(mat, 2))

rng = np.random.default_rng(5)
failures = 0
for _ in range(40):  # sums of two random rank-one terms, each supported on 3 coordinates
    mat = np.zeros((5, 5), dtype=complex)
    for _ in range(2):
        v = np.zeros(5, dtype=complex)
        v[rng.choice(5, 3, replace=False)] = rng.standard_normal(3) + 1j * rng.standard_normal(3)
        mat += np.outer(v, v.conj())
    failures += not factor_width(mat, k=3)["feasible"]
print(failures, "of 40 reported infeasible")

rho = np.diag([0.38, 0.155, 0.155, 0.155, 0.155])
print([is_absolutely_k_incoherent(rho, k) for k in range(1, 6)])

plus = np.full((4, 4), 0.25)
mat = 0.1 * np.eye(4) / 4 + 0.9 * plus  # not 3-incoherent
print([is_k_incoherent(s * mat, 3) for s in (1, 1e-4)], [factor_width(s * mat, 3)["feasible"] for s in (1, 1e-4)])
```

```
False True
34 of 40 reported infeasible
[False, True, False, True, True]
[False, True] [False, True]
```

`factor_width` should be feasible for all 41 matrices. A k-incoherent state is also (k+1)-incoherent, so the list for `is_absolutely_k_incoherent` should not go back to `False` after `True`. The last line should be `[False, False] [False, False]`.

### Cause
- `factor_width` finds support subspaces by taking the null space of one row of a basis at a time. A row that is zero up to rounding counts as full rank there, and the subspace is lost.
- `factor_width` also keeps duplicate subspaces, because `_canonical_key` hashes bytes and -0.0 differs from 0.0. For a 6 by 6 matrix with `k=3` it solves with 120 subspaces where 20 are distinct.
- `is_absolutely_k_incoherent` applies the Frobenius-norm condition only when k = 2, although it is sufficient for every larger k.
- `is_k_incoherent` and `factor_width` compare a small matrix with the solver's absolute tolerance.

### Fix
In `factor_width`, return the basis unchanged when `np.linalg.norm(row) <= tol`, and hash `rounded + 0.0`. In `is_absolutely_k_incoherent`, use the Frobenius-norm condition for every k ≥ 2. In both `is_k_incoherent` and `factor_width`, divide by the trace before solving, and scale the returned factors back.

I tried all of this, and every line above gives the expected answer. `test_factor_width_solver_returns_components` replaces the solver with a stub that returns a fixed matrix, so it fails if the scaling is applied to that matrix.

