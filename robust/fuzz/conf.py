"""conf.py SEED N: KaroX's own files (hooks, MCP, plugins, skills, models, settings, sign-ins, update check) with
one part replaced by something else. KaroX may warn or refuse with its own error; it may not fall over."""
import asyncio, collections, copy, json, os, random, sys, tempfile, traceback, contextlib, io
from pathlib import Path
H = Path(tempfile.mkdtemp(prefix="conf")); os.environ.update(KAROX_HOME=str(H), HOME=str(H / "u"), USERPROFILE=str(H / "u")); (H / "u").mkdir()
from karox6 import hooks, plugins, skills, models, settings, update, credentials, model_catalog
from karox6.mcp import client, signin
from karox6.mcp.oauth import OAuth
from karox6.chat_features import mcp_report
ODD = [None, 5, -1, 0, 1e308, float("nan"), "", "x", "\x00", "\ud800", [], {}, [None], ["a", 1], {"a": 1}, {"": ""}, True, "é" * 300, [[[]]], 10**400]
HOOK = {"hooks": {"PreToolUse": [{"matcher": "Bash|Write", "hooks": [{"type": "command", "command": "exit 0", "timeout": 3}]}], "Stop": [{"hooks": [{"type": "command", "command": "exit 0"}]}]}}
MCP = {"mcpServers": {"a": {"command": "no-such-cmd-xyz", "args": ["-y", "p"], "env": {"K": "${V:-d}"}, "cwd": "/tmp", "timeout": 5}, "b": {"type": "http", "url": "http://127.0.0.1:9/mcp", "headers": {"A": "b"}, "oauth": {"clientId": "c", "callbackPort": 1}}}}
PLUG = {"name": "p", "version": "1", "description": "d", "author": {"name": "n"}}
MODELS = {"models": {"m": {"vision": True, "context_window": 1000, "price_step": 5}}, "servers": {"https://a/v1": {"m": {"context_window": 5}}}}
UPD = {"repo": "r", "branch": "b", "checked": 1.0, "version": "7.0.0", "commit": "abc", "installed": ""}
GRANT = {"access_token": "t", "refresh_token": "r", "expires": 5, "client_id": "c", "token_endpoint": "https://a/t", "resource": "https://a", "client_secret": "s", "auth_method": "x"}
SET = {"model": "m", "provider": "openai-chat", "base_url": "https://a/v1", "max_steps": 5, "efforts": ["low", "high"], "models": {"m": {"efforts": ["low"]}}, "profiles": {"p": {"model": "q", "base_url": "https://b", "efforts": ["low"]}}}
def paths(o, at=()):
    yield at
    for k, v in (o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else ()): yield from paths(v, at + (k,))
def put(o, at, v):
    if not at: return v
    o = copy.deepcopy(o); t = o
    for k in at[:-1]: t = t[k]
    t[at[-1]] = v; return o
def odd(r, doc):
    for _ in range(r.choice([1, 1, 2])): doc = put(doc, r.choice(list(paths(doc))), copy.deepcopy(r.choice(ODD)))
    raw = json.dumps(doc).encode()
    k = r.random()
    if k < .08: raw = raw[: r.randrange(len(raw) + 1)]
    elif k < .14: raw = bytearray(raw or b" "); raw[r.randrange(len(raw))] = r.randrange(256); raw = bytes(raw)
    elif k < .17: raw = b"\xef\xbb\xbf" + raw
    elif k < .19: raw = raw.decode("utf-8", "replace").encode("utf-16")
    elif k < .20: raw = b"[" * 100000
    return raw
def w(p, raw): p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(raw)
def a_hooks(r):
    w(H / "hooks.json", odd(r, HOOK)); warn = []; hs = hooks.load(H, warn)
    for h in hs: hooks._matches(h.matcher, "bash"); pass
def a_mcp(r):
    p = H / "mcp.json"; w(p, odd(r, MCP)); said = []
    cs = client.configured_servers(p); [client.describe_server(s) for s in cs.values()]
    try: tools, hs = asyncio.run(client.load_mcp_tools(p, warn=said.append, home=H))
    except ValueError: pass
def a_plugin(r):
    f = H / "plugins" / "p"; w(f / ".claude-plugin" / "plugin.json", odd(r, PLUG)); w(f / ".mcp.json", odd(r, MCP)); w(f / "hooks" / "hooks.json", odd(r, HOOK))
    [str(p.parts()) for p in plugins.plugins(H)]; [client.describe_server(s) for s in plugins.mcp_servers(H, lambda t: None).values()]; hooks.load(H, [])
def a_skill(r):
    t = "---\nname: a\ndescription: d\nallowed-tools: x\n---\nbody $ARGUMENTS\n"; raw = bytearray(t.encode())
    for _ in range(r.randint(0, 6)): i = r.randrange(len(raw)); raw[i:i + r.choice([0, 1, 9])] = r.choice([b"\n---\n", b"\xff", b": ", b"\r\n", b"|\n", b"\x00", b"'", b'"', b"- ", b"", b"\t", b"#"])
    w(H / "skills" / "a" / "SKILL.md", bytes(raw)); w(H / "commands" / "c.md", bytes(raw)); ss = skills.discover(H, H, commands=True); skills.listing(ss); [skills.expand(s, "x y") for s in ss]
def a_models(r):
    w(H / models.FILE_NAME, odd(r, MODELS)); models.model_info("m", H, "https://a/v1"); models.remember(H, "m", "https://a/v1", vision=False); models.model_info("m", H, "https://a/v1")
CAT = {"a/m": {"context_window": 5, "vision": True}}
def a_catalog(r): w(H / model_catalog.FILE_NAME, odd(r, json.loads(CATRAW) if CATRAW else CAT)); models.model_info("deepseek-chat", H, "https://api.deepseek.com/v1"); models.model_info("m", H, None)
real = Path(os.environ.get("REAL_CAT", "")); CATRAW = None
def a_update(r): w(H / update.STATE_FILE, odd(r, UPD)); update.check_cached(H, update.Source("r", "b"), now=2.0, fetch=lambda s: ("7.0.0", "abc"))
def a_grant(r):
    signin._save(H, "https://a", GRANT); credentials.save_key(H, odd(r, GRANT).decode("utf-8", "replace"), signin._key("https://a"))
    g = signin.load_grant(H, "https://a")
    if g:
        import httpx
        async def go():
            async with httpx.AsyncClient(transport=httpx.MockTransport(lambda q: httpx.Response(401)), auth=signin.SignedIn(H, "https://a", transport=httpx.MockTransport(lambda q: httpx.Response(400)))) as c: await c.get("https://a")
        asyncio.run(go())
    k = credentials.key_path(H, signin._key("https://a")); w(k, odd(r, GRANT)); signin.load_grant(H, "https://a")
def a_oauth(r):
    p = H / "mcp" / "oauth.json"; w(p, OA if r.random() < .0 else odd(r, json.loads(OA))); o = OAuth(p); o.valid_access("t"); o.respond("GET", "/oauth/authorize?client_id=c", {}, b""); o.respond("POST", "/oauth/token", {}, b"grant_type=refresh_token&refresh_token=r"); o.respond("POST", "/oauth/register", {}, b'{"redirect_uris":["https://claude.ai/api/mcp/auth_callback"]}')
def a_settings(r):
    doc = json.loads(json.dumps(SET)); doc = put(doc, r.choice([p for p in paths(doc) if p]), r.choice([5, -1, 0, 1e308, float("nan"), "", "x", [], {}, ["a", 1], {"a": 1}, True, [[]], 10**400]))
    lines = []; settings._toml_table_lines(lines, doc); raw = "\n".join(lines).encode()
    if r.random() < .1: raw = raw[: r.randrange(len(raw))]
    p = H / "c.toml"; w(p, raw)
    for prof in (None, "p"):
        try: settings.load_settings(prof, p)
        except settings.SettingsError: pass
    settings.saved_providers(p)
    try: settings.save_provider("z", {"model": "m", "base_url": "https://c"}, p)
    except settings.SettingsError: return
    assert settings.saved_providers(p)["z"]["model"] == "m"
OA = "{}"
def seed_oauth():
    global OA
    p = H / "o.json"; o = OAuth(p); _, _, b = o.respond("POST", "/oauth/register", {}, b'{"redirect_uris":["https://claude.ai/api/mcp/auth_callback"]}'); OA = p.read_text() if p.is_file() else "{}"
seed_oauth()
ALL = [a_hooks, a_mcp, a_plugin, a_skill, a_models, a_catalog, a_update, a_grant, a_oauth, a_settings]
seed, n = int(sys.argv[1]), int(sys.argv[2]); only = sys.argv[3:]; bad = collections.Counter(); first = {}; ran = collections.Counter()
for s in range(seed, seed + n):
    r = random.Random(s); f = ALL[s % len(ALL)]
    if only and f.__name__ not in only: continue
    ran[f.__name__] += 1
    try:
        with contextlib.redirect_stderr(io.StringIO()): f(r)
    except BaseException as e:
        if isinstance(e, KeyboardInterrupt): raise
        tb = [l.strip() for l in traceback.format_exc().splitlines() if "karox6" in l and "File" in l][-1:]; k = (f.__name__, type(e).__name__, str(tb)[-70:]); bad[k] += 1; first.setdefault(k, (s, str(e)[:120]))
print("runs", dict(ran), "bad", sum(bad.values())); [print(v, k, first[k]) for k, v in bad.most_common(40)]
