# HARD12 task `h12-a2aproject-a2a-python-1791`

| item | value |
|---|---|
| source | https://github.com/a2aproject/a2a-python/pull/1791 |
| issue | #1788 (created 2026-12-28) |
| PR created / merged | 2026-12-29 / 2026-12-29 |
| base | `599385ab24a3b3d34289767838a8fb42d3450aea` |
| image base | `swerebench/sweb.eval.x86_64.a2aproject_1776_a2a-python-682_interface:latest` |
| F2P / P2P | 7 / 154 |
| test files | tests/server/request_handlers/test_default_request_handler_v2.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
