You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

[Bug]: validate_push_notification_url raises on a malformed hostname and accepts fec0::/10

### What happened?

Two problems in `validate_push_notification_url`, both on `main` at `3cf42e4`:

1. **A malformed hostname raises instead of being rejected.** A hostname with an empty label (`http://a..b/hook`) or a label longer than 63 characters makes the resolver raise `UnicodeError`. The function only catches `OSError` ([here](https://github.com/a2aproject/a2a-python/blob/3cf42e41727d944c91c636a1139ee696f2b3172b/src/a2a/utils/push_url_validator.py#L76-L83)), so the exception escapes. The request handlers do not catch validator exceptions ([v2](https://github.com/a2aproject/a2a-python/blob/3cf42e41727d944c91c636a1139ee696f2b3172b/src/a2a/server/request_handlers/default_request_handler_v2.py#L231), [legacy](https://github.com/a2aproject/a2a-python/blob/3cf42e41727d944c91c636a1139ee696f2b3172b/src/a2a/server/request_handlers/default_request_handler.py#L178)), so `CreateTaskPushNotificationConfig` answers HTTP 500 instead of 400. The docstring says a host that cannot be resolved is rejected.

2. **`fec0::/10` is accepted.** The deprecated IPv6 site-local range is not a public destination, but `ipaddress` reports `is_global == True` for it (checked on Python 3.10, 3.13 and 3.14), so [`_ip_is_blocked`](https://github.com/a2aproject/a2a-python/blob/3cf42e41727d944c91c636a1139ee696f2b3172b/src/a2a/utils/push_url_validator.py#L28-L35) lets it through. This is the same kind of gap as the 100.64.0.0/10 one fixed in #1326.

**Expected**

Both kinds of URL are rejected: the validator returns `False`, and the create call answers 400 like it does for `http://10.0.0.1/hook`.

**Reproduction**

```python
import asyncio
import logging

from starlette.applications import Starlette
from starlette.testclient import TestClient

from a2a.server.agent_execution import AgentExecutor
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes.rest_routes import create_rest_routes
from a2a.server.tasks.inmemory_push_notification_config_store import (
    InMemoryPushNotificationConfigStore,
)
from a2a.server.tasks.inmemory_task_store import InMemoryTaskStore
from a2a.types.a2a_pb2 import (
    AgentCapabilities,
    AgentCard,
    Task,
    TaskState,
    TaskStatus,
)
from a2a.utils.push_url_validator import validate_push_notification_url

logging.disable(logging.CRITICAL)
URLS = (
    'http://10.0.0.1/hook',
    'http://a..b/hook',
    'http://' + 'a' * 64 + '.example.com/hook',
    'http://[fec0::1]/hook',
)


async def direct() -> None:
    for url in URLS:
        try:
            result = await validate_push_notification_url(url)
        except Exception as e:
            result = f'RAISED {type(e).__name__}: {e}'
        print(f'validate({url[:30]!r}) -> {result}')


class Agent(AgentExecutor):
    async def execute(self, context, event_queue):
        await event_queue.enqueue_event(
            Task(
                id=context.task_id,
                context_id=context.context_id,
                status=TaskStatus(state=TaskState.TASK_STATE_INPUT_REQUIRED),
            )
        )

    async def cancel(self, context, event_queue):
        pass


asyncio.run(direct())
handler = DefaultRequestHandler(
    agent_executor=Agent(),
    task_store=InMemoryTaskStore(),
    agent_card=AgentCard(
        name='n', capabilities=AgentCapabilities(push_notifications=True)
    ),
    push_config_store=InMemoryPushNotificationConfigStore(),
    push_url_validator=validate_push_notification_url,
)
client = TestClient(
    Starlette(routes=create_rest_routes(handler)), raise_server_exceptions=False
)
headers = {'A2A-Version': '1.0'}
task_id = client.post(
    '/message:send',
    json={'message': {'messageId': 'm', 'role': 'ROLE_USER', 'parts': [{'text': 'hi'}]}},
    headers=headers,
).json()['task']['id']
for url in URLS:
    r = client.post(
        f'/tasks/{task_id}/pushNotificationConfigs', json={'url': url}, headers=headers
    )
    print(f'POST pushNotificationConfigs {url[:30]!r} -> {r.status_code} {r.text[:75]}')
```

I have a fix with tests and will open a PR.

### Relevant log output

```shell
validate('http://10.0.0.1/hook') -> False
validate('http://a..b/hook') -> RAISED UnicodeError: encoding with 'idna' codec failed (UnicodeError: label empty or too long)
validate('http://aaaaaaaaaaaaaaaaaaaaaaa') -> RAISED UnicodeError: encoding with 'idna' codec failed (UnicodeError: label empty or too long)
validate('http://[fec0::1]/hook') -> True
POST pushNotificationConfigs 'http://10.0.0.1/hook' -> 400 {"error":{"code":400,"status":"INVALID_ARGUMENT","message":"Invalid push no
POST pushNotificationConfigs 'http://a..b/hook' -> 500 {"error":{"code":500,"status":"INTERNAL","message":"unknown exception"}}
POST pushNotificationConfigs 'http://aaaaaaaaaaaaaaaaaaaaaaa' -> 500 {"error":{"code":500,"status":"INTERNAL","message":"unknown exception"}}
POST pushNotificationConfigs 'http://[fec0::1]/hook' -> 200 {"id":"89906ecf-ae4a-4e43-b614-7827a05f52a2","taskId":"89906ecf-ae4a-4e43-b
```

### Code of Conduct

- [x] I agree to follow this project's Code of Conduct

