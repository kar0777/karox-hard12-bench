# HARD12 task `h12-zauberzeug-nicegui-6619`

| item | value |
|---|---|
| source | https://github.com/zauberzeug/nicegui/pull/6619 |
| issue | #6614 (created 2026-12-16) |
| PR created / merged | 2026-12-16 / 2026-12-17 |
| base | `80071b00b69a0ec4d2038d1201de786ae5556c44` |
| image base | `swerebench/sweb.eval.x86_64.zauberzeug_1776_nicegui-5914:latest` |
| F2P / P2P | 1 / 0 |
| test files | tests/test_socketio_disconnect.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
