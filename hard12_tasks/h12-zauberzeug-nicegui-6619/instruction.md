You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Random `KeyError: 'REQUEST_METHOD'`

### First Check

- [x] I added a very descriptive title here.
- [x] This is not a security issue (those should be reported via the [security advisory](https://github.com/zauberzeug/nicegui/security/advisories/new) instead).
- [x] This is not a Q&A. I am sure something is wrong with NiceGUI or its documentation.
- [x] I used the GitHub search to find a similar [issue](https://github.com/zauberzeug/nicegui/issues) and came up empty.

### Example Code

```python

```

### Description

Randomly while my app is running I get a traceback with `KeyError: 'REQUEST_METHOD'` which comes from `engineio`.  I haven't been able to figure out what triggers it, but I found a related issue on the python-engineio github issues page [here](https://github.com/miguelgrinberg/python-engineio/issues/464).  I honestly don't know if this is something in my code that's triggering this or if it is triggered by something within NiceGUI.  

<details>
<summary> FULL TRACEBACK </summary>

    ```python
    ERROR:    Exception in ASGI application
      + Exception Group Traceback (most recent call last):
      |   File "C:\dev\project\.venv\Lib\site-packages\starlette\_utils.py", line 104, in create_collapsing_task_group
      |     async with anyio.create_task_group() as tg:
      |                ~~~~~~~~~~~~~~~~~~~~~~~^^
      |   File "C:\dev\project\.venv\Lib\site-packages\anyio\_backends\_asyncio.py", line 871, in __aexit__
      |     raise BaseExceptionGroup(
      |         "unhandled errors in a TaskGroup", self._exceptions
      |     ) from None
      | ExceptionGroup: unhandled errors in a TaskGroup (1 sub-exception)
      +-+---------------- 1 ----------------
        | Traceback (most recent call last):
        |   File "C:\dev\project\.venv\Lib\site-packages\uvicorn\protocols\http\httptools_impl.py", line 420, in run_asgi
        |     result = await app(  # type: ignore[func-returns-value]
        |              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        |         self.scope, self.receive, self.send
        |         ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        |     )
        |     ^
        |   File "C:\dev\project\.venv\Lib\site-packages\uvicorn\middleware\proxy_headers.py", line 63, in __call__
        |     return await self.app(scope, receive, send)
        |            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        |   File "C:\dev\project\.venv\Lib\site-packages\fastapi\applications.py", line 1224, in __call__
        |     await super().__call__(scope, receive, send)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\applications.py", line 96, in __call__
        |     await self.middleware_stack(scope, receive, send)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\errors.py", line 176, in __call__
        |     response = await self.handler(request, exc)  # type: ignore[assignment, arg-type]
        |                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        |   File "C:\dev\project\.venv\Lib\site-packages\nicegui\nicegui.py", line 192, in _exception_handler_500
        |     raise exception  # Simply return "Internal Server Error", just like FastAPI would do
        |     ^^^^^^^^^^^^^^^
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\errors.py", line 164, in __call__
        |     await self.app(scope, receive, _send)
        |   File "C:\dev\project\.venv\Lib\site-packages\fastapi\telemetry\_asgi.py", line 151, in __call__
        |     await self.app(scope, receive, send)
        |   File "C:\dev\project\.venv\Lib\site-packages\fastapi\_body_limit.py", line 80, in __call__
        |     await self.app(scope, receive, send)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\sessions.py", line 92, in __call__
        |     await self.app(scope, receive, send_wrapper)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 203, in __call__
        |     response = await self.dispatch_func(request, call_next)
        |                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        |   File "C:\dev\project\.venv\Lib\site-packages\nicegui\storage.py", line 44, in dispatch
        |     response = await call_next(request)
        |                ^^^^^^^^^^^^^^^^^^^^^^^^
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 179, in call_next
        |     raise app_exc from app_exc.__cause__ or app_exc.__context__
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 149, in coro
        |     await self.app(scope, receive_or_disconnect, send_no_error)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 203, in __call__
        |     response = await self.dispatch_func(request, call_next)
        |                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        |   File "C:\dev\project\.venv\Lib\site-packages\nicegui\middlewares.py", line 23, in dispatch
        |     response = await call_next(request)
        |                ^^^^^^^^^^^^^^^^^^^^^^^^
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 179, in call_next
        |     raise app_exc from app_exc.__cause__ or app_exc.__context__
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 149, in coro
        |     await self.app(scope, receive_or_disconnect, send_no_error)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 203, in __call__
        |     response = await self.dispatch_func(request, call_next)
        |                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        |   File "C:\dev\project\.venv\Lib\site-packages\nicegui\middlewares.py", line 13, in dispatch
        |     response = await call_next(request)
        |                ^^^^^^^^^^^^^^^^^^^^^^^^
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 179, in call_next
        |     raise app_exc from app_exc.__cause__ or app_exc.__context__
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 149, in coro
        |     await self.app(scope, receive_or_disconnect, send_no_error)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\gzip.py", line 79, in __call__
        |     await responder(scope, receive, send)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\gzip.py", line 104, in __call__
        |     await self.app(scope, receive, self.send_with_compression)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 203, in __call__
        |     response = await self.dispatch_func(request, call_next)
        |                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        |   File "C:\dev\project\.venv\Lib\site-packages\guard\middleware.py", line 624, in dispatch
        |     response = await call_next(request)
        |                ^^^^^^^^^^^^^^^^^^^^^^^^
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 179, in call_next
        |     raise app_exc from app_exc.__cause__ or app_exc.__context__
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 149, in coro
        |     await self.app(scope, receive_or_disconnect, send_no_error)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\cors.py", line 91, in __call__
        |     await self.simple_response(scope, receive, send, request_headers=headers)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\cors.py", line 149, in simple_response
        |     await self.app(scope, receive, send)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 203, in __call__
        |     response = await self.dispatch_func(request, call_next)
        |                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        |   File "C:\dev\project\src\project\core\security.py", line 279, in dispatch
        |     return await call_next(request)
        |            ^^^^^^^^^^^^^^^^^^^^^^^^
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 179, in call_next
        |     raise app_exc from app_exc.__cause__ or app_exc.__context__
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 149, in coro
        |     await self.app(scope, receive_or_disconnect, send_no_error)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\exceptions.py", line 63, in __call__
        |     await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\_exception_handler.py", line 53, in wrapped_app
        |     raise exc
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\_exception_handler.py", line 42, in wrapped_app
        |     await app(scope, receive, sender)
        |   File "C:\dev\project\.venv\Lib\site-packages\fastapi\middleware\asyncexitstack.py", line 18, in __call__
        |     await self.app(scope, receive, send)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\routing.py", line 683, in __call__
        |     await self.middleware_stack(scope, receive, send)
        |   File "C:\dev\project\.venv\Lib\site-packages\fastapi\routing.py", line 2929, in app
        |     await route.handle(scope, receive, send)
        |   File "C:\dev\project\.venv\Lib\site-packages\starlette\routing.py", line 464, in handle
        |     await self.app(scope, receive, send)
        |   File "C:\dev\project\.venv\Lib\site-packages\nicegui\nicegui.py", line 48, in __call__
        |     return await super().__call__(scope, receive, send)
        |            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        |   File "C:\dev\project\.venv\Lib\site-packages\engineio\async_drivers\asgi.py", line 68, in __call__
        |     await self.engineio_server.handle_request(scope, receive, send)
        |   File "C:\dev\project\.venv\Lib\site-packages\socketio\async_server.py", line 456, in handle_request
        |     return await self.eio.handle_request(*args, **kwargs)
        |            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        |   File "C:\dev\project\.venv\Lib\site-packages\engineio\async_server.py", line 238, in handle_request
        |     method = environ['REQUEST_METHOD']
        |              ~~~~~~~^^^^^^^^^^^^^^^^^^
        | KeyError: 'REQUEST_METHOD'
        +------------------------------------
    
    The above exception was the direct cause of the following exception:
    
    Traceback (most recent call last):
      File "C:\dev\project\.venv\Lib\site-packages\uvicorn\protocols\http\httptools_impl.py", line 420, in run_asgi
        result = await app(  # type: ignore[func-returns-value]
                 ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
            self.scope, self.receive, self.send
            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        )
        ^
      File "C:\dev\project\.venv\Lib\site-packages\uvicorn\middleware\proxy_headers.py", line 63, in __call__
        return await self.app(scope, receive, send)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "C:\dev\project\.venv\Lib\site-packages\fastapi\applications.py", line 1224, in __call__
        await super().__call__(scope, receive, send)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\applications.py", line 96, in __call__
        await self.middleware_stack(scope, receive, send)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\errors.py", line 176, in __call__
        response = await self.handler(request, exc)  # type: ignore[assignment, arg-type]
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "C:\dev\project\.venv\Lib\site-packages\nicegui\nicegui.py", line 192, in _exception_handler_500
        raise exception  # Simply return "Internal Server Error", just like FastAPI would do
        ^^^^^^^^^^^^^^^
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\errors.py", line 164, in __call__
        await self.app(scope, receive, _send)
      File "C:\dev\project\.venv\Lib\site-packages\fastapi\telemetry\_asgi.py", line 151, in __call__
        await self.app(scope, receive, send)
      File "C:\dev\project\.venv\Lib\site-packages\fastapi\_body_limit.py", line 80, in __call__
        await self.app(scope, receive, send)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\sessions.py", line 92, in __call__
        await self.app(scope, receive, send_wrapper)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 203, in __call__
        response = await self.dispatch_func(request, call_next)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "C:\dev\project\.venv\Lib\site-packages\nicegui\storage.py", line 44, in dispatch
        response = await call_next(request)
                   ^^^^^^^^^^^^^^^^^^^^^^^^
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 179, in call_next
        raise app_exc from app_exc.__cause__ or app_exc.__context__
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 149, in coro
        await self.app(scope, receive_or_disconnect, send_no_error)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 203, in __call__
        response = await self.dispatch_func(request, call_next)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "C:\dev\project\.venv\Lib\site-packages\nicegui\middlewares.py", line 23, in dispatch
        response = await call_next(request)
                   ^^^^^^^^^^^^^^^^^^^^^^^^
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 179, in call_next
        raise app_exc from app_exc.__cause__ or app_exc.__context__
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 149, in coro
        await self.app(scope, receive_or_disconnect, send_no_error)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 203, in __call__
        response = await self.dispatch_func(request, call_next)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "C:\dev\project\.venv\Lib\site-packages\nicegui\middlewares.py", line 13, in dispatch
        response = await call_next(request)
                   ^^^^^^^^^^^^^^^^^^^^^^^^
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 179, in call_next
        raise app_exc from app_exc.__cause__ or app_exc.__context__
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 149, in coro
        await self.app(scope, receive_or_disconnect, send_no_error)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\gzip.py", line 79, in __call__
        await responder(scope, receive, send)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\gzip.py", line 104, in __call__
        await self.app(scope, receive, self.send_with_compression)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 203, in __call__
        response = await self.dispatch_func(request, call_next)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "C:\dev\project\.venv\Lib\site-packages\guard\middleware.py", line 624, in dispatch
        response = await call_next(request)
                   ^^^^^^^^^^^^^^^^^^^^^^^^
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 179, in call_next
        raise app_exc from app_exc.__cause__ or app_exc.__context__
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 149, in coro
        await self.app(scope, receive_or_disconnect, send_no_error)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\cors.py", line 91, in __call__
        await self.simple_response(scope, receive, send, request_headers=headers)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\cors.py", line 149, in simple_response
        await self.app(scope, receive, send)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 203, in __call__
        response = await self.dispatch_func(request, call_next)
                   ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "C:\dev\project\src\project\core\security.py", line 279, in dispatch
        return await call_next(request)
               ^^^^^^^^^^^^^^^^^^^^^^^^
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 179, in call_next
        raise app_exc from app_exc.__cause__ or app_exc.__context__
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\base.py", line 149, in coro
        await self.app(scope, receive_or_disconnect, send_no_error)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\middleware\exceptions.py", line 63, in __call__
        await wrap_app_handling_exceptions(self.app, conn)(scope, receive, send)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\_exception_handler.py", line 53, in wrapped_app
        raise exc
      File "C:\dev\project\.venv\Lib\site-packages\starlette\_exception_handler.py", line 42, in wrapped_app
        await app(scope, receive, sender)
      File "C:\dev\project\.venv\Lib\site-packages\fastapi\middleware\asyncexitstack.py", line 18, in __call__
        await self.app(scope, receive, send)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\routing.py", line 683, in __call__
        await self.middleware_stack(scope, receive, send)
      File "C:\dev\project\.venv\Lib\site-packages\fastapi\routing.py", line 2929, in app
        await route.handle(scope, receive, send)
      File "C:\dev\project\.venv\Lib\site-packages\starlette\routing.py", line 464, in handle
        await self.app(scope, receive, send)
      File "C:\dev\project\.venv\Lib\site-packages\nicegui\nicegui.py", line 48, in __call__
        return await super().__call__(scope, receive, send)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "C:\dev\project\.venv\Lib\site-packages\engineio\async_drivers\asgi.py", line 68, in __call__
        await self.engineio_server.handle_request(scope, receive, send)
      File "C:\dev\project\.venv\Lib\site-packages\socketio\async_server.py", line 456, in handle_request
        return await self.eio.handle_request(*args, **kwargs)
               ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
      File "C:\dev\project\.venv\Lib\site-packages\engineio\async_server.py", line 238, in handle_request
        method = environ['REQUEST_METHOD']
                 ~~~~~~~^^^^^^^^^^^^^^^^^^
    KeyError: 'REQUEST_METHOD'
    ```

</details>

I know this isn't much to work with; feel free to close if this is not relevant or unsolvable.

### NiceGUI Version

4.1 (though I'd seen it in 3.18 also)

### Python Version

3.15

### Browser

Firefox

### Operating System

Windows

### Additional Context

_No response_
