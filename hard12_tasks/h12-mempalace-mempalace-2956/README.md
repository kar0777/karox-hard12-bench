# HARD12 task `h12-mempalace-mempalace-2956`

| item | value |
|---|---|
| source | https://github.com/MemPalace/mempalace/pull/2956 |
| issue | #2950 (created 2026-11-05) |
| PR created / merged | 2026-11-07 / 2026-12-31 |
| base | `8815db887bd3c6a078cc9bcdffacecf5f898b408` |
| image base | `swerebench/sweb.eval.x86_64.mempalace_1776_mempalace-1004:latest` |
| F2P / P2P | 10 / 429 |
| test files | tests/test_hallways.py, tests/test_hub_search_settings.py, tests/test_miner.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
