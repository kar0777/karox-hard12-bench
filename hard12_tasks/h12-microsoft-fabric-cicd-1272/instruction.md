You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

[BUG] Real-Time Dashboard with an empty cluster URI looks up the KQL Database by data source name

### Library Version
main at 93e52bb

### Python Version
3.13

### Operating System
Linux

### Authentication Method
Other (reproduced with a stubbed API, no live workspace)

### What is the problem?
When `clusterUri` is empty, `replace_cluster_uri` in `src/fabric_cicd/_items/_kqldashboard.py` finds the KQL Database by the data source `name`. That is a display name inside the dashboard and can differ from the database name. #1105 fixed the equivalent lookup for KQL Queryset by using the logical ID.

### Steps to reproduce
1. Take `sample/workspace/NewRTDashboard_1.KQLDashboard` and the `TelemetryDataEH` Eventhouse.
2. In `RealTimeDashboard.json`, change the data source `name` from `TelemetryDataEH` to `My source`. Keep `database` unchanged.
3. Publish the Eventhouse, KQLDatabase and KQLDashboard item types.

### Expected behavior
The database is found through the `database` field, which holds its logical ID, and the cluster URI is filled in.

### Actual behavior
The publish fails with `Cannot find the KQL Database source with name 'My source' as it is not yet deployed.` If the data source is named like another deployed KQL Database, the publish succeeds but writes that other database's cluster URI.

### Is there an ideal solution?
Look up the KQL Database by logical ID, and keep the name as a fallback for databases that are not in the repository.

### Additional context
This happens in real repositories. A check covered 95 data sources with an empty `clusterUri` in public GitHub repositories that also contain a KQL Database. In 88 of them `database` is the logical ID of a KQL Database in the same repository, and in none it is a name. In 15 of them (some are copies of the same project) the data source name differs from the database name, for example in the Gateway Monitoring dashboard of `microsoft/fabric-toolbox`.

A dashboard definition without `dataSources` also fails, with `TypeError: 'NoneType' object is not iterable`.

