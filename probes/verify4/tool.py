"""verify2 (prereg data/prereg/verify2.md), run by KaroX's own interpreter in a fresh container: the real final_check tool on
an agent's patch. Prints RESULT {...}."""
import asyncio, json, os, re, subprocess, sys, time
from pathlib import Path
from karox6.tools.base import ToolContext
from karox6.tools.baseline import Baseline
from karox6.tools.files import FileTracker
from karox6.tools.jobs import JobManager
from karox6.tools.shell import detect_shell
from karox6.tools import finalcheck as F
W = Path('/testbed'); os.chdir(W); res = {'mode': 'tool', 'nproc': os.cpu_count()}
def done(**k): res.update(k); print('\nRESULT ' + json.dumps(res)); sys.exit()
def sh(*c): return subprocess.run(c, capture_output=True, text=True, errors='replace')
def cg(n):
    try: return open('/sys/fs/cgroup/' + n).read()
    except OSError: return ''
cpu = lambda: int(re.search(r'usage_usec (\d+)', cg('cpu.stat'))[1]) / 1e6
S = Path('/tmp/ks'); S.mkdir()
ctx = ToolContext(workspace=W, session_dir=S, files=FileTracker(W), jobs=JobManager(), shell=detect_shell())
ctx.original = Baseline.snapshot(W, S, ctx.shell)
if sh('git', 'apply', '--whitespace=nowarn', '/case/agent.diff').returncode: done(void='patch does not apply')
ch = [l[3:] for l in sh('git', 'status', '--porcelain', '-uall').stdout.splitlines()]
tests = sorted(f for f in ch if re.search(r'(^|/)(test_[^/]*|[^/]*_test)\.py$', f) and os.path.exists(f))
if not tests or len(tests) == len(ch): done(void='no test file or no source file in the patch')
near = sorted({os.path.dirname(t) or '.' for t in tests})
env = {k: v for k, v in os.environ.items() if k not in ('VIRTUAL_ENV',)}
subprocess.run(['timeout', '150', 'python', '-m', 'pytest', '-q', '-p', 'no:cacheprovider', *tests], capture_output=True, env=env)  # bytecode cache
before = sh('git', 'diff').stdout; log = []; orig = F._Check._pytest; orig_old = F._Check._on_original
async def spy(self, targets, cwd, env=None, together=None, **k):
    t0 = time.monotonic(); o = await orig(self, targets, cwd, env, together, **k)
    log.append(dict(where='old' if env else 'now', targets=list(targets)[:4], sec=round(o.seconds, 2), at=round(t0 - T0, 2), code=o.code, n=len(o.cases), bad=sorted('::'.join(k) for k in o.bad), peak=o.peak_mb, stopped=o.stopped, together=together is not None))
    return o
F._Check._pytest = spy
async def spy_old(self, targets, there, env, together=None, options=None):  # with its repeats, without the re-run of failures
    o = await orig_old(self, targets, there, env, together, options)
    if options is None and not o.stopped: res['old_bad'] = sorted('::'.join(k) for k in o.bad)
    return o
F._Check._on_original = spy_old
c0 = cpu(); T0 = time.monotonic()
r = asyncio.run(F.FinalCheckTool().run({'new_tests': tests, 'related_tests': near, 'timeout': 900}, ctx))
wall = time.monotonic() - T0
done(wall=round(wall, 2), cpu=round(cpu() - c0, 1), peak_mb=int(cg('memory.peak') or 0) // 2**20, runs=log, tree_clean=sh('git', 'diff').stdout == before, passed=r.meta.get('final_check'), text=r.content[:3000])
