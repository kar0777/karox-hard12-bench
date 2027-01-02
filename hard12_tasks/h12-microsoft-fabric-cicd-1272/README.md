# HARD12 task `h12-microsoft-fabric-cicd-1272`

| item | value |
|---|---|
| source | https://github.com/microsoft/fabric-cicd/pull/1272 |
| issue | #1271 (created 2026-12-30) |
| PR created / merged | 2026-12-30 / 2026-12-31 |
| base | `d15ac11974bd4e8aff50799911d8861d47a0e253` |
| image base | `swerebench/sweb.eval.x86_64.microsoft_1776_fabric-cicd-670:latest` |
| F2P / P2P | 4 / 3 |
| test files | tests/test_kqldashboard_cluster_uri_replacement.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
