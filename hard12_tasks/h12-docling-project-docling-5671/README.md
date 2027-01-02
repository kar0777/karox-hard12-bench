# HARD12 task `h12-docling-project-docling-5671`

| item | value |
|---|---|
| source | https://github.com/docling-project/docling/pull/5671 |
| issue | #5670 (created 2026-11-28) |
| PR created / merged | 2026-11-28 / 2026-12-08 |
| base | `01f7db4097b6050e691898d6656b537cbf627540` |
| image base | `swerebench/sweb.eval.x86_64.docling-project_1776_docling-2998:latest` |
| F2P / P2P | 3 / 80 |
| test files | tests/test_backend_csv.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
