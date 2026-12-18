## Time breakdown per trial

LLM time is only shown per trial when a single trial owns the job+arm `run_id` and call intervals are known; shared job+arm LLM metrics appear in the job+arm table below.

| job | task | arm | reward | agent_s | llm_s | llm_scope | tool_s | other_s | tests_passed | tests_total |
|---|---|---|---|---|---|---|---|---|---|---|
| hard12-tw13r-891-h12-zauberzeug-nicegui-5171 | h12-zauberzeug-nicegui-5171 | karox6 | 1.0 | 3553.0 | 1157.5 | trial | 1907.8 | 487.7 |  |  |
| hard12-tw13r-891-h12-zauberzeug-nicegui-5171 | h12-zauberzeug-nicegui-5171 | karox6b | 1.0 | 3553.0 | 1334.5 | trial | 1839.2 | 379.3 |  |  |
| hard12-tw13r-862-h12-zauberzeug-nicegui-5253 | h12-zauberzeug-nicegui-5253 | karox6 | 1.0 | 1212.1 | 644.2 | trial | 414.1 | 153.8 |  |  |
| hard12-tw13r-862-h12-zauberzeug-nicegui-5253 | h12-zauberzeug-nicegui-5253 | karox6b | 1.0 | 1170.0 | 493.4 | trial | 467.2 | 209.4 |  |  |

## LLM time breakdown per job+arm

| job | task | arm | trials | agent_wall_s | agent_sum_s | llm_wall_s | llm_call_sum_s | calls | failed_calls | r429 | ttft_med_s | out_tok | upstream_failed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hard12-tw13r-891-h12-zauberzeug-nicegui-5171 | h12-zauberzeug-nicegui-5171 | karox6 | 1 | 3553.0 | 3553.0 | 1157.5 | 1157.5 | 156 | 376 | 375 | 0.83 | 120507 | True |
| hard12-tw13r-891-h12-zauberzeug-nicegui-5171 | h12-zauberzeug-nicegui-5171 | karox6b | 1 | 3553.0 | 3553.0 | 1334.5 | 1334.5 | 147 | 300 | 300 | 0.93 | 161130 | True |
| hard12-tw13r-862-h12-zauberzeug-nicegui-5253 | h12-zauberzeug-nicegui-5253 | karox6 | 1 | 1212.1 | 1212.1 | 644.2 | 644.2 | 89 | 191 | 191 | 0.92 | 55132 | True |
| hard12-tw13r-862-h12-zauberzeug-nicegui-5253 | h12-zauberzeug-nicegui-5253 | karox6b | 1 | 1170.0 | 1170.0 | 493.4 | 493.4 | 72 | 183 | 183 | 0.83 | 51327 | True |

## Summary by arm

| arm | trials | solved | agent_s sum | llm_wall_s sum | llm_call_sum_s | tool_s sum | calls | failed_calls | r429 | upstream_failed_jobs |
|---|---|---|---|---|---|---|---|---|---|---|
| karox6 | 2 | 2 | 4765 | 1802 | 1802 | 2322 | 245 | 567 | 566 | 2 |
| karox6b | 2 | 2 | 4723 | 1828 | 1828 | 2306 | 219 | 483 | 483 | 2 |
