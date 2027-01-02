# HARD12 task `h12-zauberzeug-nicegui-6631`

| item | value |
|---|---|
| source | https://github.com/zauberzeug/nicegui/pull/6631 |
| issue | #6627 (created 2026-12-19) |
| PR created / merged | 2026-12-20 / 2026-12-20 |
| base | `1b88e3a7a0724150be2078d8a9988e3a5328042c` |
| image base | `swerebench/sweb.eval.x86_64.zauberzeug_1776_nicegui-5914:latest` |
| F2P / P2P | 2 / 17 |
| test files | tests/test_refreshable.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
