"""One EvoCode-Bench task (MIT, UniPat-AI) with one KaroX wheel: every round is a user message in the same conversation,
after each the round's cumulative tests run in the container. python run.py <tasks dir> <task> <config json> <out dir>
Env: URL, MODEL, K (key), ROUND_S (time limit per round), LAST_S (no new round after so many seconds)."""
import json, os, re, subprocess, sys, time
from pathlib import Path
tasks, task, config, out = Path(sys.argv[1]), sys.argv[2], json.loads(sys.argv[3]), Path(sys.argv[4])
root = tasks / task; out.mkdir(parents=True, exist_ok=True); name = "evo"; began = time.time()
def sh(*a, **k): return subprocess.run(a, text=True, capture_output=True, encoding="utf-8", errors="replace", **k)
b = sh("docker", "build", "-q", "-t", name, str(root / "environment"))
if b.returncode: sys.exit("build failed: " + b.stderr[-2000:])
sh("docker", "rm", "-f", name)
r = sh("docker", "run", "-d", "--name", name, "--cpus", "2", "--memory", "6g", "-v", "/opt/kx:/opt/kx:ro", name, "sleep", "infinity")
if r.returncode: sys.exit("start failed: " + r.stderr[-2000:])
sh("docker", "exec", name, "mkdir", "-p", "/app", "/logs/verifier")
cli = config.pop("cli", "")  # "": KaroX, "cc": Claude Code, "replay": the calls of a recorded session, no model
fix = config.pop("testfix", False)  # d7_w5: the tests build only main packages (data/prereg/evo3.md)
if cli == "replay": sh("docker", "cp", config["session"], f"{name}:/opt/session.jsonl"); config["session"] = "/opt/session.jsonl"
drive = Path(__file__).with_name({"cc": "drive_cc.py", "replay": "drive_replay.py"}.get(cli, "drive.py")).read_text(encoding="utf-8")
log = open(out / "drive.err", "w")
p = subprocess.Popen(["docker", "exec", "-i", "-w", "/app", name, "/opt/kx/venv/bin/python", "-X", "utf8", "-c", drive],
                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log, text=True, encoding="utf-8")
def say(x): p.stdin.write(json.dumps(x) + "\n"); p.stdin.flush()
config.setdefault("max_seconds", float(os.environ.get("ROUND_S", 1200)))
say({"url": os.environ["URL"], "model": os.environ["MODEL"], "key": os.environ["K"], "config": config})
rounds = sorted((d for d in (root / "steps").iterdir()), key=lambda d: int(d.name.split("-")[1]))
with open(out / "result.jsonl", "w", encoding="utf-8") as res:
    for d in rounds:
        n = int(d.name.split("-")[1])
        if time.time() - began > float(os.environ.get("LAST_S", 18000)): print("out of time before round", n); break
        say({"round": n, "prompt": (d / "instruction.md").read_text(encoding="utf-8")})
        line = p.stdout.readline()
        if not line: print("the driver ended", (out / "drive.err").read_text()[-1500:]); break
        rec = json.loads(line)
        # The tests are in the container only while they run (they would give the answers away).
        sh("docker", "cp", str(d / "tests"), f"{name}:/tests")
        sh("docker", "exec", name, "sh", "-c", "rm -f /logs/verifier/*")
        if fix:
            script = sh("docker", "exec", name, "cat", "/tests/test.sh").stdout; loop = "in $(go list ./... 2>/dev/null); do"
            assert script.count(loop) == 1
            script = script.replace(loop, """in $(go list -f '{{if eq .Name "main"}}{{.ImportPath}}{{end}}' ./... 2>/dev/null); do""")
            sh("docker", "exec", "-i", name, "sh", "-c", "cat > /tests/test.sh", input=script)
        try: t = sh("docker", "exec", "-w", "/app", name, "timeout", "900", "bash", "/tests/test.sh", timeout=960); text = t.stdout + t.stderr
        except subprocess.TimeoutExpired: text = "TEST TIMEOUT"
        reward = sh("docker", "exec", name, "cat", "/logs/verifier/reward.txt").stdout.strip()
        sh("docker", "exec", name, "rm", "-rf", "/tests", "/logs/verifier/ctrf.json", "/logs/verifier/reward.txt")
        cases = [dict(re.findall(r'(\w+)=("[^"]*"|\S+)', l)) for l in text.splitlines() if l.startswith("CASE_RESULT")]
        rec.update(task=task, rounds=len(rounds), reward=reward, cases=[(c.get("case_id"), c.get("origin_step"), c.get("requirement_ref"), c.get("status")) for c in cases])
        (out / f"tests-{n}.txt").write_text(text[-400_000:], encoding="utf-8")
        res.write(json.dumps(rec) + "\n"); res.flush()
        ok = sum(c[3] == "success" for c in rec["cases"])
        print(f"{task[6:30]} round {n}/{len(rounds)} reward {reward} cases {ok}/{len(cases)} {rec['status']} {rec['steps']} steps {rec['s']} s ctx {rec['context']} {rec['notes']} {rec['reason']}", flush=True)
p.stdin.close()
try: p.wait(30)
except subprocess.TimeoutExpired: p.kill()
sh("docker", "cp", f"{name}:/root/.karox6/sessions", str(out / "sessions"))
