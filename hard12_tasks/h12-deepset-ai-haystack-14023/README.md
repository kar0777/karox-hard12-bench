# HARD12 task `h12-deepset-ai-haystack-14023`

| item | value |
|---|---|
| source | https://github.com/deepset-ai/haystack/pull/14023 |
| issue | #14022 (created 2026-12-01) |
| PR created / merged | 2026-12-01 / 2026-12-02 |
| base | `3b6328af650877e186e5c8b116c40528614fa4d7` |
| image base | `swerebench/sweb.eval.x86_64.deepset-ai_1776_haystack-10547:latest` |
| F2P / P2P | 7 / 24 |
| test files | test/components/converters/test_markdown_to_document.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
