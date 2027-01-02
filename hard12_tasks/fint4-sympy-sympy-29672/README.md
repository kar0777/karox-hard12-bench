# HARD12 task `h12-sympy-sympy-29672`

| item | value |
|---|---|
| source | https://github.com/sympy/sympy/pull/29672 |
| issue | #28388 (created 2025-09-06) |
| PR created / merged | 2026-04-11 / 2026-04-12 |
| base | `6a968f7201e5d9187b50dbdc2cc66b17594a59ac` |
| image base | `swerebench/sweb.eval.x86_64.sympy_1776_sympy-28660:latest` |
| F2P / P2P | 1 / 232 |
| test files | sympy/physics/control/tests/test_lti.py, sympy/polys/tests/test_polytools.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
