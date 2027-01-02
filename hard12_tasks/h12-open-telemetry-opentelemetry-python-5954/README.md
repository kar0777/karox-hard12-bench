# HARD12 task `h12-open-telemetry-opentelemetry-python-5954`

| item | value |
|---|---|
| source | https://github.com/open-telemetry/opentelemetry-python/pull/5954 |
| issue | #5948 (created 2026-11-20) |
| PR created / merged | 2026-11-22 / 2026-12-08 |
| base | `e5f0ef69e3d437ef7651f818bb8755f48c3a0a42` |
| image base | `swerebench/sweb.eval.x86_64.open-telemetry_1776_opentelemetry-python-4891:latest` |
| F2P / P2P | 1 / 72 |
| test files | opentelemetry-sdk/tests/metrics/test_metrics.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
