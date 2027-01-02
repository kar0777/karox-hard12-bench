You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

ecs: list_task_definitions ignores maxResults and sort

`list_task_definitions` only reads `familyPrefix` and `status`.
`maxResults`, `nextToken` and `sort` are ignored.

## Expected

- With `maxResults`, at most that many ARNs are returned, plus a `nextToken` when more are available.
- With `sort="DESC"`, the newest revision in a family comes first (the API reference: "Setting this parameter to DESC reverses the sort order on family name and revision").

## Actual

- `maxResults=1` returns all ARNs, and no `nextToken` is returned.
- `sort="DESC"` returns the same ascending order as the default.

## Reproduce

```python
import boto3
from moto import mock_aws


@mock_aws
def main():
    ecs = boto3.client("ecs", region_name="us-east-1")
    for _ in range(3):
        ecs.register_task_definition(
            family="app",
            containerDefinitions=[{"name": "c", "image": "busybox", "memory": 128}],
        )

    resp = ecs.list_task_definitions(familyPrefix="app", maxResults=1)
    print("maxResults=1:", resp["taskDefinitionArns"], "nextToken =", resp.get("nextToken"))

    resp = ecs.list_task_definitions(familyPrefix="app", sort="DESC")
    print("sort=DESC:", resp["taskDefinitionArns"])


main()
```

Output:

```
maxResults=1: ['arn:aws:ecs:us-east-1:123456789012:task-definition/app:1', 'arn:aws:ecs:us-east-1:123456789012:task-definition/app:2', 'arn:aws:ecs:us-east-1:123456789012:task-definition/app:3'] nextToken = None
sort=DESC: ['arn:aws:ecs:us-east-1:123456789012:task-definition/app:1', 'arn:aws:ecs:us-east-1:123456789012:task-definition/app:2', 'arn:aws:ecs:us-east-1:123456789012:task-definition/app:3']
```

Expected: `maxResults=1` returns only `app:1` with a `nextToken`, and `sort="DESC"` returns `app:3`, `app:2`, `app:1`.

## Versions

- moto 5.2.7 (installed from PyPI), Python mocks (`mock_aws`)
- boto3 1.44.23, botocore 1.44.23
- Python 3.12.14, Linux x86_64
- The same code is still on master (198484c).

