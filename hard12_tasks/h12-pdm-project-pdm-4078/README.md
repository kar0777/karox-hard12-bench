# HARD12 task `h12-pdm-project-pdm-4078`

| item | value |
|---|---|
| source | https://github.com/pdm-project/pdm/pull/4078 |
| issue | #4077 (created 2026-12-18) |
| PR created / merged | 2026-12-19 / 2026-12-21 |
| base | `e65910835d5f33ae82de028f4f491eb1772fc220` |
| image base | `swerebench/sweb.eval.x86_64.pdm-project_1776_pdm-3759:latest` |
| F2P / P2P | 4 / 156 |
| test files | tests/cli/test_lock.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
