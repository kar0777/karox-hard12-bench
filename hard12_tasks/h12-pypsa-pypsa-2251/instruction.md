You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Allow time-varying `ramp_limit_start_up` and `ramp_limit_shut_down`

`ramp_limit_start_up` and `ramp_limit_shut_down` are static floats for `Generator`, `Link` and `Process`, while `ramp_limit_up` and `ramp_limit_down` already accept time series.

Change both attributes to "static or series" in the component attribute files and select them by snapshot in `define_operational_constraints_for_committables` and `define_ramp_limit_constraints` (`pypsa/optimization/constraints.py`), as is already done for `ramp_limit_up`.
