# HARD12 task `h12-pypsa-linopy-1237`

| item | value |
|---|---|
| source | https://github.com/PyPSA/linopy/pull/1237 |
| issue | #1232 (created 2026-12-10) |
| PR created / merged | 2026-12-12 / 2026-12-23 |
| base | `162c50282fb7efcf8f77d8f2d1c6e999ceed7c3e` |
| image base | `swerebench/sweb.eval.x86_64.pypsa_1776_linopy-494:latest` |
| F2P / P2P | 5 / 119 |
| test files | test/test_io.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
