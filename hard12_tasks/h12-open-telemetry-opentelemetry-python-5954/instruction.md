You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

MeterProvider raises ValueError on empty or uppercase OTEL_METRICS_EXEMPLAR_FILTER

### Describe your environment

OS: Linux (Debian bookworm, Docker)
Python version: 3.12
SDK version: 1.46.0.dev (main @ 9ec2d31)
API version: 1.46.0.dev (main @ 9ec2d31)


### What happened?

- MeterProvider() raises ValueError when OTEL_METRICS_EXEMPLAR_FILTER is empty, uppercase, padded with spaces, or unknown.
- An empty value is common in Kubernetes manifests, so the app fails to start.

### Steps to Reproduce

```python
import os
from opentelemetry.sdk.metrics import MeterProvider

for v in ["TRACE_BASED", "", " always_on ", "bogus"]:
    os.environ["OTEL_METRICS_EXEMPLAR_FILTER"] = v
    try:
        MeterProvider(shutdown_on_exit=False)
        print(repr(v), "-> ok")
    except Exception as e:
        print(repr(v), "->", type(e).__name__, e)
```

### Expected Result

- Values are read case-insensitively, with surrounding spaces ignored.
- An empty value counts as unset and uses trace_based.
- An unknown value logs a warning and uses trace_based instead of crashing.

### Actual Result

```
'TRACE_BASED' -> ValueError Unknown exemplar filter 'TRACE_BASED'.
'' -> ValueError Unknown exemplar filter ''.
' always_on ' -> ValueError Unknown exemplar filter ' always_on '.
'bogus' -> ValueError Unknown exemplar filter 'bogus'.
```

### Additional context

- The code is _get_exemplar_filter in opentelemetry-sdk/src/opentelemetry/sdk/metrics/_internal/__init__.py.
- The proposed fix is to strip, lowercase, then warn and fall back.
- Optional: OTEL_EXPORTER_OTLP_PROTOCOL and OTEL_PROPAGATORS have the same case problem.

### Would you like to implement a fix?

Yes

### Tip

<sub>[React](https://github.blog/news-insights/product-news/add-reactions-to-pull-requests-issues-and-comments/) with 👍 to help prioritize this issue. Please use comments to provide useful context, avoiding `+1` or `me too`, to help us triage it. Learn more [here](https://opentelemetry.io/community/end-user/issue-participation/).</sub>
