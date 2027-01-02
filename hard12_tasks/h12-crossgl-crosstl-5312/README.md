# HARD12 task `h12-crossgl-crosstl-5312`

| item | value |
|---|---|
| source | https://github.com/CrossGL/crosstl/pull/5312 |
| issue | #5257 (created 2026-12-02) |
| PR created / merged | 2026-12-02 / 2026-12-05 |
| base | `db2b806890c4a404caea24e2046081208564f869` |
| image base | `swerebench/sweb.eval.x86_64.crossgl_1776_crosstl-257:latest` |
| F2P / P2P | 4 / 13 |
| test files | tests/test_translator/test_hlsl_helper_compute_builtins.py, tests/test_translator/test_metal_helper_compute_builtins.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
