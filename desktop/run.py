"""One KaroX run as on an ordinary PC. Usage: python desktop/run.py OUT_DIR (key in KAROX_API_KEY)."""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path

here = Path(__file__).resolve().parent
out = Path(sys.argv[1]).resolve(); out.mkdir(parents=True, exist_ok=True)
cfg = json.loads((here / "run.json").read_text(encoding="utf-8"))
key = os.environ["KAROX_API_KEY"]
assert key, "the key secret is empty"
work = Path.home() / "Documents" / cfg["task"]; work.mkdir(parents=True, exist_ok=True)
# an ordinary PC has no CI variables (tools behave differently when they see them)
env = {k: v for k, v in os.environ.items() if not re.match(r"(?i)(GITHUB_|RUNNER_|ACTIONS_|CI$)", k)}
exe = shutil.which("karox"); assert exe, "karox is not on PATH"
cmd = [exe, "run", "--json", "--provider", cfg["provider"], "--base-url", cfg["base_url"], "--api-key-env", "KAROX_API_KEY",
       "--model", cfg["model"], "--context-window", str(cfg["context_window"]), "--approve-dangerous", "allow", *cfg["flags"], "-"]
task = (here / "tasks" / f"{cfg['task']}.md").read_bytes()
print("workspace", work, "\ncommand", " ".join(cmd[1:]), flush=True)
t = time.time()
with open(out / "karox.jsonl", "wb") as o, open(out / "karox.stderr.txt", "wb") as e:
    p = subprocess.run(cmd, input=task, stdout=o, stderr=e, cwd=work, env=env)
events = []
for line in (out / "karox.jsonl").read_text(encoding="utf-8", errors="replace").splitlines():
    try: events.append(json.loads(line))
    except ValueError: pass
end = next((x for x in reversed(events) if "final_text" in x), {})
text = end.get("final_text") or ""
(out / "final.md").write_text(text, encoding="utf-8")
blocks = re.findall(r"```(?:html)?\s*\n(.*?)\n```", text, re.S)
html = max((b for b in blocks if "<html" in b.lower()), key=len, default="")
if html: (out / "reply.html").write_text(html, encoding="utf-8")
shutil.copytree(work, out / "workspace", dirs_exist_ok=True, ignore=shutil.ignore_patterns("node_modules", ".git", "*.exe", "*.zip"))
page = next((f for f in (out / "workspace" / cfg["result"], out / "reply.html") if f.is_file()), None)
if page: shutil.copy(page, out / "result.html")
tools = {}
for x in events:
    if x.get("type") == "tool_finished": tools[x["name"]] = tools.get(x["name"], 0) + 1
info = dict(exit=p.returncode, seconds=round(time.time() - t), status=end.get("status"), reason=end.get("reason"), steps=end.get("steps"),
            usage=end.get("usage"), tools=tools, page_from=page and page.name, page_bytes=page and page.stat().st_size,
            reply_only_html=bool(html) and not re.sub(r"```.*?```", "", text, flags=re.S).strip())
(out / "info.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
print(json.dumps(info, indent=1))
sessions = Path.home() / ".karox6" / "sessions"
if sessions.is_dir(): shutil.copytree(sessions, out / "sessions", dirs_exist_ok=True)
leaks = [f for f in out.rglob("*") if f.is_file() and key.encode() in f.read_bytes()]
for f in leaks: f.unlink()
print("files with the key removed:", len(leaks))
sys.exit(0 if page else 1)
