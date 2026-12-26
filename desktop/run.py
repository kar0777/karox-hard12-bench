"""One run of a coding CLI as on an ordinary PC. Usage: python desktop/run.py OUT_DIR ARM TASK (key in LANE_KEY).
ARM: karox | karoxmax (thinking effort max sent) | karoxlong (longer answers allowed) | karoxNN (the devNN wheel) | claude_code | zcode. Every arm gets the same task text, model, endpoint, folder, Chrome and open internet, and its own defaults."""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path

here = Path(__file__).resolve().parent
out = Path(sys.argv[1]).resolve(); out.mkdir(parents=True, exist_ok=True)
arm = sys.argv[2]
cfg = json.loads((here / "run.json").read_text(encoding="utf-8"))
cfg["task"] = sys.argv[3]
cfg["result"] = cfg.get("results", {}).get(cfg["task"], cfg["result"])  # the file name a task asks for
key = os.environ["LANE_KEY"]
assert key, "the key secret is empty"
home = Path.home()
work = home / "Documents" / cfg["task"]; work.mkdir(parents=True, exist_ok=True)
if (here / "tasks" / cfg["task"]).is_dir(): shutil.copytree(here / "tasks" / cfg["task"], work, dirs_exist_ok=True)
# an ordinary PC has no CI variables (tools behave differently when they see them)
env = {k: v for k, v in os.environ.items() if not re.match(r"(?i)(GITHUB_|RUNNER_|ACTIONS_|CI$|LANE_KEY$)", k)}
task = (here / "tasks" / f"{cfg['task']}.md").read_text(encoding="utf-8")
site, model, stdin = cfg["site"], cfg["model"], None
if arm.startswith("karox"):  # karoxNN: that dev wheel, the karox flags
    env["KAROX_API_KEY"] = key
    stdin = task
    cmd = ["karox", "run", "--json", "--provider", cfg.get("provider", "openai-chat"), "--base-url", site + "/v1" * (cfg.get("provider") != "anthropic"), "--api-key-env", "KAROX_API_KEY", "--model", model,
           "--context-window", str(cfg["context_window"]), "--approve-dangerous", "allow", *cfg.get(arm + "_flags", cfg["karox_flags"]), "-"]
elif arm == "claude_code":
    names = ["ANTHROPIC_MODEL", "ANTHROPIC_SMALL_FAST_MODEL", "ANTHROPIC_DEFAULT_HAIKU_MODEL", "ANTHROPIC_DEFAULT_SONNET_MODEL",
             "ANTHROPIC_DEFAULT_OPUS_MODEL", "CLAUDE_CODE_SUBAGENT_MODEL"]
    env |= {n: model for n in names} | {"DISABLE_AUTOUPDATER": "1", "API_TIMEOUT_MS": "1800000"}
    # on the real Claude API the CLI keeps its own answer limit: the 64000 of the free lane cost it a page (run 52001769339)
    env |= {"ANTHROPIC_API_KEY": key} if cfg.get("provider") == "anthropic" else {
        "ANTHROPIC_BASE_URL": site, "ANTHROPIC_AUTH_TOKEN": key, "CLAUDE_CODE_MAX_OUTPUT_TOKENS": "64000"}
    cmd = ["claude", "-p", "--dangerously-skip-permissions", "--output-format", "stream-json", "--verbose", *cfg.get("claude_code_flags", [])]
    stdin = task
else:
    conf = {"schemaVersion": 1, "config": {
        "providerConfigRules": {"providerRules": [{"providerId": "lane", "providerName": "Lane", "config": {
            "group": "standard-personal", "access": {"type": "api-key", "apiKey": key},
            "api": {"type": "anthropic-messages", "baseUrl": site}, "personalModelIds": [model]}}]},
        "modelConfigRules": {"providerModelRules": [], "manualProviderModelRules": []},
        "defaultModelSelection": {"providerId": "lane", "modelId": model}}}
    f = home / ".zcode" / "v2" / "provider_config.json"; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(conf)); f.chmod(0o600)
    cmd = ["node", os.environ["ZCODE_CJS"], "--prompt", task, "--cwd", str(work), "--mode", "yolo", "--output-format", "stream-json",
           "--browser-use=headless", "--browser-executable", shutil.which("google-chrome")]
print("arm", arm, "workspace", work, flush=True)
t = time.time()
with open(out / "events.jsonl", "wb") as o, open(out / "stderr.txt", "wb") as e:
    try: code = subprocess.run(cmd, input=(stdin or "").encode(), stdout=o, stderr=e, cwd=work, env=env, timeout=60 * cfg["limit_minutes"]).returncode
    except subprocess.TimeoutExpired: code = "time limit"
seconds = round(time.time() - t)
events = []
for line in (out / "events.jsonl").read_text(encoding="utf-8", errors="replace").splitlines():
    try: events.append(json.loads(line))
    except ValueError: pass
events = [x for x in events if isinstance(x, dict)]
end = next((x for x in reversed(events) if "final_text" in x or x.get("type") == "result"), {})
text = next((end[k] for k in ("final_text", "result", "response") if isinstance(end.get(k), str)), "")
(out / "final.md").write_text(text, encoding="utf-8")
blocks = re.findall(r"```(?:html)?\s*\n(.*?)\n```", text, re.S)
html = max((b for b in blocks if "<html" in b.lower()), key=len, default="")
if html: (out / "reply.html").write_text(html, encoding="utf-8")
shutil.copytree(work, out / "workspace", dirs_exist_ok=True, ignore=shutil.ignore_patterns("node_modules", ".git", "*.exe", "*.zip", "venv", ".venv"))
found = sorted((out / "workspace").rglob(cfg["result"]), key=lambda f: len(f.parts))
page = next((f for f in (out / "workspace" / cfg["result"], *found, out / "reply.html") if f.is_file()), None)
if page: shutil.copy(page, out / "result.html")
small = {k: v for k, v in end.items() if k not in ("final_text", "result", "response") and len(json.dumps(v)) < 1500}
info = dict(task=cfg["task"], arm=arm, exit=code, seconds=seconds, page_from=page and page.name, page_bytes=page and page.stat().st_size,
            reply_only_html=bool(html) and not re.sub(r"```.*?```", "", text, flags=re.S).strip(), end=small)
(out / "info.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
print(json.dumps(info, indent=1).replace(key, "***"))
for src, name in ((home / ".karox6" / "sessions", "sessions"), (home / ".claude" / "projects", "sessions")):
    if src.is_dir(): shutil.copytree(src, out / name, dirs_exist_ok=True)
if arm.startswith("karox"):  # a lane that drops the thinking makes the run worthless (data/prereg/mem1.md)
    from lane_check import seen_share
    print("thinking the model got back (steps, share; about 1.0 is right):", *seen_share(out / "sessions"), flush=True)
hidden = 0
for f in out.rglob("*"):
    if f.is_file() and key.encode() in (data := f.read_bytes()):
        f.write_bytes(data.replace(key.encode(), b"***")); hidden += 1
print("files where the key was blanked:", hidden)
print((out / "stderr.txt").read_text(encoding="utf-8", errors="replace")[-1500:])
sys.exit(0 if page else 1)
