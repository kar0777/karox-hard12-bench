# HARD12 task `h12-copier-org-copier-2958`

| item | value |
|---|---|
| source | https://github.com/copier-org/copier/pull/2958 |
| issue | #2559 (created 2026-03-18) |
| PR created / merged | 2026-12-04 / 2026-12-21 |
| base | `492e02e01950e9dd7a4ad9097a9377bfd29854f9` |
| image base | `swerebench/sweb.eval.x86_64.copier-org_1776_copier-2646:latest` |
| F2P / P2P | 1 / 30 |
| test files | tests/test_vcs.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
