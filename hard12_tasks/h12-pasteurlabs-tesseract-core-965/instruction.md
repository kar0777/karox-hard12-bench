You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

finite_difference_jvp divides by the requested eps, not the step actually applied

### Description

Follow-up from #944

#944 made the Jacobian and VJP estimators divide by the step actually applied after rounding to the input's dtype. finite_difference_jvp still divides by the requested step (2 * group_eps for central, group_eps for forward).

Why the JVP can't reuse that fix: the JVP perturbs all inputs at once along a tangent, x ± eps * t. Rounding to the input's dtype happens per component, so it changes the direction of the perturbation as well as its length. There is no single applied step to divide by.

Possible directions:
- Relative, dtype-aware step: scale the step to the input's magnitude (e.g. eps * max(1, |x|)) so it spans many ulps (float32 spacing) and rounding becomes negligible.
- Measure and warn: compare the applied perturbation with eps * t and warn or raise when its direction differs by more than a tolerance.
- Exact correction: run extra JVPs along the leftover direction t − d/scale. This costs 2 evaluations per pass and is probably overkill.

### Steps to reproduce

Example: for a float32 input at x = 1000 with eps = 1e-4, each element moves by ~1.22e-4 instead of 1e-4. For the identity function, the JVP comes out ~22% too large.


### Logs

```bash

```

### OS

Mac

### Tesseract version

1.15.1.dev78+gdff9d55ed.d20261119
