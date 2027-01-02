You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Two-way binding a value to NaN crashes with RecursionError

### First Check

- [x] I added a very descriptive title here.
- [x] This is not a security issue (those should be reported via the [security advisory](https://github.com/zauberzeug/nicegui/security/advisories/new) instead).
- [x] This is not a Q&A. I am sure something is wrong with NiceGUI or its documentation.
- [x] I used the GitHub search to find a similar [issue](https://github.com/zauberzeug/nicegui/issues) and came up empty.

### Example Code

```python
from nicegui import binding, ui


@binding.bindable_dataclass
class Model:
    x: float = 0.0


model = Model()
ui.input().bind_value(model, 'x')  # with bind_value_from(model, 'x') there is no error
ui.button('NaN', on_click=lambda: setattr(model, 'x', float('nan')))

ui.run()
```

### Description

Click "NaN". The value should propagate to the input like any other float. Instead, the click handler fails with `RecursionError: maximum recursion depth exceeded`. With a one-way `bind_value_from`, the same assignment raises no error.

![Two-way binding a value to NaN crashes with RecursionError](https://raw.githubusercontent.com/evnchn/nicegui/assets-main-bugs-1130/issue-assets/nan-binding-recursion.png)

`float('nan') != float('nan')` is always true, so `BindableProperty.__set__` treats every assignment as a change and starts a new `_propagate` call with a fresh visited set. The value then goes back and forth between `model.x` and `input.value` until the stack overflows.

<details><summary>Traceback (excerpt) and how it was checked</summary>

```
File "nicegui/binding.py", line 281, in __set__
    _propagate(owner, (self.name,))
File "nicegui/binding.py", line 93, in _propagate
    _propagate_recursively(source_obj, source_name)
File "nicegui/binding.py", line 116, in _propagate_recursively
    _set_attribute(target_obj, target_name, target_value)
File "nicegui/binding.py", line 57, in _set_attribute
    setattr(obj, name[-1], value)
File "nicegui/binding.py", line 281, in __set__
    _propagate(owner, (self.name,))
... (repeats)
RecursionError: maximum recursion depth exceeded
```

Checked on main 8104d5a with the `User` fixture, as a works/fails pair: `bind_value` fails with the error above, while `bind_value_from` passes. Found while fuzzing binding sequences.

</details>

### NiceGUI Version

main (8104d5a, 4.1.0.post2)

### Python Version

3.14

### Browser

Chrome

### Operating System

macOS

### Additional Context

_No response_

---
Another engineer has already worked on this issue: their change is in the working tree, uncommitted (see `git diff HEAD`). A reviewer has read it, without running anything, and reports:

- nicegui/binding.py _differs: only the identical NaN object counts as equal, so two-way bindings whose converters compute a new float still recurse. Input: `ui.number().bind_value(model, 'x', forward=lambda v: v / 100, backward=lambda v: v * 100)`, then model.x = float('nan'). Each transform returns a fresh NaN object, `a is not b and a != b` is True, BindableProperty.__set__ starts a new _propagate with an empty visited set, and the value bounces until RecursionError. Two NaN values should compare equal (e.g. a != a and b != b).

The reviewer can be wrong. Check each point against the issue and the code. Repair what is really wrong, with the smallest change that does it, and leave the rest of the change as it is. When nothing is wrong, change nothing.
