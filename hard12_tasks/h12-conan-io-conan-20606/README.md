# HARD12 task `h12-conan-io-conan-20606`

| item | value |
|---|---|
| source | https://github.com/conan-io/conan/pull/20606 |
| issue | #20605 (created 2026-12-10) |
| PR created / merged | 2026-12-10 / 2026-12-11 |
| base | `aba60089ee0a3adc23db21b9d997a2710cf8cdd2` |
| image base | `swerebench/sweb.eval.x86_64.conan-io_1776_conan-19750:latest` |
| F2P / P2P | 9 / 97 |
| test files | test/integration/workspace/test_workspace.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
