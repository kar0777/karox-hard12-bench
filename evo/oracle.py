"""Do the authors' own solutions pass in this runner? python oracle.py <tasks dir> <task>: solve.sh and the tests of every round."""
import re, subprocess, sys
from pathlib import Path
root = Path(sys.argv[1]) / sys.argv[2]; name = "evo"
def sh(*a, **k): return subprocess.run(a, text=True, capture_output=True, encoding="utf-8", errors="replace", **k)
b = sh("docker", "build", "-q", "-t", name, str(root / "environment"))
if b.returncode: sys.exit("ORACLE build failed " + b.stderr[-1500:])
sh("docker", "run", "-d", "--name", name, "--cpus", "2", "--memory", "6g", name, "sleep", "infinity")
sh("docker", "exec", name, "mkdir", "-p", "/app", "/logs/verifier")
for d in sorted((root / "steps").iterdir(), key=lambda d: int(d.name.split("-")[1])):
    sh("docker", "cp", str(d / "solution"), f"{name}:/solution")
    s = sh("docker", "exec", "-w", "/app", name, "timeout", "900", "bash", "/solution/solve.sh")
    sh("docker", "exec", name, "sh", "-c", "rm -rf /solution /logs/verifier/*")
    sh("docker", "cp", str(d / "tests"), f"{name}:/tests")
    t = sh("docker", "exec", "-w", "/app", name, "timeout", "900", "bash", "/tests/test.sh")
    reward = sh("docker", "exec", name, "cat", "/logs/verifier/reward.txt").stdout.strip()
    sh("docker", "exec", name, "rm", "-rf", "/tests")
    bad = re.findall(r"CASE_RESULT case_id=(\S+).*?requirement_ref=(\S+).*?status=fail", t.stdout)
    print("ORACLE", root.name[6:30], d.name, "reward", reward, "cases", t.stdout.count("CASE_RESULT"), "failed", bad[:8], "solve", s.returncode, flush=True)
