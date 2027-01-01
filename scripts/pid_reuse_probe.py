"""Windows gives the number of an ended process to a new one. Are children of the old one
taken for children of the new one, by tree_rss_mb and by `taskkill /T`?"""
import subprocess, sys, time
from karox6.tools.memuse import tree_rss_mb
PY = sys.executable if len(sys.argv) < 2 else sys.argv[1]
base = getattr(sys, "_base_executable", PY)
# 300 parents that start an orphan and end: one number of them comes back soon
LEAVE = ("import subprocess,sys,os;p=subprocess.Popen([sys.executable,'-c','x=bytearray(60_000_000)\\nimport time;time.sleep(600)'],"
         "stdin=-3,stdout=-3,stderr=-3,creationflags=8);print(os.getpid(),p.pid)")
orphans = {}
for _ in range(40):
    a, b = subprocess.run([base, "-c", LEAVE], capture_output=True, text=True).stdout.split()
    orphans[int(a)] = int(b)
print("orphans", len(orphans), flush=True)
def alive(pid):
    return f'"{pid}"' in subprocess.run(["tasklist", "/fo", "csv", "/nh", "/fi", f"PID eq {pid}"], capture_output=True, text=True).stdout
found = tried = 0; end = time.monotonic() + 240
while time.monotonic() < end and found < 5:
    batch = [subprocess.Popen(["ping", "-n", "60", "127.0.0.1"], stdout=-3, stdin=-3) for _ in range(20)]
    tried += len(batch)
    for p in batch:
        if p.pid in orphans:
            found += 1; o = orphans.pop(p.pid)
            print("reused", p.pid, "orphan", o, "alive before", alive(o), "tree_rss_mb", tree_rss_mb(p.pid), flush=True)
            r = subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True, text=True)
            time.sleep(0.5)
            print("   taskkill:", r.returncode, r.stdout.strip().replace("\n", " | "), r.stderr.strip(), "-> orphan alive after", alive(o), flush=True)
        else:
            p.kill()
    for p in batch: p.wait()
print("started", tried, "reused", found)
for o in orphans.values(): subprocess.run(["taskkill", "/F", "/PID", str(o)], capture_output=True)
