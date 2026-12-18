# Run report

Solved = Harbor verifier reward 1 (the task's own tests). Status: ✓ PASS, ✗ FAIL, ! INFRA, ? MISSING. Audit calls/tokens/cost are summed once per job+arm run_id (preflight excluded). Cost = list price of the lane's model.

| arm | trials | solved | fail | infra | missing | wall min | calls | failed calls | 429 | input M | cached % | output k | cost $ | $ / trial |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| karox6 | 2 | 2 | 0 | 0 | 0 | 79 | 812 | 567 | 566 | 19.8 | 97 | 176 | 0.75 | 0.376 |
| karox6b | 2 | 2 | 0 | 0 | 0 | 79 | 702 | 483 | 483 | 18.1 | 97 | 212 | 0.72 | 0.358 |

| # | task | karox6 | karox6b |
|---|---|---|---|
| 862 | h12-zauberzeug-nicegui-5253 | ✓20m | ✓20m |
| 891 | h12-zauberzeug-nicegui-5171 | ✓59m | ✓59m |

## Problems

- trial exception ApiRateLimitError: 891 h12-zauberzeug-nicegui-5171 karox6
- trial exception ApiRateLimitError: 891 h12-zauberzeug-nicegui-5171 karox6b
- 191/280 model calls failed: 862 h12-zauberzeug-nicegui-5253 karox6
- 183/255 model calls failed: 862 h12-zauberzeug-nicegui-5253 karox6b
- 376/532 model calls failed: 891 h12-zauberzeug-nicegui-5171 karox6
- 300/447 model calls failed: 891 h12-zauberzeug-nicegui-5171 karox6b
- gateway error x460 (karox6b): Too many concurrent requests (limit: N)
- gateway error x23 (karox6b): Too many concurrent requests (limit: N). Received Model Group=hardN-karoxNb
Available Mode
- gateway error x541 (karox6): Too many concurrent requests (limit: N)
- gateway error x25 (karox6): Too many concurrent requests (limit: N). Received Model Group=hardN-karoxN
Available Model
- gateway error x1 (karox6): {'type': 'https://developers.cloudflare.com/support/troubleshooting/http-status-codes/clou
