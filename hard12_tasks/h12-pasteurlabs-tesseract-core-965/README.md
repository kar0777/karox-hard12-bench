# HARD12 task `h12-pasteurlabs-tesseract-core-965`

| item | value |
|---|---|
| source | https://github.com/pasteurlabs/tesseract-core/pull/965 |
| issue | #954 (created 2026-11-23) |
| PR created / merged | 2026-12-02 / 2026-12-09 |
| base | `c492c2dd15c76dfd84442353d65efd8bcd57c0f0` |
| image base | `swerebench/sweb.eval.x86_64.pasteurlabs_1776_tesseract-core-302:latest` |
| F2P / P2P | 4 / 34 |
| test files | tests/runtime_tests/test_finite_difference_helpers.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
