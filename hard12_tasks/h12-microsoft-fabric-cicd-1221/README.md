# HARD12 task `h12-microsoft-fabric-cicd-1221`

| item | value |
|---|---|
| source | https://github.com/microsoft/fabric-cicd/pull/1221 |
| issue | #1133 (created 2026-09-17) |
| PR created / merged | 2026-12-03 / 2026-12-08 |
| base | `8d79bcb04dcede5da4051eda9e04786f336adfb3` |
| image base | `swerebench/sweb.eval.x86_64.microsoft_1776_fabric-cicd-670:latest` |
| F2P / P2P | 6 / 203 |
| test files | tests/test_fabric_workspace.py, tests/test_publish.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
