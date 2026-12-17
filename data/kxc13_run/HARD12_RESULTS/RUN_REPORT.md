# Run report

Solved = Harbor verifier reward 1 (the task's own tests). Status: ✓ PASS, ✗ FAIL, ! INFRA, ? MISSING. Audit calls/tokens/cost are summed once per job+arm run_id (preflight excluded). Cost = list price of the lane's model.

| arm | trials | solved | fail | infra | missing | wall min | calls | failed calls | 429 | input M | cached % | output k | cost $ | $ / trial |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| karox6 | 45 | 27 | 18 | 0 | 0 | 692 | 3233 | 4 | 0 | 242.2 | 97 | 2135 | 9.27 | 0.206 |
| karox6b | 37 | 22 | 15 | 0 | 0 | 326 | 2049 | 3 | 0 | 135.2 | 96 | 1353 | 5.34 | 0.144 |
| codex | 45 | 28 | 17 | 0 | 0 | 150 | 1733 | 4 | 0 | 68.2 | 89 | 524 | 3.20 | 0.071 |

| # | task | karox6 | karox6b | codex |
|---|---|---|---|---|
| 812 | h12-graphistry-pygraphistry-2433 | ✗42m | ✗19m | ✗18m |
| 814 | h12-docling-project-docling-5498 | ✓5m | ✓8m | ✓2m |
| 815 | h12-tobymao-sqlglot-9421 | ✗18m | ✗20m | ✗3m |
| 817 | h12-a2aproject-a2a-python-1540 | ✗4m | ✗5m | ✗3m |
| 820 | h12-mempalace-mempalace-3087 | ✓17m | ✓14m | ✓2m |
| 821 | h12-nesquena-hermes-webui-9346 | ✓6m | ✓4m | ✗2m |
| 822 | h12-deepset-ai-haystack-13513 | ✓4m | ✓9m | ✓7m |
| 824 | h12-agentscope-ai-qwenpaw-8100 | ✗49m | ✗39m | ✗4m |
| 825 | h12-pypsa-pypsa-2226 | ✓53m | ✓11m | ✓3m |
| 826 | h12-a2aproject-a2a-python-1519 | ✗5m | ✓7m | ✓3m |
| 833 | h12-microsoft-fabric-cicd-1205 | ✗2m | ✗2m | ✗1m |
| 834 | h12-pipecat-ai-pipecat-5912 | ✓9m | ✓3m | ✓1m |
| 835 | h12-zauberzeug-nicegui-6543 | ✓8m | ✓4m | ✓2m |
| 836 | h12-pdm-project-pdm-4030 | ✓9m | ✓1m | ✓1m |
| 839 | h12-ag2ai-faststream-3365 | ✗6m | ✗3m | ✓2m |
| 843 | h12-conan-io-conan-20557 | ✓10m | ✓3m | ✗2m |
| 846 | h12-ag2ai-faststream-3375 | ✓48m | ✗7m | ✗2m |
| 847 | h12-pydicom-pydicom-2436 | ✓59m | ✓0m | ✓1m |
| 848 | h12-microsoft-fabric-cicd-1195 | ✗12m | ✗6m | ✗6m |
| 853 | h12-uxarray-uxarray-1918 | ✗21m | ✗25m | ✗7m |
| 854 | h12-nilearn-nilearn-5787 | ✗24m | ✗14m | ✗11m |
| 855 | h12-conan-io-conan-19078 | ✓4m | ✓2m | ✓2m |
| 856 | h12-imperialcollegelondon-procat-436 | ✓7m | ✓5m | ✓3m |
| 858 | h12-reata-sqllineage-734 | ✗10m | ✗12m | ✗3m |
| 860 | h12-conan-io-conan-19038 | ✓39m | ✗32m | ✗7m |
| 862 | h12-zauberzeug-nicegui-5253 | ✓19m | ✓10m | ✓5m |
| 864 | h12-deepset-ai-haystack-10029 | ✓6m | ✓5m | ✓2m |
| 865 | h12-tobymao-sqlglot-6176 | ✓10m | ✓10m | ✓3m |
| 866 | h12-tobymao-sqlglot-6201 | ✓6m | — | ✓2m |
| 869 | h12-pytest-dev-pyfakefs-1236 | ✓4m | — | ✓1m |
| 870 | h12-brianpugh-cyclopts-633 | ✓2m | — | ✓1m |
| 871 | h12-stfc-psyclone-3191 | ✓26m | — | ✓2m |
| 875 | h12-reata-sqllineage-726 | ✓7m | — | ✓4m |
| 876 | h12-a2aproject-a2a-python-498 | ✗4m | — | ✗2m |
| 878 | h12-databricks-dbt-databricks-1240 | ✗11m | — | ✗2m |
| 882 | h12-pycqa-isort-1965 | ✓8m | — | ✓3m |
| 884 | h12-open-telemetry-opentelemetry-python-4677 | ✓11m | ✓5m | ✓1m |
| 889 | h12-idaholab-montepy-822 | ✗4m | ✗7m | ✗3m |
| 890 | h12-getmoto-moto-9350 | ✗6m | ✗3m | ✗1m |
| 891 | h12-zauberzeug-nicegui-5171 | ✗59m | ✓12m | ✓5m |
| 892 | h12-tobymao-sqlglot-5958 | ✓9m | ✓4m | ✓2m |
| 896 | h12-reata-sqllineage-722 | ✓13m | ✓3m | ✓3m |
| 897 | h12-zauberzeug-nicegui-5129 | ✓6m | ✓2m | ✓5m |
| 899 | h12-sqlfluff-sqlfluff-7168 | ✗6m | ✗8m | ✓3m |
| 905 | h12-python-wheel-build-fromager-775 | ✗3m | ✓2m | ✓2m |

## Problems

- harbor failed: hard12-kxc13-866-h12-tobymao-sqlglot-6201 (rc=1)
- harbor failed: hard12-kxc13-869-h12-pytest-dev-pyfakefs-1236 (rc=1)
- harbor failed: hard12-kxc13-870-h12-brianpugh-cyclopts-633 (rc=1)
- harbor failed: hard12-kxc13-871-h12-stfc-psyclone-3191 (rc=1)
- harbor failed: hard12-kxc13-875-h12-reata-sqllineage-726 (rc=1)
- harbor failed: hard12-kxc13-876-h12-a2aproject-a2a-python-498 (rc=1)
- harbor failed: hard12-kxc13-878-h12-databricks-dbt-databricks-1240 (rc=1)
- harbor failed: hard12-kxc13-882-h12-pycqa-isort-1965 (rc=1)
- trial exception NonZeroAgentExitCodeError: 847 h12-pydicom-pydicom-2436 karox6
- trial exception NonZeroAgentExitCodeError: 891 h12-zauberzeug-nicegui-5171 karox6
- gateway error x4 (karox6): {'type': 'https://developers.cloudflare.com/support/troubleshooting/http-status-codes/clou
- gateway error x4 (codex): {'type': 'https://developers.cloudflare.com/support/troubleshooting/http-status-codes/clou
- gateway error x3 (karox6b): {'type': 'https://developers.cloudflare.com/support/troubleshooting/http-status-codes/clou
