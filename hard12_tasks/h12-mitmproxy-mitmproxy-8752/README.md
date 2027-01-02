# HARD12 task `h12-mitmproxy-mitmproxy-8752`

| item | value |
|---|---|
| source | https://github.com/mitmproxy/mitmproxy/pull/8752 |
| issue | #3732 (created 2019-11-28) |
| PR created / merged | 2026-12-26 / 2026-12-26 |
| base | `5b7258a2b01c36b6b558d0edd56711df1317db13` |
| image base | `swerebench/sweb.eval.x86_64.mitmproxy_1776_mitmproxy-7827:latest` |
| F2P / P2P | 4 / 0 |
| test files | test/mitmproxy/tools/console/test_flowlist.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
