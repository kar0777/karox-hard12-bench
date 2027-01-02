# HARD12 task `h12-mempalace-mempalace-3046`

| item | value |
|---|---|
| source | https://github.com/MemPalace/mempalace/pull/3046 |
| issue | #3045 (created 2026-11-21) |
| PR created / merged | 2026-11-21 / 2026-12-20 |
| base | `a8053412d0095dc7cc97d3cbdd75dc4f1f76d2be` |
| image base | `swerebench/sweb.eval.x86_64.mempalace_1776_mempalace-1004:latest` |
| F2P / P2P | 19 / 292 |
| test files | tests/mcp/test_protocol.py, tests/mcp/test_write_tools.py, tests/test_cli_rules.py, tests/test_mcp_light_server.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
