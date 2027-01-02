# HARD12 task `h12-agentscope-ai-qwenpaw-9050`

| item | value |
|---|---|
| source | https://github.com/agentscope-ai/QwenPaw/pull/9050 |
| issue | #9026 (created 2026-12-02) |
| PR created / merged | 2026-12-03 / 2026-12-10 |
| base | `82bf303f5df40f8d706dc4edfbfbec54912c31c3` |
| image base | `swerebench/sweb.eval.x86_64.agentscope-ai_1776_qwenpaw-3278:latest` |
| F2P / P2P | 3 / 19 |
| test files | tests/unit/backup/test_create.py, tests/unit/backup/test_create_helpers_gap_paths.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
