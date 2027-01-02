# HARD12 task `h12-yukinarit-pyserde-813`

| item | value |
|---|---|
| source | https://github.com/yukinarit/pyserde/pull/813 |
| issue | #805 (created 2026-09-30) |
| PR created / merged | 2026-10-18 / 2026-12-07 |
| base | `722c630c211a762ffb708820f29ddc716a135c6c` |
| image base | `swerebench/sweb.eval.x86_64.yukinarit_1776_pyserde-682:latest` |
| F2P / P2P | 23 / 47 |
| test files | tests/test_compat.py, tests/test_de.py, tests/test_se.py, tests/test_type_alias.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
