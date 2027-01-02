You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

gaussian_timeseries crashes when std is a (length, length) matrix

### What happens
The docstring says that if `std` is an array of shape `(length, length)`, it is used as the covariance matrix of a multivariate gaussian. The shape check at line 285 accepts that shape. But line 296 calls `np.random.normal(mean, std, size=len(index))`, which tries to fit a `(length, length)` scale into an output of shape `(length,)`. numpy can't do that, so the documented input always fails.

### Where
[`darts/utils/timeseries_generation.py:296`](https://github.com/unit8co/darts/blob/bcfa7e5726956f9308cb29a7b6f069ac0d38393b/darts/utils/timeseries_generation.py#L296)

### To reproduce
```python
import numpy as np
from darts.utils.timeseries_generation import gaussian_timeseries

np.random.seed(0)
ts = gaussian_timeseries(length=10, std=np.eye(10))
assert len(ts) == 10 and ts.n_components == 1
```

### Expected
`gaussian_timeseries(length=10, std=np.eye(10))` returns a 10-step series drawn from a multivariate normal with that covariance.

### Actual
It raises `ValueError` (a numpy shape-mismatch error) instead of returning a series.

```
             ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "numpy/random/mtrand.pyx", line 1579, in numpy.random.mtrand.RandomState.normal
  File "numpy/random/_common.pyx", line 623, in numpy.random._common.cont
  File "numpy/random/_common.pyx", line 541, in numpy.random._common.cont_broadcast_2
  File "numpy/random/_common.pyx", line 252, in numpy.random._common.validate_output_shape
ValueError: Output size (10,) is not compatible with broadcast dimensions of inputs (10, 10).
```

Checked on `bcfa7e5`.
