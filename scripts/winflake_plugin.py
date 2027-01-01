"""Writes down when a final check starts, what its early looks say, and when it ends."""
import functools, time
import pytest
from karox6.tools.finalcheck import check, later

T0 = time.monotonic()
def note(*a):
    with open("winflake.log", "a", encoding="utf-8") as f:
        print(f"{time.monotonic() - T0:8.2f}", *a, file=f)

def wrap(cls, name, show):
    old = getattr(cls, name)
    @functools.wraps(old)
    async def new(self, *a, **k):
        t = time.monotonic()
        try:
            out = await old(self, *a, **k)
        except BaseException as e:
            note(name, "raised", type(e).__name__, f"{time.monotonic() - t:.2f}s"); raise
        note(name, f"{time.monotonic() - t:.2f}s", show(self, out))
        return out
    setattr(cls, name, new)

def look(self, out):
    return ("EARLY" if out else "none", "base", self.base is not None, "compared", self.compared,
            "failed", self.report.failed, "cases", list(self.runner.so_far().cases.items())[-4:], self.report.lines[-2:])
wrap(check.Check, "so_far", look)
wrap(check.Check, "_first_runs", lambda s, o: "")
wrap(later.Later, "_start", lambda s, o: "")
wrap(later.Later, "run", lambda s, o: o.content[-60:].replace("\n", " | "))

@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    note("=== TEST", item.name); t = time.monotonic()
    try:
        r = yield
        note("--- ok", f"{time.monotonic() - t:.2f}s"); return r
    except BaseException as e:
        note("--- BAD", type(e).__name__, f"{time.monotonic() - t:.2f}s"); raise
