You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

import_from_pandapower_net: transformer r, x, g scaled by 1/sn_mva, and b has the wrong sign

### Version Checks (indicate both or one)

- [x] I have confirmed this bug exists on the lastest [release](https://github.com/pypsa/pypsa/releases) of PyPSA.

- [x] I have confirmed this bug exists on the current [`master`](https://github.com/pypsa/pypsa/tree/master) branch of PyPSA.


### Issue Description

Dear maintainers, thank you so much for all the great work with PyPSA! During validations I found some little hidden features in the code which I'd like to report.

For pandapower transformers without a `std_type` (`create_transformer_from_parameters`), `import_from_pandapower_net` converts the parameters as follows ([io.py#L2787-L2798](https://github.com/PyPSA/PyPSA/blob/7cd33f332d32f19f29c561ca02e8a0797a464602/pypsa/network/io.py#L2787-L2798)):

```python
z = net.trafo.vk_percent.values / 100.0 / net.trafo.sn_mva.values
r = net.trafo.vkr_percent.values / 100.0 / net.trafo.sn_mva.values
x = np.sqrt(z**2 - r**2)
y = net.trafo.i0_percent.values / 100.0
g = net.trafo.pfe_kw.values / net.trafo.sn_mva.values / 1000 / net.trafo.sn_mva.values
b = np.sqrt(y**2 - g**2)
```

PyPSA's transformer `r`, `x`, `g` and `b` are per unit on `s_nom` (component attributes). The power flow then divides `r`/`x` by `s_nom` and multiplies `g`/`b` by `s_nom`. pandapower's `vk_percent`, `vkr_percent`, `pfe_kw / sn_mva` and `i0_percent` are already relative to `sn_mva`. The extra `/ sn_mva` therefore makes the imported impedance `sn_mva` times too small (a 10 MVA transformer gets a tenth of its impedance), and the same factor applies to `g`. Below 1 MVA the error goes the other way: a 0.4 MVA distribution transformer gets 2.5× its impedance (x 0.1479 instead of 0.0592, `repro_small_and_mixed.py`). Only `sn_mva = 1` imports correctly. The linked pandapower page gives the impedance on the *network* base, `vk/100 · net.sn_mva / sn_mva`. With pandapower's default `net.sn_mva = 1` that is the expression above, but PyPSA expects the value on `s_nom`.

`b` also has the wrong sign. PyPSA's own standard-type conversion (`apply_transformer_types` in `network/power_flow.py`) uses

```python
t["r"] = t["vscr"] / 100.0
t["x"] = np.sqrt((t["vsc"] / 100.0) ** 2 - t["r"] ** 2)
t["g"] = t["pfe"] / (1000.0 * t["s_nom"])
t["b"] = -np.sqrt(((t["i0"] / 100.0) ** 2 - t["g"] ** 2).clip(lower=0))
```

so the importer's positive `b` turns the magnetising branch capacitive.

This branch runs only when no transformer in the net has a `std_type`; otherwise every transformer takes the standard-type path (see below). That is probably why `test_pf_against_pandapower.py` passes: its fixture uses `create_transformer` with a standard type.

I found this while cross-validating converted network models (pandapower → PyPSA power-flow comparison).

### Reproducible Example

```python
`repro.py` builds a 20/10 kV network: an external grid, one transformer from parameters (vk 6 %, vkr 1 %), and a load. It is solved with `pp.runpp`, then imported and solved with `n.pf()`. Output with PyPSA 1.2.4 and pandapower 3.5.4:


sn_mva = 1 (load 0.8 MW / 0.3 Mvar)
  expected r, x (p.u. on s_nom): 0.01000, 0.05916
  imported r, x (p.u. on s_nom): 0.01000, 0.05916   s_nom = 1
  |V| at LV bus: pandapower 0.97248, PyPSA 0.97248
  trafo HV-side P/Q: pandapower 0.8077 / 0.3457, PyPSA 0.8077 / 0.3457

sn_mva = 10 (load 8 MW / 3 Mvar)
  expected r, x (p.u. on s_nom): 0.01000, 0.05916
  imported r, x (p.u. on s_nom): 0.00100, 0.00592   s_nom = 10
  |V| at LV bus: pandapower 0.97248, PyPSA 0.99741
  trafo HV-side P/Q: pandapower 8.0772 / 3.4567, PyPSA 8.0073 / 3.0434

sn_mva = 40 (load 32 MW / 12 Mvar)
  expected r, x (p.u. on s_nom): 0.01000, 0.05916
  imported r, x (p.u. on s_nom): 0.00025, 0.00148   s_nom = 40
  |V| at LV bus: pandapower 0.97248, PyPSA 0.99936
  trafo HV-side P/Q: pandapower 32.3088 / 13.8266, PyPSA 32.0073 / 12.0432

no-load, sn_mva = 10, pfe_kw = 10, i0_percent = 0.5
  expected g, b (p.u. on s_nom): 0.001000, -0.004899
  imported g, b (p.u. on s_nom): 0.000100, 0.004999
  no-load trafo HV-side P/Q: pandapower 0.01000 / 0.04898, PyPSA 0.00100 / -0.04999

sn_mva = 10, pfe_kw = 10, i0_percent = 0.5, load 8 MW / 3 Mvar, corrected r, x, g, b:
  |V| at LV bus: pandapower 0.972331, PyPSA 0.972331
  trafo HV-side P/Q: pandapower 8.08717 / 3.50583, PyPSA 8.08717 / 3.50583


The three loaded cases are the same per-unit network, so pandapower gives the same voltage for all of them. PyPSA's voltage drop shrinks as `sn_mva` grows. With `r`, `x`, `g`, `b` computed as in `apply_transformer_types`, the results match pandapower to all printed digits.
```

### Expected Behavior

```python
r = net.trafo.vkr_percent.values / 100.0
x = np.sqrt((net.trafo.vk_percent.values / 100.0) ** 2 - r**2)
g = net.trafo.pfe_kw.values / (1000.0 * net.trafo.sn_mva.values)
b = -np.sqrt(np.clip((net.trafo.i0_percent.values / 100.0) ** 2 - g**2, 0, None))
```

A test with a parameter-defined transformer with `sn_mva != 1` (and non-zero `pfe_kw`/`i0_percent`) in `test_pf_against_pandapower.py` would catch it.

Related, not covered by the example: `net.trafo.parallel` is not used for transformers in either branch (lines pass `num_parallel`). As the docstring says, taps are not supported: only `tap_pos` is passed, without `tap_neutral`/`tap_step_percent`/`tap_side`. `if net.trafo.std_type.any()` sends *all* transformers down the standard-type path as soon as one has a type. In a mixed table the untyped transformers get `type = "0"`, and `n.pf()` then fails with `ValueError: The type(s) 0 do(es) not exist in n.transformer_types` (`repro_small_and_mixed.py`).

See also #2162 / PR #2179, which fix the line `s_nom` in the same function; this issue is about transformers and is not covered there.

### Installed Versions

pypsa 1.2.4, pandapower 3.5.4, Python 3.12.16 (Linux).
