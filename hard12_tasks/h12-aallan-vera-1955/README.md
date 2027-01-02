# HARD12 task `h12-aallan-vera-1955`

| item | value |
|---|---|
| source | https://github.com/aallan/vera/pull/1955 |
| issue | #1542 (created 2026-09-24) |
| PR created / merged | 2026-12-02 / 2026-12-03 |
| base | `633a01bf0215371862d83ddcc34631592567f027` |
| image base | `swerebench/sweb.eval.x86_64.aallan_1776_vera-662_interface:latest` |
| F2P / P2P | 20 / 1342 |
| test files | tests/test_below_head_matrix_1542.py, tests/test_matrix_sample.py, tests/test_reader_fact_1897.py, tests/test_undecided_rows_1542.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
