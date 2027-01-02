You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Overlapping refreshes of an async refreshable function duplicate its content

### Example Code

```python
import asyncio
from nicegui import ui


@ui.refreshable
async def content():
    await asyncio.sleep(0)
    ui.label('content')


@ui.page('/')
async def page():
    await content()
    ui.button('Refresh twice', on_click=lambda: (content.refresh(), content.refresh()))


ui.run()
```

### Description

1. Start the app and click "Refresh twice".
2. The label "content" is shown twice.

Expected: The label is shown once, no matter how many refreshes overlap.

Every refresh clears the container right away, but an async function only fills it after its first `await`. If a second refresh starts before the first one has finished, both runs fill the same container. Any two overlapping refreshes trigger this, e.g. two quick clicks on a button that refreshes a slow async function.

`ui.state` is a common way to run into it: an event handler that sets two states of an async refreshable function starts two refreshes.

```python
@ui.refreshable
async def content():
    await asyncio.sleep(0)
    count, set_count = ui.state(0)
    color, set_color = ui.state('blue')
    ui.label(f'{count} {color}')
    ui.button('Go', on_click=lambda: (set_count(1), set_color('red')))
```

After clicking "Go" there are two labels, "0 blue" and "1 red". Here the two runs also share the index that assigns states to `ui.state` calls, so the second run creates new states with the initial values instead of reading the existing ones.

A fix needs to decide what happens to a refresh that is still running when the next one starts: cancel it, queue the next one, or merge them. Merging the refreshes of several `ui.state` setters alone would only hide one trigger.

Found while reviewing #6624, which does not change this behavior.

### NiceGUI Version

main (f2b6674c5)

[※](https://zauberzeug.github.io/colophon/#m=claude-fable-5-2&t=Found%20and%20reproduced%20by%20the%20agent%20while%20reviewing%20a%20pull%20request%3B%20analysis%20and%20wording%20from%20the%20model.&d=2026-12-19&a=claude-code)

