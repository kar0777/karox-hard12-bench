# HARD12 task `h12-nesquena-hermes-webui-9677`

| item | value |
|---|---|
| source | https://github.com/nesquena/hermes-webui/pull/9677 |
| issue | #8982 (created 2026-11-10) |
| PR created / merged | 2026-12-14 / 2026-12-14 |
| base | `04c0f3194ac3cd0eb66ed5fcad141cb19623989c` |
| image base | `swerebench/sweb.eval.x86_64.nesquena_1776_hermes-webui-2056:latest` |
| F2P / P2P | 34 / 56 |
| test files | tests/test_issue8982_non_string_base_url_no_key.py, tests/test_issue8982_raw_provider_key_no_lookup.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
