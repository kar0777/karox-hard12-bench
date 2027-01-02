# HARD12 task `h12-sqlfluff-sqlfluff-9754`

| item | value |
|---|---|
| source | https://github.com/sqlfluff/sqlfluff/pull/9754 |
| issue | #9746 (created 2026-12-27) |
| PR created / merged | 2026-12-27 / 2027-01-02 |
| base | `e24347b5ae31cd0e042ddea014cdda9e752ea7a0` |
| image base | `swerebench/sweb.eval.x86_64.sqlfluff_1776_sqlfluff-7622:latest` |
| F2P / P2P | 2 / 1 |
| test files | test/core/timing_test.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
