# Run report

Solved = Harbor verifier reward 1 (the task's own tests). Status: ✓ PASS, ✗ FAIL, ! INFRA, ? MISSING. Audit calls/tokens/cost are summed once per job+arm run_id (preflight excluded). Cost = list price of the lane's model.

| arm | trials | solved | fail | infra | missing | wall min | calls | failed calls | 429 | input M | cached % | output k | cost $ | $ / trial |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| karox6 | 45 | 29 | 16 | 0 | 0 | 962 | 11056 | 7729 | 7713 | 228.3 | 97 | 1908 | 8.72 | 0.194 |
| karox6b | 45 | 28 | 17 | 0 | 0 | 868 | 11096 | 7780 | 7761 | 229.3 | 97 | 1988 | 8.81 | 0.196 |

| # | task | karox6 | karox6b |
|---|---|---|---|
| 812 | h12-graphistry-pygraphistry-2433 | ✗46m | ✗53m |
| 814 | h12-docling-project-docling-5498 | ✓6m | ✓7m |
| 815 | h12-tobymao-sqlglot-9421 | ✗18m | ✗22m |
| 817 | h12-a2aproject-a2a-python-1540 | ✗4m | ✗4m |
| 820 | h12-mempalace-mempalace-3087 | ✓22m | ✓20m |
| 821 | h12-nesquena-hermes-webui-9346 | ✓6m | ✓8m |
| 822 | h12-deepset-ai-haystack-13513 | ✓8m | ✓7m |
| 824 | h12-agentscope-ai-qwenpaw-8100 | ✗48m | ✗52m |
| 825 | h12-pypsa-pypsa-2226 | ✓59m | ✓36m |
| 826 | h12-a2aproject-a2a-python-1519 | ✓10m | ✓7m |
| 833 | h12-microsoft-fabric-cicd-1205 | ✗4m | ✗16m |
| 834 | h12-pipecat-ai-pipecat-5912 | ✓24m | ✓13m |
| 835 | h12-zauberzeug-nicegui-6543 | ✓39m | ✓44m |
| 836 | h12-pdm-project-pdm-4030 | ✓10m | ✓9m |
| 839 | h12-ag2ai-faststream-3365 | ✗19m | ✗17m |
| 843 | h12-conan-io-conan-20557 | ✓17m | ✓17m |
| 846 | h12-ag2ai-faststream-3375 | ✓25m | ✓16m |
| 847 | h12-pydicom-pydicom-2436 | ✓41m | ✓23m |
| 848 | h12-microsoft-fabric-cicd-1195 | ✗17m | ✓16m |
| 853 | h12-uxarray-uxarray-1918 | ✗26m | ✗27m |
| 854 | h12-nilearn-nilearn-5787 | ✗39m | ✗38m |
| 855 | h12-conan-io-conan-19078 | ✓3m | ✓6m |
| 856 | h12-imperialcollegelondon-procat-436 | ✓13m | ✓13m |
| 858 | h12-reata-sqllineage-734 | ✗15m | ✗10m |
| 860 | h12-conan-io-conan-19038 | ✗50m | ✗33m |
| 862 | h12-zauberzeug-nicegui-5253 | ✓28m | ✗59m |
| 864 | h12-deepset-ai-haystack-10029 | ✓7m | ✓9m |
| 865 | h12-tobymao-sqlglot-6176 | ✓23m | ✓35m |
| 866 | h12-tobymao-sqlglot-6201 | ✓17m | ✓14m |
| 869 | h12-pytest-dev-pyfakefs-1236 | ✓8m | ✓8m |
| 870 | h12-brianpugh-cyclopts-633 | ✓9m | ✓8m |
| 871 | h12-stfc-psyclone-3191 | ✗36m | ✗37m |
| 875 | h12-reata-sqllineage-726 | ✓11m | ✓14m |
| 876 | h12-a2aproject-a2a-python-498 | ✗7m | ✗7m |
| 878 | h12-databricks-dbt-databricks-1240 | ✗9m | ✗8m |
| 882 | h12-pycqa-isort-1965 | ✓9m | ✓15m |
| 884 | h12-open-telemetry-opentelemetry-python-4677 | ✓12m | ✓10m |
| 889 | h12-idaholab-montepy-822 | ✓6m | ✓8m |
| 890 | h12-getmoto-moto-9350 | ✗11m | ✗8m |
| 891 | h12-zauberzeug-nicegui-5171 | ✓48m | ✗59m |
| 892 | h12-tobymao-sqlglot-5958 | ✓10m | ✓10m |
| 896 | h12-reata-sqllineage-722 | ✓20m | ✓20m |
| 897 | h12-zauberzeug-nicegui-5129 | ✓59m | ✓7m |
| 899 | h12-sqlfluff-sqlfluff-7168 | ✓59m | ✓11m |
| 905 | h12-python-wheel-build-fromager-775 | ✗4m | ✗4m |

## Problems

- trial exception ApiRateLimitError: 825 h12-pypsa-pypsa-2226 karox6
- trial exception NetworkConnectionError: 862 h12-zauberzeug-nicegui-5253 karox6b
- trial exception ApiRateLimitError: 891 h12-zauberzeug-nicegui-5171 karox6b
- trial exception ApiRateLimitError: 897 h12-zauberzeug-nicegui-5129 karox6
- trial exception ApiRateLimitError: 899 h12-sqlfluff-sqlfluff-7168 karox6
- 189/365 model calls failed: 812 h12-graphistry-pygraphistry-2433 karox6
- 241/371 model calls failed: 812 h12-graphistry-pygraphistry-2433 karox6b
- 41/83 model calls failed: 814 h12-docling-project-docling-5498 karox6
- 108/150 model calls failed: 814 h12-docling-project-docling-5498 karox6b
- 210/293 model calls failed: 815 h12-tobymao-sqlglot-9421 karox6
- 247/344 model calls failed: 815 h12-tobymao-sqlglot-9421 karox6b
- 35/75 model calls failed: 817 h12-a2aproject-a2a-python-1540 karox6
- 60/90 model calls failed: 817 h12-a2aproject-a2a-python-1540 karox6b
- 219/293 model calls failed: 820 h12-mempalace-mempalace-3087 karox6
- 180/247 model calls failed: 820 h12-mempalace-mempalace-3087 karox6b
- 55/107 model calls failed: 821 h12-nesquena-hermes-webui-9346 karox6
- 107/158 model calls failed: 821 h12-nesquena-hermes-webui-9346 karox6b
- 116/167 model calls failed: 822 h12-deepset-ai-haystack-13513 karox6
- 46/104 model calls failed: 822 h12-deepset-ai-haystack-13513 karox6b
- 312/552 model calls failed: 824 h12-agentscope-ai-qwenpaw-8100 karox6
- 387/599 model calls failed: 824 h12-agentscope-ai-qwenpaw-8100 karox6b
- 279/362 model calls failed: 825 h12-pypsa-pypsa-2226 karox6
- 215/324 model calls failed: 825 h12-pypsa-pypsa-2226 karox6b
- 85/162 model calls failed: 826 h12-a2aproject-a2a-python-1519 karox6
- 118/158 model calls failed: 826 h12-a2aproject-a2a-python-1519 karox6b
- 61/83 model calls failed: 833 h12-microsoft-fabric-cicd-1205 karox6
- 71/133 model calls failed: 833 h12-microsoft-fabric-cicd-1205 karox6b
- 126/201 model calls failed: 834 h12-pipecat-ai-pipecat-5912 karox6
- 145/199 model calls failed: 834 h12-pipecat-ai-pipecat-5912 karox6b
- 259/323 model calls failed: 835 h12-zauberzeug-nicegui-6543 karox6
- 290/357 model calls failed: 835 h12-zauberzeug-nicegui-6543 karox6b
- 102/142 model calls failed: 836 h12-pdm-project-pdm-4030 karox6
- 112/155 model calls failed: 836 h12-pdm-project-pdm-4030 karox6b
- 259/324 model calls failed: 839 h12-ag2ai-faststream-3365 karox6
- 265/317 model calls failed: 839 h12-ag2ai-faststream-3365 karox6b
- 129/180 model calls failed: 843 h12-conan-io-conan-20557 karox6
- 254/278 model calls failed: 843 h12-conan-io-conan-20557 karox6b
- 185/325 model calls failed: 846 h12-ag2ai-faststream-3375 karox6
- 242/350 model calls failed: 846 h12-ag2ai-faststream-3375 karox6b
- 13/38 model calls failed: 847 h12-pydicom-pydicom-2436 karox6b
- 266/341 model calls failed: 848 h12-microsoft-fabric-cicd-1195 karox6
- 303/383 model calls failed: 848 h12-microsoft-fabric-cicd-1195 karox6b
- 162/224 model calls failed: 853 h12-uxarray-uxarray-1918 karox6
- 239/299 model calls failed: 853 h12-uxarray-uxarray-1918 karox6b
- 479/603 model calls failed: 854 h12-nilearn-nilearn-5787 karox6
- 493/598 model calls failed: 854 h12-nilearn-nilearn-5787 karox6b
- 64/89 model calls failed: 855 h12-conan-io-conan-19078 karox6
- 19/57 model calls failed: 855 h12-conan-io-conan-19078 karox6b
- 171/227 model calls failed: 856 h12-imperialcollegelondon-procat-436 karox6
- 179/238 model calls failed: 856 h12-imperialcollegelondon-procat-436 karox6b
- 118/194 model calls failed: 858 h12-reata-sqllineage-734 karox6
- 134/190 model calls failed: 858 h12-reata-sqllineage-734 karox6b
- 494/628 model calls failed: 860 h12-conan-io-conan-19038 karox6
- 337/481 model calls failed: 860 h12-conan-io-conan-19038 karox6b
- 210/283 model calls failed: 862 h12-zauberzeug-nicegui-5253 karox6
- 157/278 model calls failed: 862 h12-zauberzeug-nicegui-5253 karox6b
- 69/130 model calls failed: 864 h12-deepset-ai-haystack-10029 karox6
- 116/204 model calls failed: 864 h12-deepset-ai-haystack-10029 karox6b
- 289/340 model calls failed: 865 h12-tobymao-sqlglot-6176 karox6
- 176/276 model calls failed: 865 h12-tobymao-sqlglot-6176 karox6b
- 148/197 model calls failed: 866 h12-tobymao-sqlglot-6201 karox6
- 79/144 model calls failed: 866 h12-tobymao-sqlglot-6201 karox6b
- 87/151 model calls failed: 869 h12-pytest-dev-pyfakefs-1236 karox6
- 92/153 model calls failed: 869 h12-pytest-dev-pyfakefs-1236 karox6b
- 138/187 model calls failed: 870 h12-brianpugh-cyclopts-633 karox6
- 136/187 model calls failed: 870 h12-brianpugh-cyclopts-633 karox6b
- 238/351 model calls failed: 871 h12-stfc-psyclone-3191 karox6
- 366/470 model calls failed: 871 h12-stfc-psyclone-3191 karox6b
- 221/281 model calls failed: 875 h12-reata-sqllineage-726 karox6
- 118/203 model calls failed: 875 h12-reata-sqllineage-726 karox6b
- 141/202 model calls failed: 876 h12-a2aproject-a2a-python-498 karox6
- 97/172 model calls failed: 876 h12-a2aproject-a2a-python-498 karox6b
- 142/190 model calls failed: 878 h12-databricks-dbt-databricks-1240 karox6
- 107/146 model calls failed: 878 h12-databricks-dbt-databricks-1240 karox6b
- 161/210 model calls failed: 882 h12-pycqa-isort-1965 karox6
- 62/147 model calls failed: 882 h12-pycqa-isort-1965 karox6b
- 145/220 model calls failed: 884 h12-open-telemetry-opentelemetry-python-4677 karox6
- 165/224 model calls failed: 884 h12-open-telemetry-opentelemetry-python-4677 karox6b
- 127/162 model calls failed: 889 h12-idaholab-montepy-822 karox6
- 98/146 model calls failed: 889 h12-idaholab-montepy-822 karox6b
- 123/197 model calls failed: 890 h12-getmoto-moto-9350 karox6
- 91/139 model calls failed: 890 h12-getmoto-moto-9350 karox6b
- 428/551 model calls failed: 891 h12-zauberzeug-nicegui-5171 karox6
- 314/476 model calls failed: 891 h12-zauberzeug-nicegui-5171 karox6b
- 103/180 model calls failed: 892 h12-tobymao-sqlglot-5958 karox6
- 99/169 model calls failed: 892 h12-tobymao-sqlglot-5958 karox6b
- 231/357 model calls failed: 896 h12-reata-sqllineage-722 karox6
- 403/467 model calls failed: 896 h12-reata-sqllineage-722 karox6b
- 137/191 model calls failed: 897 h12-zauberzeug-nicegui-5129 karox6
- 98/139 model calls failed: 897 h12-zauberzeug-nicegui-5129 karox6b
- 95/186 model calls failed: 899 h12-sqlfluff-sqlfluff-7168 karox6
- 148/254 model calls failed: 899 h12-sqlfluff-sqlfluff-7168 karox6b
- 71/96 model calls failed: 905 h12-python-wheel-build-fromager-775 karox6
- 53/84 model calls failed: 905 h12-python-wheel-build-fromager-775 karox6b
- gateway error x7384 (karox6b): Too many concurrent requests (limit: N)
- gateway error x377 (karox6b): Too many concurrent requests (limit: N). Received Model Group=hardN-karoxNb
Available Mode
- gateway error x19 (karox6b): {'type': 'https://developers.cloudflare.com/support/troubleshooting/http-status-codes/clou
- gateway error x7355 (karox6): Too many concurrent requests (limit: N)
- gateway error x358 (karox6): Too many concurrent requests (limit: N). Received Model Group=hardN-karoxN
Available Model
- gateway error x16 (karox6): {'type': 'https://developers.cloudflare.com/support/troubleshooting/http-status-codes/clou
