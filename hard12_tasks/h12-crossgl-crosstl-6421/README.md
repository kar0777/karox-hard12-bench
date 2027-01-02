# HARD12 task `h12-crossgl-crosstl-6421`

| item | value |
|---|---|
| source | https://github.com/CrossGL/crosstl/pull/6421 |
| issue | #5882 (created 2026-12-25) |
| PR created / merged | 2026-12-29 / 2026-12-30 |
| base | `5ed4874b3dd57dbdf6659a7cfcd6b443b440e4f4` |
| image base | `swerebench/sweb.eval.x86_64.crossgl_1776_crosstl-257:latest` |
| F2P / P2P | 1 / 11 |
| test files | tests/test_translator/test_metal_switched_off_objects.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
