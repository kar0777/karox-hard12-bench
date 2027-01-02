# HARD12 task `h12-pypsa-linopy-1215`

| item | value |
|---|---|
| source | https://github.com/PyPSA/linopy/pull/1215 |
| issue | #1211 (created 2026-11-26) |
| PR created / merged | 2026-11-30 / 2026-12-22 |
| base | `bec6acf912fa1972853be6ab6e8f4446ded8ef75` |
| image base | `swerebench/sweb.eval.x86_64.pypsa_1776_linopy-494:latest` |
| F2P / P2P | 14 / 246 |
| test files | test/test_piecewise_constraints.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
