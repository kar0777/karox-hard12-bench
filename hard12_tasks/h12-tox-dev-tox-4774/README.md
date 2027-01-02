# HARD12 task `h12-tox-dev-tox-4774`

| item | value |
|---|---|
| source | https://github.com/tox-dev/tox/pull/4774 |
| issue | #4773 (created 2026-12-17) |
| PR created / merged | 2026-12-17 / 2026-12-17 |
| base | `4b18347f9a3301551444f4ad4b53c09a983cd293` |
| image base | `swerebench/sweb.eval.x86_64.tox-dev_1776_tox-3931:latest` |
| F2P / P2P | 3 / 94 |
| test files | tests/session/cmd/test_show_config.py, tests/session/cmd/test_show_config_json.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
