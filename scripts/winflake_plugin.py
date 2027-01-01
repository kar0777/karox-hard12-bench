"""Notes each test of the later check; after a bad one, all that the check knew."""
import functools, subprocess, time
import pytest
from karox6.tools import baseline
from karox6.tools.finalcheck import check, later, original

T0 = time.monotonic(); LOG = []; LAST = []
def note(*a): LOG.append(f"{time.monotonic() - T0:8.2f} " + " ".join(map(str, a)))

def wrap(cls, name, show):
    old = getattr(cls, name)
    @functools.wraps(old)
    async def new(self, *a, **k):
        t = time.monotonic()
        try: out = await old(self, *a, **k)
        except BaseException as e:
            note(name, "raised", repr(e), f"{time.monotonic() - t:.2f}s"); raise
        note(name, f"{time.monotonic() - t:.2f}s", show(self, out)); return out
    setattr(cls, name, new)

brief = lambda o: o and dict(code=o.code, s=round(o.seconds, 2), cases=o.cases, stopped=o.stopped, text=o.text[-1500:])
def started(self, out): LAST.append(out[0]); return ""
wrap(later.Later, "_start", started)
wrap(original.OriginalCode, "place", lambda s, o: o is not None)
wrap(original.OriginalCode, "with_tests", lambda s, o: brief(o))
wrap(check.Check, "_on_change", lambda s, o: brief(o))
wrap(baseline.Snapshotting, "result", lambda s, o: o is not None)

old_run = baseline.Stop.run
def run(self, command, root):
    t = time.monotonic(); out = old_run(self, command, root)
    if out is None or out.returncode or time.monotonic() - t > 1:
        again = subprocess.run(command, cwd=root, capture_output=True)
        note("GIT", command, out and out.returncode, f"{time.monotonic() - t:.2f}s again:", again.returncode, again.stderr[-300:])
    return out
baseline.Stop.run = run
old_extract = baseline.Baseline._extract
def extract(self, number=0):
    t = time.monotonic(); out = old_extract(self, number); note("extract", f"{time.monotonic() - t:.2f}s", out is not None, "broken", self.broken); return out
baseline.Baseline._extract = extract

@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    LOG.clear(); LAST.clear(); t = time.monotonic()
    try: out = yield; row = "ok"; return out
    except BaseException as e: row = "BAD " + type(e).__name__; raise
    finally:
        with open("winflake.log", "a", encoding="utf-8") as f:
            took = time.monotonic() - t
            print(f"=== {row} {took:.2f}s {item.name}", file=f)
            if row != "ok" or ("full_screen" in item.function.__code__.co_names and took > 7):
                print(*LOG, sep="\n", file=f)
                for c in LAST:
                    print("CHECK base", c.base is not None, "compared", c.compared, "lines", c.report.lines, "failed", c.report.failed, "before", brief(c.before), "sofar", c.runner.so_far().cases, "now", c.runner._now, "runs", c.runner._runs, file=f)
