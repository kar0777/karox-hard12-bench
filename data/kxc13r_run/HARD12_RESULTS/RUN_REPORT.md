# Run report

Solved = Harbor verifier reward 1 (the task's own tests). Status: ✓ PASS, ✗ FAIL, ! INFRA, ? MISSING. Audit calls/tokens/cost are summed once per job+arm run_id (preflight excluded). Cost = list price of the lane's model.

| arm | trials | solved | fail | infra | missing | wall min | calls | failed calls | 429 | input M | cached % | output k | cost $ | $ / trial |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| karox6 | 8 | 6 | 2 | 0 | 0 | 60 | 555 | 1 | 0 | 29.6 | 96 | 315 | 1.20 | 0.150 |
| karox6b | 8 | 5 | 3 | 0 | 0 | 39 | 368 | 3 | 0 | 16.0 | 94 | 233 | 0.70 | 0.088 |
| codex | 8 | 6 | 2 | 0 | 0 | 16 | 231 | 0 | 0 | 5.8 | 88 | 61 | 0.29 | 0.037 |

| # | task | karox6 | karox6b | codex |
|---|---|---|---|---|
| 866 | h12-tobymao-sqlglot-6201 | ✓4m | ✓5m | ✓2m |
| 869 | h12-pytest-dev-pyfakefs-1236 | ✓8m | ✓3m | ✓1m |
| 870 | h12-brianpugh-cyclopts-633 | ✓3m | ✓4m | ✓1m |
| 871 | h12-stfc-psyclone-3191 | ✗18m | ✗5m | ✓3m |
| 875 | h12-reata-sqllineage-726 | ✓8m | ✓11m | ✓3m |
| 876 | h12-a2aproject-a2a-python-498 | ✗3m | ✗2m | ✗1m |
| 878 | h12-databricks-dbt-databricks-1240 | ✓5m | ✗4m | ✗1m |
| 882 | h12-pycqa-isort-1965 | ✓11m | ✓5m | ✓4m |

## Problems

- gateway error x1 (karox6): {'type': 'https://developers.cloudflare.com/support/troubleshooting/http-status-codes/clou
- gateway error x3 (karox6b): {'type': 'https://developers.cloudflare.com/support/troubleshooting/http-status-codes/clou
