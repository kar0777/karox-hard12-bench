# HARD12 task `h12-databricks-dbt-databricks-1785`

| item | value |
|---|---|
| source | https://github.com/databricks/dbt-databricks/pull/1785 |
| issue | #1782 (created 2026-11-19) |
| PR created / merged | 2026-11-21 / 2026-12-17 |
| base | `f1dd323ffacaa1d58c8b2e553e52a5307a29c248` |
| image base | `swerebench/sweb.eval.x86_64.databricks_1776_dbt-databricks-1428:latest` |
| F2P / P2P | 7 / 149 |
| test files | tests/functional/adapter/column_masks/test_column_mask_changes.py, tests/functional/adapter/incremental/test_incremental_column_masks.py, tests/functional/adapter/row_filters/fixtures.py, tests/functional/adapter/row_filters/test_row_filter.py, tests/unit/macros/relations/test_delta_live_table_alter_macros.py, tests/unit/macros/relations/test_row_filter_macros.py, tests/unit/record/test_record_types.py, tests/unit/relation_configs/test_column_mask_config.py, tests/unit/relation_configs/test_incremental_config.py, tests/unit/relation_configs/test_row_filter.py, tests/unit/test_describe_json_metadata.py |

Fresh task: the fix post-dates the DeepSeek-V4.1-Flash-1017 checkpoint; agents have no internet during the agent phase (allowlist = docker bridge only).
