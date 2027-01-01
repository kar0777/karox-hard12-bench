"""run.py CHUNK CHUNKS OUT [--cli a,b] [--tasks x,y]: coding agents on a small local model.

Every agent gets the same Exercism exercises, the same model from the same Ollama and a cold
start (the model is unloaded before each run). See data/prereg/local1.md."""
import argparse, json, os, pathlib, random, shutil, signal, subprocess, sys, threading, time, urllib.request
HOME = pathlib.Path.home(); ROOT = HOME / "local1"; API = "http://127.0.0.1:11434"
MODEL = os.environ.get("LOCAL_MODEL", "qwen3.5:4b"); LIMIT = int(os.environ.get("LOCAL_LIMIT", "900"))
SEED, COUNT = 20261231, 20
ASK = ("Solve the exercise in this folder. The instructions are in INSTRUCTIONS.md. Write the solution in {file}; "
       "{test} holds the tests, do not change it. Run them with: python -m pytest -q {test}")
LAUNCH = ["ollama", "launch"]
def commands(ask, f, t):
    via = lambda n, *a: [*LAUNCH, n, "--model", MODEL, "--yes", "--", *a]
    return {
        "karox": ["karox", "run", "--base-url", API + "/v1", "-m", MODEL, ask],
        "karox_dev1": [str(HOME / "dev1/bin/karox"), "run", "--base-url", API + "/v1", "-m", MODEL, ask],
        "claude": via("claude", "-p", ask, "--dangerously-skip-permissions"),
        "opencode": via("opencode", "run", ask),
        "codex": via("codex", "exec", "--dangerously-bypass-approvals-and-sandbox", "--skip-git-repo-check", ask),
        "qwen": via("qwen", "-p", ask, "--yolo"),
        "pi": via("pi", "-p", ask),
        "aider": ["aider", "--model", "ollama_chat/" + MODEL, "--yes-always", "--no-check-update", "--analytics-disable", "--no-show-model-warnings",
                  "--read", "INSTRUCTIONS.md", "--read", t, "--auto-test", "--test-cmd", "python -m pytest -q " + t, "--message", ask, f],
    }
def api(path, body=None):
    r = urllib.request.Request(API + path, json.dumps(body).encode() if body else None, {"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(r, timeout=120).read() or b"{}")
def unload():
    for m in api("/api/ps").get("models") or []: api("/api/generate", {"model": m["name"], "keep_alive": 0})
    end = time.time() + 30
    while api("/api/ps").get("models") and time.time() < end: time.sleep(.3)
def tasks():
    ex = ROOT / "exercism/exercises/practice"; conf = json.loads((ROOT / "exercism/config.json").read_text())["exercises"]["practice"]
    pool = sorted(e["slug"] for e in conf if e.get("status") != "deprecated" and e["difficulty"] <= 4 and len(files(ex / e["slug"])[0]) == 1)
    return ex, random.Random(SEED).sample(pool, COUNT)
def files(d):
    c = json.loads((d / ".meta/config.json").read_text())["files"]; return c["solution"], c["test"]
def tree(root):
    kids = {}
    for p in pathlib.Path("/proc").iterdir():
        if p.name.isdigit():
            try: s = (p / "stat").read_text().rsplit(")", 1)[1].split(); kids.setdefault(int(s[1]), []).append(int(p.name))
            except OSError: pass
    out, todo = [], [root]
    while todo: x = todo.pop(); out.append(x); todo += kids.get(x, [])
    return out
def pss(pid):
    try: return next(int(l.split()[1]) for l in open(f"/proc/{pid}/smaps_rollup") if l.startswith("Pss:"))
    except (OSError, StopIteration): return 0
def run(cli, slug, ex, out):
    d = ex / slug; (sol,), tests = files(d); t = tests[0]
    w = ROOT / "work" / f"{cli}-{slug}"; shutil.rmtree(w, ignore_errors=True); w.mkdir(parents=True)
    for x in (sol, *tests): shutil.copy(d / x, w / x)
    text = "".join((d / ".docs" / n).read_text() + "\n" for n in ("introduction.md", "instructions.md", "instructions.append.md") if (d / ".docs" / n).exists())
    (w / "INSTRUCTIONS.md").write_text(text); g = lambda *a: subprocess.run(["git", *a], cwd=w, capture_output=True)
    g("init"); g("add", "-A"); g("-c", "user.name=a", "-c", "user.email=a@b.c", "commit", "-m", "start")
    home = ROOT / "home" / cli; home.mkdir(parents=True, exist_ok=True); unload()
    env = {**os.environ, "PWD": str(w), "HOME": str(home), "KAROX_HOME": str(home / ".karox6"), "OLLAMA_API_BASE": API, "API_TIMEOUT_MS": "900000"}
    log = open(out / f"{cli}-{slug}.log", "wb"); t0 = time.time(); peak = [0]
    p = subprocess.Popen(commands(ASK.format(file=sol, test=t), sol, t)[cli], cwd=w, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    def watch():
        while p.poll() is None: peak[0] = max(peak[0], sum(map(pss, tree(p.pid)))); time.sleep(1)
    th = threading.Thread(target=watch, daemon=True); th.start(); late = False
    try: p.wait(LIMIT)
    except subprocess.TimeoutExpired: late = True
    took = time.time() - t0
    try: os.killpg(p.pid, signal.SIGKILL)
    except OSError: pass
    p.wait(); ps = api("/api/ps").get("models") or [{}]
    for x in tests: shutil.copy(d / x, w / x)  # the tests as they were
    try: r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", *tests], cwd=w, capture_output=True, timeout=60); ok = r.returncode == 0
    except subprocess.TimeoutExpired: ok = False
    shutil.copy(w / sol, out / f"{cli}-{slug}.py")
    changed = bool(g("diff", "--name-only", "HEAD~0", "--", sol).stdout.strip()) or cli == "aider" and bool(g("diff", "--name-only", g("rev-list", "--max-parents=0", "HEAD").stdout.decode().strip(), "--", sol).stdout.strip())
    row = dict(cli=cli, task=slug, solved=ok, changed=changed, seconds=round(took, 1), late=late, code=p.returncode, peak_mb=round(peak[0] / 1024), window=ps[0].get("context_length"), model=MODEL)
    print(json.dumps(row), flush=True); open(out / "rows.jsonl", "a").write(json.dumps(row) + "\n")
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("chunk", type=int); a.add_argument("chunks", type=int); a.add_argument("out", type=pathlib.Path); a.add_argument("--cli"); a.add_argument("--tasks"); a = a.parse_args()
    a.out.mkdir(parents=True, exist_ok=True); ex, chosen = tasks(); print("tasks", chosen, flush=True)
    names = a.cli.split(",") if a.cli else [c for c in commands("", "", "") if c != "karox_dev1"]
    mine = a.tasks.split(",") if a.tasks else chosen[a.chunk::a.chunks]
    for n, slug in enumerate(mine):
        k = (a.chunk + n * a.chunks) % len(names)
        for cli in names[k:] + names[:k]: run(cli, slug, ex, a.out)  # another one begins each time
