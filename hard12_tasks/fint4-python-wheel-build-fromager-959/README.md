# HARD12 task `h12-python-wheel-build-fromager-959`

| item | value |
|---|---|
| source | https://github.com/python-wheel-build/fromager/pull/959 |
| issue | #958 (created 2026-03-11) |
| PR created / merged | 2026-03-11 / 2026-03-12 |
| base | `e60f4ba71c26438ea3b15f182c7ac464b6d740bd` |
| image base | `swerebench/sweb.eval.x86_64.python-wheel-build_1776_fromager-1124:latest` |
| F2P / P2P | 2 / 12 |
| test files | tests/test_requirement_resolver.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
