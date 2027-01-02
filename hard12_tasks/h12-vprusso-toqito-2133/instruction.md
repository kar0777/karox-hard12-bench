You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

w_state and ghz mishandle zero, small, and nearly normalized coeff vectors

### Summary
`w_state` and `ghz` both mishandle some `coeff` vectors when they normalize them.

```python
import numpy as np
from toqito.states import ghz, w_state

print(w_state(3, [0, 0, 0]).ravel())
print(np.linalg.norm(w_state(2, [0.70711, 0.70711])), np.linalg.norm(ghz(2, 2, [0.70711, 0.70711])))
try:
    ghz(2, 3, [1e-9, 1e-9])
except ValueError as err:
    print(err)
```

```
[ 0. nan nan  0. nan  0.  0.  0.]
1.0000045520896392 1.0000045520896392
InvalidCoeff: The variable `coeff` must have nonzero norm.
```

`w_state` returns NaN for the zero vector where `ghz` raises. Both leave a vector unnormalized when its norm is within about 1e-5 of 1, so rounded coefficients give a state that is slightly off. `ghz` also rejects a small vector whose norm is not zero.

### Cause
`w_state` divides by the norm without checking it. Both functions skip the division when `np.isclose(norm, 1.0)`, whose default relative tolerance is 1e-5, and `ghz` tests for zero with `np.isclose(norm, 0.0)`, whose absolute tolerance is 1e-8.

### Fix
In both functions, raise `ValueError` when `norm == 0` and otherwise always divide by the norm.

