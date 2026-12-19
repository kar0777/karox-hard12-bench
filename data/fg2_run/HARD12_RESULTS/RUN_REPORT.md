# Run report

Solved = Harbor verifier reward 1 (the task's own tests). Status: ✓ PASS, ✗ FAIL, ! INFRA, ? MISSING. Audit calls/tokens/cost are summed once per job+arm run_id (preflight excluded). Cost = list price of the lane's model.

| arm | trials | solved | fail | infra | missing | wall min | calls | failed calls | 429 | input M | cached % | output k | cost $ | $ / trial |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| karox6 | 36 | 28 | 8 | 0 | 0 | 694 | 8661 | 6295 | 6290 | 153.7 | 96 | 1742 | 6.19 | 0.172 |
| karox6b | 36 | 29 | 7 | 0 | 0 | 468 | 8293 | 6264 | 6259 | 113.9 | 96 | 1481 | 4.77 | 0.132 |

| # | task | karox6 | karox6b |
|---|---|---|---|
| 704 | h12-microsoft-fabric-cicd-844 | ✓10m | ✓7m |
| 705 | h12-getmoto-moto-9727 | ✓5m | ✓4m |
| 707 | h12-scrapy-scrapy-7255 | ✓16m | ✓11m |
| 716 | h12-aallan-vera-88 | ✓5m | ✓5m |
| 725 | h12-pipecat-ai-pipecat-3763 | ✗59m | ✗59m |
| 726 | h12-stfc-psyclone-3319 | ✓49m | ✓42m |
| 730 | h12-pipecat-ai-pipecat-3604 | ✗39m | ✗34m |
| 731 | h12-pipecat-ai-pipecat-3499 | ✓19m | ✓10m |
| 734 | h12-zauberzeug-nicegui-5602 | ✗59m | ✗16m |
| 737 | h12-pytest-dev-pyfakefs-1269 | ✓14m | ✓12m |
| 742 | h12-open-telemetry-opentelemetry-python-4862 | ✓13m | ✓14m |
| 743 | h12-deepset-ai-haystack-10362 | ✗23m | ✗11m |
| 745 | h12-getmoto-moto-9642 | ✓6m | ✓5m |
| 748 | h12-python-markdown-markdown-1587 | ✓39m | ✓33m |
| 753 | h12-beeware-briefcase-2651 | ✓16m | ✓3m |
| 755 | h12-reata-sqllineage-748 | ✓12m | ✓10m |
| 758 | h12-tobymao-sqlglot-6573 | ✗21m | ✗13m |
| 768 | h12-deepset-ai-haystack-10189 | ✗9m | ✓9m |
| 771 | h12-getmoto-moto-9549 | ✓2m | ✓1m |
| 773 | h12-pybamm-team-pybamm-5245 | ✓10m | ✓8m |
| 774 | h12-nilearn-nilearn-5905 | ✗17m | ✗4m |
| 775 | h12-sqlfluff-sqlfluff-7305 | ✓31m | ✓13m |
| 776 | h12-open-telemetry-opentelemetry-python-4819 | ✗11m | ✗9m |
| 778 | h12-brianpugh-cyclopts-728 | ✓15m | ✓16m |
| 782 | h12-conan-io-conan-19324 | ✓16m | ✓9m |
| 784 | h12-ag2ai-faststream-2701 | ✓10m | ✓4m |
| 788 | h12-tobymao-sqlglot-6409 | ✓8m | ✓5m |
| 792 | h12-cal-itp-benefits-3333 | ✓10m | ✓9m |
| 793 | h12-sympy-sympy-28662 | ✓34m | ✓26m |
| 796 | h12-zauberzeug-nicegui-5541 | ✓9m | ✓8m |
| 797 | h12-a2aproject-a2a-python-500 | ✓5m | ✓4m |
| 802 | h12-deepset-ai-haystack-9897 | ✓9m | ✓8m |
| 804 | h12-pybamm-team-pybamm-5274 | ✓24m | ✓15m |
| 805 | h12-python-wheel-build-fromager-875 | ✓4m | ✓8m |
| 806 | h12-brianpugh-cyclopts-693 | ✓7m | ✓9m |
| 810 | h12-kubeflow-pipelines-12414 | ✓59m | ✓14m |

## Problems

- trial exception ApiRateLimitError: 725 h12-pipecat-ai-pipecat-3763 karox6
- trial exception ApiRateLimitError: 725 h12-pipecat-ai-pipecat-3763 karox6b
- trial exception NetworkConnectionError: 734 h12-zauberzeug-nicegui-5602 karox6
- trial exception ApiRateLimitError: 810 h12-kubeflow-pipelines-12414 karox6
- 106/180 model calls failed: 704 h12-microsoft-fabric-cicd-844 karox6
- 150/187 model calls failed: 704 h12-microsoft-fabric-cicd-844 karox6b
- 51/105 model calls failed: 705 h12-getmoto-moto-9727 karox6
- 71/107 model calls failed: 705 h12-getmoto-moto-9727 karox6b
- 172/257 model calls failed: 707 h12-scrapy-scrapy-7255 karox6
- 189/241 model calls failed: 707 h12-scrapy-scrapy-7255 karox6b
- 100/138 model calls failed: 716 h12-aallan-vera-88 karox6
- 78/134 model calls failed: 716 h12-aallan-vera-88 karox6b
- 769/826 model calls failed: 725 h12-pipecat-ai-pipecat-3763 karox6
- 918/1010 model calls failed: 725 h12-pipecat-ai-pipecat-3763 karox6b
- 462/547 model calls failed: 726 h12-stfc-psyclone-3319 karox6
- 185/281 model calls failed: 726 h12-stfc-psyclone-3319 karox6b
- 471/580 model calls failed: 730 h12-pipecat-ai-pipecat-3604 karox6
- 549/632 model calls failed: 730 h12-pipecat-ai-pipecat-3604 karox6b
- 127/227 model calls failed: 731 h12-pipecat-ai-pipecat-3499 karox6
- 140/201 model calls failed: 731 h12-pipecat-ai-pipecat-3499 karox6b
- 234/352 model calls failed: 734 h12-zauberzeug-nicegui-5602 karox6
- 235/325 model calls failed: 734 h12-zauberzeug-nicegui-5602 karox6b
- 194/244 model calls failed: 737 h12-pytest-dev-pyfakefs-1269 karox6
- 222/264 model calls failed: 737 h12-pytest-dev-pyfakefs-1269 karox6b
- 228/283 model calls failed: 742 h12-open-telemetry-opentelemetry-python-4862 karox6
- 97/182 model calls failed: 742 h12-open-telemetry-opentelemetry-python-4862 karox6b
- 152/227 model calls failed: 743 h12-deepset-ai-haystack-10362 karox6
- 134/202 model calls failed: 743 h12-deepset-ai-haystack-10362 karox6b
- 61/93 model calls failed: 745 h12-getmoto-moto-9642 karox6
- 83/118 model calls failed: 745 h12-getmoto-moto-9642 karox6b
- 355/450 model calls failed: 748 h12-python-markdown-markdown-1587 karox6
- 340/394 model calls failed: 748 h12-python-markdown-markdown-1587 karox6b
- 38/98 model calls failed: 753 h12-beeware-briefcase-2651 karox6
- 50/79 model calls failed: 753 h12-beeware-briefcase-2651 karox6b
- 204/259 model calls failed: 755 h12-reata-sqllineage-748 karox6
- 147/206 model calls failed: 755 h12-reata-sqllineage-748 karox6b
- 106/174 model calls failed: 758 h12-tobymao-sqlglot-6573 karox6
- 286/341 model calls failed: 758 h12-tobymao-sqlglot-6573 karox6b
- 177/206 model calls failed: 768 h12-deepset-ai-haystack-10189 karox6
- 142/168 model calls failed: 768 h12-deepset-ai-haystack-10189 karox6b
- 24/41 model calls failed: 771 h12-getmoto-moto-9549 karox6
- 9/21 model calls failed: 771 h12-getmoto-moto-9549 karox6b
- 112/188 model calls failed: 773 h12-pybamm-team-pybamm-5245 karox6
- 125/158 model calls failed: 773 h12-pybamm-team-pybamm-5245 karox6b
- 86/131 model calls failed: 774 h12-nilearn-nilearn-5905 karox6
- 42/78 model calls failed: 774 h12-nilearn-nilearn-5905 karox6b
- 148/251 model calls failed: 775 h12-sqlfluff-sqlfluff-7305 karox6
- 142/230 model calls failed: 775 h12-sqlfluff-sqlfluff-7305 karox6b
- 129/188 model calls failed: 776 h12-open-telemetry-opentelemetry-python-4819 karox6
- 162/208 model calls failed: 776 h12-open-telemetry-opentelemetry-python-4819 karox6b
- 253/313 model calls failed: 778 h12-brianpugh-cyclopts-728 karox6
- 205/315 model calls failed: 778 h12-brianpugh-cyclopts-728 karox6b
- 65/151 model calls failed: 782 h12-conan-io-conan-19324 karox6
- 213/262 model calls failed: 782 h12-conan-io-conan-19324 karox6b
- 27/106 model calls failed: 784 h12-ag2ai-faststream-2701 karox6
- 73/127 model calls failed: 784 h12-ag2ai-faststream-2701 karox6b
- 46/94 model calls failed: 788 h12-tobymao-sqlglot-6409 karox6
- 100/127 model calls failed: 788 h12-tobymao-sqlglot-6409 karox6b
- 142/186 model calls failed: 792 h12-cal-itp-benefits-3333 karox6
- 190/228 model calls failed: 792 h12-cal-itp-benefits-3333 karox6b
- 331/376 model calls failed: 793 h12-sympy-sympy-28662 karox6
- 232/275 model calls failed: 793 h12-sympy-sympy-28662 karox6b
- 91/134 model calls failed: 796 h12-zauberzeug-nicegui-5541 karox6
- 61/119 model calls failed: 796 h12-zauberzeug-nicegui-5541 karox6b
- 101/127 model calls failed: 797 h12-a2aproject-a2a-python-500 karox6
- 51/79 model calls failed: 797 h12-a2aproject-a2a-python-500 karox6b
- 120/157 model calls failed: 802 h12-deepset-ai-haystack-9897 karox6
- 117/155 model calls failed: 802 h12-deepset-ai-haystack-9897 karox6b
- 188/276 model calls failed: 804 h12-pybamm-team-pybamm-5274 karox6
- 160/226 model calls failed: 804 h12-pybamm-team-pybamm-5274 karox6b
- 43/75 model calls failed: 805 h12-python-wheel-build-fromager-875 karox6
- 52/89 model calls failed: 805 h12-python-wheel-build-fromager-875 karox6b
- 100/164 model calls failed: 806 h12-brianpugh-cyclopts-693 karox6
- 130/205 model calls failed: 806 h12-brianpugh-cyclopts-693 karox6b
- 282/457 model calls failed: 810 h12-kubeflow-pipelines-12414 karox6
- 184/319 model calls failed: 810 h12-kubeflow-pipelines-12414 karox6b
- gateway error x5920 (karox6b): Too many concurrent requests (limit: N)
- gateway error x339 (karox6b): Too many concurrent requests (limit: N). Received Model Group=hardN-karoxNb
Available Mode
- gateway error x5 (karox6b): {'type': 'https://developers.cloudflare.com/support/troubleshooting/http-status-codes/clou
- gateway error x5945 (karox6): Too many concurrent requests (limit: N)
- gateway error x345 (karox6): Too many concurrent requests (limit: N). Received Model Group=hardN-karoxN
Available Model
- gateway error x5 (karox6): {'type': 'https://developers.cloudflare.com/support/troubleshooting/http-status-codes/clou
