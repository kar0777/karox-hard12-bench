"""verify1 (prereg data/prereg/verify1.md): python3 probe.py MODE  (one fresh container per mode, no model)
MODE serial: new tests on the fix; new tests on the original code (git stash); neighbour tests - one after another.
MODE parallel: the same three at once, the original code in a separate work tree.
MODE warm: the new tests 3x cold and 3x from a spare process that already imported the third-party modules."""
import glob, json, os, re, subprocess, sys, time, xml.etree.ElementTree as ET
mode = sys.argv[1]; W = '/testbed'; os.chdir(W)
patch = open('/case/agent.diff', 'rb').read()
sh = lambda c, **k: subprocess.run(c, shell=isinstance(c, str), capture_output=True, text=True, errors='replace', **k)
res = {'mode': mode, 'nproc': os.cpu_count()}
def done(**k): res.update(k); print('\nRESULT ' + json.dumps(res)); sys.exit()
if sh(['git', 'apply', '--whitespace=nowarn', '/case/agent.diff']).returncode: done(void='patch does not apply')
sh('git add -A -N')
changed = sh('git diff --name-only HEAD').stdout.split()
tests = [f for f in changed if re.search(r'(^|/)(test_[^/]*|[^/]*_test)\.py$', f) and os.path.exists(f)]
src = [f for f in changed if f not in tests]
if not tests or not src: done(void='no test file or no source file in the patch')
near = sorted({os.path.dirname(t) or '.' for t in tests})
def cg(n):
    try: return open('/sys/fs/cgroup/' + n).read()
    except OSError: return ''
def cpu():
    m = re.search(r'usage_usec (\d+)', cg('cpu.stat')); return int(m[1]) / 1e6 if m else 0
def outcomes(x):
    try: r = ET.parse(x).getroot()
    except Exception: return None
    o = {}
    for c in r.iter('testcase'):
        k = {e.tag for e in c}
        o[c.get('classname', '') + '::' + c.get('name', '')] = 'bad' if k & {'failure', 'error'} else 'skip' if 'skipped' in k else 'ok'
    return o
BASE = ['-q', '-p', 'no:cacheprovider']; n = 0
def start(sel, cwd=W, env=None):
    global n; n += 1; x = f'/tmp/r{n}.xml'
    p = subprocess.Popen(['timeout', '150', 'python', '-m', 'pytest', *BASE, '--junitxml', x, *sel], cwd=cwd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return p, x, time.time()
def finish(t):
    p, x, t0 = t; rc = p.wait(); return round(time.time() - t0, 2), rc, outcomes(x)
r = finish(start(tests))                                   # unmeasured: fills the bytecode cache
if r[2] is None or r[1] == 124: done(void=f'new tests give no report, rc {r[1]}')
c0 = cpu()
if mode == 'serial':
    t0 = time.time(); a = finish(start(tests))
    keep = {t: open(t, 'rb').read() for t in tests}
    sh(['git', 'stash', 'push', '-q', '--', *[f for f in src]]); b = finish(start(tests)); sh('git stash pop -q')
    c = finish(start(near)); wall = time.time() - t0
elif mode == 'parallel':
    t0 = time.time(); T = '/tmp/old'
    sh(['git', 'worktree', 'add', '-q', '--detach', T, 'HEAD'])
    for t in tests:
        os.makedirs(os.path.dirname(f'{T}/{t}') or T, exist_ok=True); open(f'{T}/{t}', 'wb').write(open(t, 'rb').read())
    pth = [T] + [T + p[len(W):] for p in sh([sys.executable if False else 'python', '-c', 'import sys;print("\\n".join(sys.path))']).stdout.split('\n') if p.startswith(W + '/')]
    if os.path.isdir(T + '/src'): pth.append(T + '/src')
    env = dict(os.environ, PYTHONPATH=':'.join(pth))
    q = [start(tests), start(tests, T, env), start(near)]
    # poll so each run gets its own end time
    end = [None] * 3
    while None in end:
        for i, z in enumerate(q):
            if end[i] is None and z[0].poll() is not None: end[i] = round(time.time() - z[2], 2)
        time.sleep(.02)
    wall = time.time() - t0; a, b, c = [(end[i], z[0].returncode, outcomes(z[1])) for i, z in enumerate(q)]
else:
    REC = ("import sys,json,importlib.metadata as M,pytest\nrc=pytest.main(sys.argv[1:])\n"
           "plug={(e.value.split(':')[0]).split('.')[0] for d in M.distributions() for e in d.entry_points if e.group=='pytest11'}\n"
           "ok=[k for k,v in list(sys.modules.items()) if (getattr(v,'__file__',None) or '').find('/testbed')<0 and k.split('.')[0] not in plug|{'__main__','conftest'} and getattr(v,'__spec__',None)]\n"
           "json.dump(ok,open('/tmp/mods.json','w'))")
    sh(['python', '-c', REC, *BASE, *tests], timeout=200)
    # drop modules that come from the project itself even when it is installed into site-packages
    top = {f.split('/')[-2] if f.count('/') else '' for f in sh('git ls-files "*__init__.py"').stdout.split()} | {f.split('/')[0] for f in sh('git ls-files').stdout.split() if '/' in f}
    mods = [k for k in json.load(open('/tmp/mods.json')) if k.split('.')[0] not in top]; json.dump(mods, open('/tmp/mods.json', 'w'))
    SPARE = ("import sys,json,importlib\nsys.path.insert(0,'')\n"
             "for k in json.load(open('/tmp/mods.json')):\n  try: importlib.import_module(k)\n  except BaseException: pass\n"
             "print('ready',flush=True)\nargs=json.loads(sys.stdin.readline())\nimport os\ndn=os.open(os.devnull,1);os.dup2(dn,1);os.dup2(dn,2)\n"
             "import pytest\nsys.argv=['pytest',*args]\nsys.exit(pytest.main(args))")
    cold = [finish(start(tests)) for _ in range(3)]; warm = []; ready = []; rss = 0
    for i in range(3):
        t0 = time.time(); p = subprocess.Popen(['python', '-c', SPARE], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
        while p.stdout.readline().strip() not in ('ready', ''): pass
        ready.append(round(time.time() - t0, 2))
        try: rss = int(re.search(r'VmRSS:\s+(\d+)', open(f'/proc/{p.pid}/status').read())[1]) // 1024
        except Exception: pass
        x = f'/tmp/w{i}.xml'; t0 = time.time(); p.stdin.write(json.dumps([*BASE, '--junitxml', x, *tests]) + '\n'); p.stdin.close(); rc = p.wait(timeout=200)
        warm.append((round(time.time() - t0, 2), rc, outcomes(x)))
    done(cold=[z[0] for z in cold], warm=[z[0] for z in warm], ready=ready, spare_mb=rss, mods=len(mods), tests=len(cold[0][2] or {}),
         cold_stable=cold[0][2] == cold[1][2] == cold[2][2], same=all(z[2] == cold[0][2] for z in warm),
         diff=[(k, v, (warm[0][2] or {}).get(k)) for k, v in (cold[0][2] or {}).items() if (warm[0][2] or {}).get(k) != v][:8])
bad = lambda o: None if o is None else sorted(k for k, v in o.items() if v == 'bad')
done(wall=round(wall, 2), cpu=round(cpu() - c0, 1), peak_mb=int(cg('memory.peak') or 0) // 2**20, sec=[a[0], b[0], c[0]], rc=[a[1], b[1], c[1]],
     n=[len(z[2] or {}) for z in (a, b, c)], bad=[bad(z[2]) for z in (a, b, c)])
