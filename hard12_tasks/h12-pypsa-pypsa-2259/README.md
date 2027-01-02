# HARD12 task `h12-pypsa-pypsa-2259`

| item | value |
|---|---|
| source | https://github.com/PyPSA/PyPSA/pull/2259 |
| issue | #2257 (created 2026-12-08) |
| PR created / merged | 2026-12-09 / 2026-12-12 |
| base | `a61c31f26f418bd5459811bf681556327daf6271` |
| image base | `swerebench/sweb.eval.x86_64.pypsa_1776_pypsa-1653:latest` |
| F2P / P2P | 2 / 0 |
| test files | test/test_pf_against_pandapower.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
