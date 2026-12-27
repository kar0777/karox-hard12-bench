"""verify13 (prereg data/prereg/verify13.md): one recorded final_check call on the agent's recorded patch, by the KaroX build
installed in this interpreter. MUTANT=<file> applies a planted break first. Prints RESULT {...}."""
import asyncio, json, os, re, subprocess, sys, time
from pathlib import Path
from karox6 import __version__
from karox6.tools.base import ToolContext
from karox6.tools.baseline import Baseline
from karox6.tools.files import FileTracker
from karox6.tools.jobs import JobManager
from karox6.tools.shell import detect_shell
from karox6.tools import finalcheck as F
W = Path('/testbed'); os.chdir(W); name = os.environ.get('MUTANT', '')
res = {'build': __version__, 'mutant': name}
def done(**k): res.update(k); print('\nRESULT ' + json.dumps(res)); sys.stdout.flush(); os._exit(0)
def cg(n):
    try: return open('/sys/fs/cgroup/' + n).read()
    except OSError: return ''
cpu = lambda: int((re.search(r'usage_usec (\d+)', cg('cpu.stat')) or [0, 0])[1]) / 1e6
S = Path('/tmp/ks'); S.mkdir()
ctx = ToolContext(workspace=W, session_dir=S, files=FileTracker(W), jobs=JobManager(), shell=detect_shell())
ctx.original = Baseline.snapshot(W, S, ctx.shell)
if subprocess.run(['git', 'apply', '--whitespace=nowarn', '/case/agent.diff'], capture_output=True).returncode: done(void='patch does not apply')
if name:
    m = json.load(open('/out/mutants.json'))[name]; Path(m['file']).write_text(m['text'], encoding='utf-8')
args = json.load(open('/case/case.json'))['args']
log = []; orig = F._Check._pytest
async def spy(self, targets, cwd, env=None, together=None, **k):
    o = await orig(self, targets, cwd, env, together, **k)
    log.append(dict(where='old' if env else 'now', targets=list(targets)[:4], sec=round(o.seconds, 1), code=o.code, n=len(o.cases), bad=len(o.bad), names=sorted(o.bad)[:400], enough=getattr(o, 'enough', None)))
    return o
F._Check._pytest = spy
c0 = cpu(); t0 = time.monotonic()
r = asyncio.run(F.FinalCheckTool().run(args, ctx))
done(wall=round(time.monotonic() - t0, 1), cpu=round(cpu() - c0, 1), runs=log, passed=r.meta.get('final_check'), verdict=(re.findall(r'\[final_check: ([^\]]*)', r.content) or [''])[-1][:60], broke=re.findall(r'probably broke them: (.*)', r.content), text=r.content[:2500])
