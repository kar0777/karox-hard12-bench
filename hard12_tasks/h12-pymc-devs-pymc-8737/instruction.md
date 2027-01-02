You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

BUG: Metropolis and Slice crash, or silently freeze, on `pymc.dims` models

### Description

I came across this problem while working on the sampling refactor.

### Describe the issue:

Step methods other than NUTS fail on models built with `pymc.dims`, in two ways.

**1. A crash whenever the model has another free variable.** `Metropolis`, `BinaryMetropolis`, `BinaryGibbsMetropolis` and `Slice` evaluate the logp with the variables they don't sample replaced by shared variables, which `make_shared_replacements` creates as `TensorSharedVariable`s. A `pymc.dims` value variable is an XTensor, and the xtensor ops in its logp graph reject a tensor in its place, raising `TypeError: x must be have an XTensorType`. This hits:
- `pm.sample()` with its default step assignment, on any dims model with both discrete and continuous variables;
- `pm.Metropolis()` without `blocked=True` on a dims model with several variables, because it splits into one step per variable.

NUTS isn't affected: `ValueGradFunction` passes its shared variables as `givens`, which are converted to the replaced variable's type. SMC isn't affected either, since it samples all variables at once and holds none of them in shared variables.

**2. Frozen chains when it doesn't crash.** `Metropolis` chooses between elementwise and joint updates with `getattr(rv.owner.op, "ndim_supp", 1)`. A dims variable's op is an `XRV`, or a `Transpose` of one when its core dims aren't the last ones. Neither has `ndim_supp`, so every discrete dims variable is treated as multivariate and updated jointly. With many discrete coordinates, nearly every joint proposal is rejected. Tuning then shrinks the scaling until every proposal rounds to no change, and the chain stays at its initial point. No error or warning is raised.

### Reproduceable code example:

```python
# 1. The crash: an N-mixture model with the default steps (NUTS for lam and p, Metropolis for N)
import numpy as np
import pymc as pm
import pymc.dims as pmd
from xarray import DataArray

rng = np.random.default_rng(42)
y = rng.binomial(rng.poisson(5.0, size=50)[:, None], 0.5, size=(50, 3))
coords = {"site": range(50), "visit": range(3)}

with pm.Model(coords=coords):
    lam = pmd.Gamma("lam", alpha=2, beta=0.4)
    p = pmd.Beta("p", 2, 2)
    N = pmd.Poisson("N", lam, dims="site")
    pmd.Binomial(
        "y",
        n=N,
        p=p,
        observed=DataArray(y, dims=("site", "visit")),
        dims=("site", "visit"),
    )
    pm.sample(initvals={"N": y.max(axis=1) + 1})
```

This raises

```
TypeError: x must be have an XTensorType, got <class pytensor.tensor.type.TensorType'>
```

```python
# 2. The frozen chain: the same model with lam and p fixed, so Metropolis can be built
with pm.Model(coords=coords):
    N = pmd.Poisson("N", 5.0, dims="site")
    pmd.Binomial(
        "y",
        n=N,
        p=0.5,
        observed=DataArray(y, dims=("site", "visit")),
        dims=("site", "visit"),
    )
    idata = pm.sample(initvals={"N": y.max(axis=1) + 1}, random_seed=1, cores=1)

print("sites that ever move:", (idata.posterior["N"].std(("chain", "draw")) > 0).sum().item())
# sites that ever move: 0

with pm.Model(coords=coords):
    N = pm.Poisson("N", 5.0, dims="site")
    pm.Binomial(
        "y",
        n=N,
        p=0.5,
        observed=DataArray(y, dims=("site", "visit")),
        dims=("site", "visit"),
    )
    idata = pm.sample(initvals={"N": y.max(axis=1) + 1}, random_seed=1, cores=1)

print("sites that ever move, tensor model:", (idata.posterior["N"].std(("chain", "draw")) > 0).sum().item())
# sites that ever move, tensor model: 50
```

### What next?

I'll open a PR with fixes. From how I see it, it will do:

- `make_shared_replacements` builds an XTensor shared variable, with the variable's dims, for a dims variable;
- `Metropolis` reads a dims variable's support from its `XRV`'s output core dims, stepping through a `Transpose`, as `find_measurable_xtensor_from_tensor` in `pymc/dims/distributions/core.py` does.
