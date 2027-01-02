# HARD12 task `h12-pymc-devs-pymc-8751`

| item | value |
|---|---|
| source | https://github.com/pymc-devs/pymc/pull/8751 |
| issue | #8024 (created 2025-12-29) |
| PR created / merged | 2026-12-19 / 2026-12-20 |
| base | `c5d918d65cb992cc25606f410cf65cbd621b8872` |
| image base | `swerebench/sweb.eval.x86_64.pymc-devs_1776_pymc-7858:latest` |
| F2P / P2P | 1 / 31 |
| test files | tests/test_model_graph.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
