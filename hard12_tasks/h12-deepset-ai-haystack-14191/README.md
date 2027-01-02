# HARD12 task `h12-deepset-ai-haystack-14191`

| item | value |
|---|---|
| source | https://github.com/deepset-ai/haystack/pull/14191 |
| issue | #14184 (created 2026-12-10) |
| PR created / merged | 2026-12-10 / 2026-12-18 |
| base | `66b4978610643fa887d92ed7be69f207abd49d0b` |
| image base | `swerebench/sweb.eval.x86_64.deepset-ai_1776_haystack-10547:latest` |
| F2P / P2P | 2 / 26 |
| test files | test/components/converters/test_pptx_to_document.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
