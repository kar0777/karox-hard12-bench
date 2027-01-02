# HARD12 task `h12-pdm-project-pdm-4121`

| item | value |
|---|---|
| source | https://github.com/pdm-project/pdm/pull/4121 |
| issue | #4116 (created 2026-12-29) |
| PR created / merged | 2026-12-29 / 2026-12-30 |
| base | `07fdcdd87da9721810f08b81d8a15ba349bcc9aa` |
| image base | `swerebench/sweb.eval.x86_64.pdm-project_1776_pdm-3759:latest` |
| F2P / P2P | 1 / 226 |
| test files | tests/test_formats.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
