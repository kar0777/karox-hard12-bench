"""xdist2 (prereg data/prereg/xdist2.md), inside one task container per mode:
python3 probe.py MODE CMD   MODE = serial | n2 | n4
Runs the pytest selection CMD (with -rfE added) once; in n2/n4 mode on that many xdist workers (xdist from /xd,
not installed into the project) and then reruns the failed/error node ids serially, as KaroX would. Skips the
parallel mode (falls back to serial) when the project already has pytest-xdist. Prints one JSON line with wall
time, the final failed/error node ids, CPU seconds and peak memory of the container (cgroup v2)."""
import json, os, re, subprocess, sys, time
mode, cmd = sys.argv[1], sys.argv[2]
os.chdir('/testbed')
def cg(name):
    try: return open('/sys/fs/cgroup/' + name).read()
    except OSError: return ''
def cpu_s():
    m = re.search(r'usage_usec (\d+)', cg('cpu.stat')); return int(m.group(1)) / 1e6 if m else None
has_xdist = subprocess.run(['python', '-c', 'import xdist'], capture_output=True).returncode == 0
env = dict(os.environ, PYTEST_ADDOPTS='-rfE')
par = mode != 'serial' and not has_xdist
if par:
    env['PYTHONPATH'] = '/xd' + (':' + env['PYTHONPATH'] if env.get('PYTHONPATH') else '')
    env['PYTEST_ADDOPTS'] = f'-rfE -n {mode[1:]} --dist loadfile'
NODE = re.compile(r'^(FAILED|ERROR) (\S+)', re.M)
c0, t0 = cpu_s(), time.time()
out = subprocess.run(['bash', '-c', 'timeout 1200 ' + cmd], env=env, capture_output=True, text=True, errors='replace').stdout
bad = sorted({m.group(2) for m in NODE.finditer(out)})
rerun = None
if par and bad and len(bad) <= 300:
    env2 = dict(os.environ, PYTEST_ADDOPTS='-rfE')
    out2 = subprocess.run(['bash', '-c', 'timeout 1200 python -m pytest -q -p no:cacheprovider ' + ' '.join("'" + b + "'" for b in bad)],
                          env=env2, capture_output=True, text=True, errors='replace').stdout
    still = sorted({m.group(2) for m in NODE.finditer(out2)})
    rerun = len(bad) - len(still); bad = still
wall = time.time() - t0; c1 = cpu_s()
summ = [l for l in out.splitlines() if re.search(r'\d+ (passed|failed|error)', l)]
print(json.dumps({'mode': mode, 'parallel': par, 'xdist_in_project': has_xdist, 'nproc': os.cpu_count(), 'sec': round(wall, 1),
                  'cpu_s': round(c1 - c0, 1) if c0 is not None and c1 is not None else None,
                  'peak_mb': round(int(cg('memory.peak') or 0) / 2**20) or None, 'bad': bad, 'n_bad': len(bad),
                  'fixed_by_rerun': rerun, 'summary': summ[-1][:200] if summ else ''}))
