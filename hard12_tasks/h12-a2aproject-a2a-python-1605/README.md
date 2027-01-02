# HARD12 task `h12-a2aproject-a2a-python-1605`

| item | value |
|---|---|
| source | https://github.com/a2aproject/a2a-python/pull/1605 |
| issue | #1602 (created 2026-12-07) |
| PR created / merged | 2026-12-07 / 2026-12-22 |
| base | `10cb77fc65f4f88b92cc8581454103c3411bb36c` |
| image base | `swerebench/sweb.eval.x86_64.a2aproject_1776_a2a-python-682_interface:latest` |
| F2P / P2P | 4 / 0 |
| test files | tests/utils/test_push_url_validator.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
