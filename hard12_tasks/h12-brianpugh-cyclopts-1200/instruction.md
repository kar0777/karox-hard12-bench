You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Async support: Accept arbitrary asyncio.Runner context manager

Currently, cyclopts supports two async backends via the `backend` parameter, set to either `"asyncio"` or `"trio"`. Could this also please accept [`asyncio.Runner` context managers](https://docs.python.org/3/library/asyncio-runner.html#runner-context-manager), or better yet, anything that implements the _protocol_ of that context manager? 

The `_run_maybe_async_command()` would then use this context manager to execute coroutines:

```python
if isinstance(backend, Runner):
     with backend as runner:
        if bound is None:
            return runner.run(command())
        else:
            return runner.run(command(*bound.args, **bound.kwargs))
```

You could even cast the current backend string options to runner context managers; the `asyncio.run()` function is already just a [thin wrapper around `with Runner(...) as runner: runner.run(main)`](https://github.com/python/cpython/blob/9fd8dc8f909fb1a35de080c4cfc11b5f7f94ec10/Lib/asyncio/runners.py#L171-L206) and the trio run function could trivially be wrapped in a runner cm shim where the `.run()` method is a proxy for `trio.run()`

Accepting a runner context manager has several advantages:

- It allows projects to use other backends without Cyclopts having to provide explicit support for these.
- It makes it possible to enable asyncio debug mode programmatically.
- Accepting a runner context manager allows projects to use an alternative event loop, such as [`uvloop`](https://uvloop.readthedocs.io/). While you currently can use a loop policy, that [API has been deprecated and will be removed in Python 3.16](https://docs.python.org/3/library/asyncio-policy.html#asyncio-policies).

I'd be happy to provide a PR for this.

I can see advantages to both extending what `backend` accepts and to introducing a new `backend_runner` or `async_runner` argument for this.
