# HARD12 task `h12-unit8co-darts-3435`

| item | value |
|---|---|
| source | https://github.com/unit8co/darts/pull/3435 |
| issue | #3434 (created 2026-12-08) |
| PR created / merged | 2026-12-08 / 2026-12-23 |
| base | `8175805810b7fa1cce90cf78ac89d0ffb3e9f709` |
| image base | `swerebench/sweb.eval.x86_64.unit8co_1776_darts-3065:latest` |
| F2P / P2P | 3 / 55 |
| test files | darts/tests/utils/test_timeseries_generation.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
