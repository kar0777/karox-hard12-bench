# HARD12 task `h12-pymc-devs-pymc-8737`

| item | value |
|---|---|
| source | https://github.com/pymc-devs/pymc/pull/8737 |
| issue | #8736 (created 2026-12-16) |
| PR created / merged | 2026-12-16 / 2026-12-22 |
| base | `dee45dea7b131280f1f9ceca14cb148f0334d90a` |
| image base | `swerebench/sweb.eval.x86_64.pymc-devs_1776_pymc-7858:latest` |
| F2P / P2P | 2 / 81 |
| test files | tests/step_methods/test_metropolis.py, tests/test_pytensorf.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
