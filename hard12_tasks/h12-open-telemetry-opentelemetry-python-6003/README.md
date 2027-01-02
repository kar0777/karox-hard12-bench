# HARD12 task `h12-open-telemetry-opentelemetry-python-6003`

| item | value |
|---|---|
| source | https://github.com/open-telemetry/opentelemetry-python/pull/6003 |
| issue | #5994 (created 2026-12-03) |
| PR created / merged | 2026-12-03 / 2026-12-13 |
| base | `dafdd76828eac5ee36c85a220b8bd3b2256984a9` |
| image base | `swerebench/sweb.eval.x86_64.open-telemetry_1776_opentelemetry-python-4891:latest` |
| F2P / P2P | 1 / 78 |
| test files | opentelemetry-sdk/tests/resources/test_resources.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
