# HARD12 task `h12-zauberzeug-nicegui-6543`

| item | value |
|---|---|
| source | https://github.com/zauberzeug/nicegui/pull/6543 |
| issue | #6540 (created 2026-11-30) |
| PR created / merged | 2026-11-30 / 2026-12-01 |
| base | `5d7f82f9ec6659cf99eb178a55897ad21137c2ca` |
| image base | `swerebench/sweb.eval.x86_64.zauberzeug_1776_nicegui-5914:latest` |
| F2P / P2P | 2 / 38 |
| test files | tests/test_binding.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
