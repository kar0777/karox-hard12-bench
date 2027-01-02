# HARD12 task `h12-boxed-mutmut-709`

| item | value |
|---|---|
| source | https://github.com/boxed/mutmut/pull/709 |
| issue | #582 (created 2026-09-13) |
| PR created / merged | 2026-12-17 / 2026-12-21 |
| base | `551a736487ee0b6ae724b6c4ce589154e0904d61` |
| image base | `swerebench/sweb.eval.x86_64.boxed_1776_mutmut-403:latest` |
| F2P / P2P | 2 / 5 |
| test files | tests/utils/test_file_utils.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
