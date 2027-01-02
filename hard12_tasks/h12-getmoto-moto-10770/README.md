# HARD12 task `h12-getmoto-moto-10770`

| item | value |
|---|---|
| source | https://github.com/getmoto/moto/pull/10770 |
| issue | #10700 (created 2026-12-11) |
| PR created / merged | 2026-12-29 / 2026-12-29 |
| base | `5a082c4f1751b85432139a70cc6138f35985b634` |
| image base | `swerebench/sweb.eval.x86_64.getmoto_1776_moto-9903:latest` |
| F2P / P2P | 7 / 112 |
| test files | tests/test_ecs/test_ecs.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
