# Run report

Solved = Harbor verifier reward 1 (the task's own tests). Status: ✓ PASS, ✗ FAIL, ! INFRA, ? MISSING. Audit calls/tokens/cost are summed once per job+arm run_id (preflight excluded). Cost = list price of the lane's model.

| arm | trials | solved | fail | infra | missing | wall min | calls | failed calls | 429 | input M | cached % | output k | cost $ | $ / trial |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| karox6 | 19 | 14 | 5 | 0 | 0 | 71 | 360 | 0 | 0 | 10.9 | 94 | 257 | 2.98 | 0.157 |
| karox6b | 19 | 16 | 3 | 0 | 0 | 58 | 315 | 0 | 0 | 8.4 | 93 | 208 | 2.44 | 0.128 |

| # | task | karox6 | karox6b |
|---|---|---|---|
| 660 | h12-aallan-vera-287 | ✓6m | ✓5m |
| 664 | h12-python-wheel-build-fromager-959 | ✓1m | ✓1m |
| 666 | h12-graphistry-pygraphistry-1053 | ✓8m | ✓4m |
| 673 | h12-qbraid-pyqasm-306 | ✗1m | ✓2m |
| 674 | h12-idaholab-montepy-929 | ✓1m | ✓1m |
| 675 | h12-pycqa-isort-2474 | ✓2m | ✓2m |
| 676 | h12-open-telemetry-opentelemetry-python-5011 | ✓1m | ✓1m |
| 677 | h12-graphistry-pygraphistry-1020 | ✗5m | ✗3m |
| 681 | h12-zauberzeug-nicegui-5946 | ✓17m | ✓8m |
| 684 | h12-copier-org-copier-2548 | ✓6m | ✓10m |
| 685 | h12-sympy-sympy-29370 | ✓1m | ✓3m |
| 686 | h12-pyinfra-dev-pyinfra-1574 | ✓0m | ✓1m |
| 688 | h12-tox-dev-tox-3904 | ✗5m | ✗4m |
| 690 | h12-ag2ai-faststream-2817 | ✓1m | ✓1m |
| 691 | h12-vprusso-toqito-1484 | ✗1m | ✓1m |
| 692 | h12-copier-org-copier-2591 | ✓8m | ✓7m |
| 693 | h12-open-telemetry-opentelemetry-python-4934 | ✓2m | ✓2m |
| 694 | h12-idaholab-montepy-933 | ✗1m | ✗1m |
| 695 | h12-a2aproject-a2a-python-743 | ✓4m | ✓2m |

## Problems

- none
