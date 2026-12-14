"""When did a KaroX trial first have a passing solution? Model-less.

    python3 scripts/prefix_grade.py <trial artifact dir> <out dir>

Replays the recorded writes of each trial (edit, write, and every shell command that can change files) in
order on a fresh task image without network, keeps the diff after each step, then grades every distinct
source state with the task's hidden tests. `faithful` says whether the replay ended in the trial's own final
source diff: rows of unfaithful trials are not evidence. Writes <out dir>/prefix.jsonl.
"""
import hashlib
import json
import pathlib
import re
import subprocess
import sys

TEST = re.compile(r"pytest|unittest|\btox\b|bin/test|runtests")
MUTATES = re.compile(r"<<|sed -i|\brm\b|\bmv\b|\bcp\b|\btee\b|write_text|\.write\(|\bgit (checkout|restore|apply|stash)\b"
                     r"|perl -|\bpatch\b|--fix|\bblack\b|ruff format|\bmkdir\b|\btouch\b|(?<![0-9&])>(?![&>]|\s*/dev/null)|>>")
TESTPATH = re.compile(r"(^|/)(tests?|testing)/|(^|/)(test_[^/]*|conftest)\.py$|_test\.py$")
CAP = 24


def sh(cmd, timeout=1800, stdin=None):
    try:
        p = subprocess.run(cmd, capture_output=True, timeout=timeout, input=stdin)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return 124, b"", b"timeout"


def ex(name, command, timeout=300, stdin=None, wd="/testbed"):
    return sh(["docker", "exec", *(["-i"] if stdin is not None else []), "-w", wd, name, "bash", "-c", command],
              timeout, stdin)


def start(name, image, *flags):
    sh(["docker", "rm", "-f", name])
    sh(["docker", "run", "-d", "--name", name, *flags, "--entrypoint", "sleep", image, "infinity"])


def source_part(diff: bytes) -> bytes:
    """The diff's sections outside test paths, without blob hashes."""
    keep = []
    for part in re.split(rb"(?m)^(?=diff --git )", diff):
        m = re.match(rb"diff --git a/(.+?) b/", part)
        if m and not TESTPATH.search(m.group(1).decode("utf-8", "replace")):
            keep.append(re.sub(rb"(?m)^index .*\n", b"", part).rstrip() + b"\n")
    return b"".join(sorted(keep))


def current_diff(name, head):
    return ex(name, "cp .git/index /tmp/prefix.idx; export GIT_INDEX_FILE=/tmp/prefix.idx; git add -A 2>/dev/null; "
                    f"git diff --cached --binary {head}")[1]


def apply_edit(name, a, wd):
    path = str(a.get("file_path") or "")
    path = path if path.startswith("/") else f"{wd}/{path}"
    rc, data, _ = sh(["docker", "exec", name, "cat", path])
    old, new = str(a["old_string"]).encode(), str(a["new_string"]).encode()
    if rc or not data.count(old):
        return "edit did not match"
    data = data.replace(old, new) if a.get("replace_all") else data.replace(old, new, 1)
    sh(["docker", "exec", "-i", name, "sh", "-c", 'cat > "$1"', "sh", path], stdin=data)
    return None


def replay(name, log, head):
    """[(step, diff)] after every step that changed the tree, and the problems met."""
    states, notes, last, args, step, dirty = [], [], None, {}, 0, False

    def keep():
        nonlocal last
        diff = current_diff(name, head)
        if diff != last:
            states.append((step, diff))
            last = diff

    for line in log.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        kind = e.get("type")
        if kind == "usage":
            if dirty:
                keep()
            step, dirty = e["step"], False
        elif kind == "tool_started":
            args[e["call_id"]] = e.get("arguments") or "{}"
        elif kind == "tool_finished" and e["name"] in ("edit", "write", "bash"):
            try:
                a = json.loads(args.get(e["call_id"], "{}"))
            except ValueError:
                continue
            if e["name"] == "bash":
                c = str(a.get("command") or "")
                if not MUTATES.search(c) or ("stash" in c and "pop" in c and TEST.search(c)):
                    continue
                wd = str(a.get("workdir") or "/testbed")
                rc, _, _ = ex(name, 'timeout 170 bash -c "$(cat)"', 200, c.encode(), wd if wd.startswith("/") else f"/testbed/{wd}")
                if rc == 124:
                    notes.append(f"step {step}: command timed out")
            elif e.get("is_error"):
                continue
            elif e["name"] == "write":
                p = str(a["file_path"])
                p = p if p.startswith("/") else f"/testbed/{p}"
                sh(["docker", "exec", "-i", name, "sh", "-c", 'mkdir -p "$(dirname "$1")"; cat > "$1"', "sh", p],
                   stdin=str(a["content"]).encode())
            else:
                bad = apply_edit(name, a, "/testbed")
                if bad:
                    notes.append(f"step {step}: {bad}")
            dirty = True
    if dirty:
        keep()
    return states, notes


def grade(image, task_dir, diff):
    start("pfgrade", image)
    if diff.strip():
        rc, _, err = ex("pfgrade", "git apply --binary --whitespace=nowarn -", stdin=diff)
        if rc:
            return "apply failed: " + err.decode("utf-8", "replace")[:200]
    sh(["docker", "cp", str(task_dir / "tests"), "pfgrade:/tests"])
    sh(["docker", "exec", "pfgrade", "bash", "/tests/test.sh"], timeout=1500)
    return sh(["docker", "exec", "pfgrade", "cat", "/logs/verifier/reward.txt"])[1].decode().strip()


def main():
    art, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "prefix.jsonl", "w", encoding="utf-8") as fh:
        for trial in sorted(p for p in art.glob("jobs/*/*") if p.is_dir()):
            if not (trial / "agent" / "karox6.jsonl").is_file() or not (trial / "verifier" / "agent.diff").is_file():
                continue  # another CLI's trial, or one that was never graded
            info = json.loads((trial / "result.json").read_text(encoding="utf-8"))
            task = str(info["task_name"]).split("/")[-1]
            task_dir, log = pathlib.Path("hard12_tasks") / task, trial / "agent" / "karox6.jsonl"
            row = {"task": task, "trial": trial.name, "final_reward": ((info.get("verifier_result") or {}).get("rewards") or {}).get("reward")}
            image = "pf-" + task.lower()
            if sh(["docker", "build", "-q", "-t", image, str(task_dir / "environment")], 2400)[0]:
                row["note"] = "build failed"
            else:
                start("pfreplay", image, "--network", "none")
                head = ex("pfreplay", "git rev-parse HEAD")[1].decode().strip()
                states, row["notes"] = replay("pfreplay", log, head)
                mine = source_part(states[-1][1] if states else b"")
                real = source_part((trial / "verifier" / "agent.diff").read_bytes())
                row["faithful"] = mine == real
                if not row["faithful"]:
                    row["src_len"] = [len(mine), len(real)]
                    (out / f"{task}.replay.diff").write_bytes(mine)
                distinct = []
                for step, diff in states:
                    key = hashlib.sha256(source_part(diff)).hexdigest()[:12]
                    if source_part(diff) and (not distinct or distinct[-1][1] != key):
                        distinct.append((step, key, diff))
                row["states"] = [[s, k] for s, k, _ in distinct]
                rewards = {}
                for step, key, diff in distinct[-CAP:]:
                    if key not in rewards:
                        rewards[key] = grade(image, task_dir, diff)
                row["rewards"] = rewards
            sh(["docker", "rm", "-f", "pfreplay", "pfgrade"])
            sh(["docker", "rmi", "-f", image])
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            print(json.dumps(row), flush=True)


main()
