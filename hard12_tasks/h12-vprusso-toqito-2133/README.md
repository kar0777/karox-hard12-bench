# HARD12 task `h12-vprusso-toqito-2133`

| item | value |
|---|---|
| source | https://github.com/vprusso/toqito/pull/2133 |
| issue | #2130 (created 2026-12-23) |
| PR created / merged | 2026-12-23 / 2026-12-23 |
| base | `edc8d7edd673bcaec7669ff8904ca559675cd04c` |
| image base | `swerebench/sweb.eval.x86_64.vprusso_1776_toqito-1538:latest` |
| F2P / P2P | 4 / 21 |
| test files | toqito/states/tests/test_ghz.py, toqito/states/tests/test_w_state.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
