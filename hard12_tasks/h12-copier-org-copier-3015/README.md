# HARD12 task `h12-copier-org-copier-3015`

| item | value |
|---|---|
| source | https://github.com/copier-org/copier/pull/3015 |
| issue | #2859 (created 2026-09-30) |
| PR created / merged | 2026-12-22 / 2026-12-24 |
| base | `919b2d64484b8c36b9d4a2fe9f9a23a01c0f3e5d` |
| image base | `swerebench/sweb.eval.x86_64.copier-org_1776_copier-2646:latest` |
| F2P / P2P | 2 / 20 |
| test files | tests/test_symlinks.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
