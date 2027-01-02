# HARD12 task `h12-pypsa-pypsa-2251`

| item | value |
|---|---|
| source | https://github.com/PyPSA/PyPSA/pull/2251 |
| issue | #2086 (created 2026-11-03) |
| PR created / merged | 2026-12-08 / 2026-12-11 |
| base | `fa887e5deae2eb971836f719dd29499e7ddd299a` |
| image base | `swerebench/sweb.eval.x86_64.pypsa_1776_pypsa-1653:latest` |
| F2P / P2P | 2 / 171 |
| test files | test/test_committable_extendable.py, test/test_consistency_check.py, test/test_lopf_unit_commitment.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
