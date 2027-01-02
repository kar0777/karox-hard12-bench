# HARD12 task `h12-tox-dev-tox-4707`

| item | value |
|---|---|
| source | https://github.com/tox-dev/tox/pull/4707 |
| issue | #4649 (created 2026-12-11) |
| PR created / merged | 2026-12-11 / 2026-12-12 |
| base | `5f7e4f202a4f99e545a2b4f4cef8475f465dc6ef` |
| image base | `swerebench/sweb.eval.x86_64.tox-dev_1776_tox-3931:latest` |
| F2P / P2P | 4 / 128 |
| test files | tests/tox_env/python/test_pylock.py, tests/tox_env/python/virtual_env/test_virtualenv_api.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
