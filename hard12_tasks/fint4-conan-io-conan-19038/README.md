# HARD12 task `h12-conan-io-conan-19038`

| item | value |
|---|---|
| source | https://github.com/conan-io/conan/pull/19038 |
| issue | #19029 (created 2025-10-02) |
| PR created / merged | 2025-10-06 / 2025-10-10 |
| base | `4a5239b772e6c191cb70f1ca079077f16b67c32c` |
| image base | `swerebench/sweb.eval.x86_64.conan-io_1776_conan-19750:latest` |
| F2P / P2P | 1 / 28 |
| test files | test/integration/build_requires/build_requires_test.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
