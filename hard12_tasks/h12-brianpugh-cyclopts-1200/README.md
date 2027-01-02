# HARD12 task `h12-brianpugh-cyclopts-1200`

| item | value |
|---|---|
| source | https://github.com/BrianPugh/cyclopts/pull/1200 |
| issue | #1189 (created 2026-12-22) |
| PR created / merged | 2026-12-23 / 2026-12-27 |
| base | `14ca15f34138014e5c2823d8e2e9cd0f03b92f29` |
| image base | `swerebench/sweb.eval.x86_64.brianpugh_1776_cyclopts-701:latest` |
| F2P / P2P | 6 / 12 |
| test files | tests/test_async.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
