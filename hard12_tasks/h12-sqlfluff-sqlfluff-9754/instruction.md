You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

core/timing: TimingSummary.add() drops steps added in later dicts and overwrites explicit steps=[]

### Summary
In `src/sqlfluff/core/timing.py:16-18` (commit `e24347b5ae31cd0e042ddea014cdda9e752ea7a0`), `TimingSummary.add()` does:
```python
self._timings.append(timing_dict)
if not self.steps:
    self.steps = list(timing_dict.keys())
```
This causes two bugs:
1. If a later `timing_dict` contains a step key not present in the first non-empty dict, that step is silently dropped from `summary()`.
2. If the caller explicitly passes `steps=[]`, `if not self.steps:` evaluates to `True` and overwrites `self.steps` with the first dict's keys instead of respecting the explicit empty step list.

### Observed Output (Python 3.13)
```text
ts = TimingSummary()
ts.add({'parse': 0.1})
ts.add({'parse': 0.2, 'lint': 0.3})
ts.summary() -> {'parse': {'cnt': 2, 'sum': 0.30000000000000004, 'min': 0.1, 'max': 0.2, 'avg': 0.15000000000000002}}  # 'lint' silently dropped

ts2 = TimingSummary(steps=[])
ts2.add({'parse': 0.1})
ts2.summary() -> {'parse': {'cnt': 1, 'sum': 0.1, 'min': 0.1, 'max': 0.1, 'avg': 0.1}}  # explicit steps=[] overwritten
```

### Suggested Fix
Track whether `steps` was explicitly provided (`self._auto_steps = steps is None`); when `self._auto_steps` is `True`, initialize `self.steps` to `[]` if `None` and append unseen keys from each added `timing_dict` in insertion order.

