# HARD12 task `h12-uxarray-uxarray-1478`

| item | value |
|---|---|
| source | https://github.com/UXARRAY/uxarray/pull/1478 |
| issue | #238 (created 2023-03-13) |
| PR created / merged | 2026-03-30 / 2026-04-17 |
| base | `c4e2758ec08313fbd1137f274ed66c08e4d0d5c2` |
| image base | `swerebench/sweb.eval.x86_64.uxarray_1776_uxarray-1423:latest` |
| F2P / P2P | 3 / 9 |
| test files | test/io/test_utils.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
