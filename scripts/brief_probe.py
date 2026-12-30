"""brief1: does the model still use the browser when its tools are one sentence each? Run once per wheel and attempt."""
import asyncio, importlib.metadata as md, os, re, subprocess, sys, tempfile
from pathlib import Path
from karox6.core.session import Session, SessionConfig
from karox6.providers.openai_chat import OpenAIChatProvider

PAGE = "<!doctype html><meta charset=utf-8><title>{title}</title><body>{body}</body>"
COUNTER = PAGE.format(title="Counter", body="""<button id=add>Add</button><output id=n>7</output><script>
let n = 7; const out = document.getElementById('n');
document.getElementById('add').addEventListener('click', () => { n = (n * 31 + 17) % 1009; out.textContent = n; });
</script>""")
BROKEN = PAGE.format(title="Prices", body="""<table id=t></table><script src=prices.js></script>""")
PRICES = """const rows = [['tea', 3], ['milk', 2], ['bread']];
const cells = rows.map(([name, price]) => `<tr><td>${name}</td><td>${price.toFixed(2)}</td></tr>`);
document.getElementById('t').innerHTML = cells.join('');
"""
TABS = PAGE.format(title="Tabs", body="""<button id=a>First</button><button id=b>Second</button><p id=one>one</p><p id=two hidden>two</p><script>
const show = (x) => { one.hidden = x !== 'one'; two.hidden = x !== 'two'; };
a.onclick = () => show('one'); b.onclick = () => show('tow');
</script>""")
n = 7
for _ in range(9): n = (n * 31 + 17) % 1009
def table(w):
    """what prices.js puts into the table"""
    code = "const t = {}; global.document = {getElementById: () => t, querySelector: () => t, addEventListener: (_, f) => f()}; eval(require('fs').readFileSync(process.argv[1], 'utf8')); console.log(t.innerHTML)"
    return subprocess.run(["node", "-e", code, str(w / "prices.js")], capture_output=True, encoding="utf-8", timeout=20).stdout
TASKS = {
    "count": ("counter.html", {"counter.html": COUNTER}, "Open {page} in a browser, click the Add button nine times and tell me the number the page then shows.",
              lambda w, said: re.search(rf"\b{n}\b", said) is not None),
    "fault": ("prices.html", {"prices.html": BROKEN, "prices.js": PRICES}, "{page} shows an empty table. Find out why and fix it: a row without a price shows a dash. See for yourself that the page is right afterwards.",
              lambda w, said: "2.00" in table(w) and re.search(r"bread\W+td\W+td\W*?[-\u2013\u2014]", table(w)) is not None),
    "tabs": ("tabs.html", {"tabs.html": TABS}, "In {page} the Second button hides both texts. Fix it and check in the browser that both buttons work.",
             lambda w, said: "'tow'" not in (w / "tabs.html").read_text()),
}

async def one(name):
    page, files, task, right = TASKS[name]
    w = Path(tempfile.mkdtemp()); deep = w / "src/shop/web/static"; deep.mkdir(parents=True)
    (w / "pyproject.toml").write_text('[project]\nname = "shop"\nversion = "1.0"\n'); (w / "src/shop/__init__.py").write_text("")
    for i in range(20): (w / f"src/shop/part{i}.py").write_text(f"def f{i}(x):\n    return x + {i}\n")
    for f, text in files.items(): (deep / f).write_text(text)
    p = OpenAIChatProvider("https://freeinference.org/v1", os.environ["K"])
    s = Session(SessionConfig(model="glm-5.3-flash", workspace=w, home=Path(tempfile.mkdtemp())), p)
    async for e in s.run(task.format(page=f"src/shop/web/static/{page}")):
        if e.type == "run_finished": status = e.status
    await p.aclose()
    answers = {m.tool_call_id: m for m in s.messages if m.role == "tool"}
    calls = [(c, answers.get(c.id)) for m in s.messages for c in m.tool_calls or [] if c.name in ("browser", "page_screenshot")]
    empty = [c for c, _ in calls if c.arguments.strip() in ("", "{}")]
    worked = [c for c, a in calls if a and c not in empty and not a.is_error]
    said = next((m.content for m in reversed(s.messages) if m.role == "assistant" and m.content), "")
    print(f"RESULT {md.version('karox6')} {name:6} right {bool(right(deep, said))} worked {len(worked)} of {len(calls)} asked {len(empty)} {status} requests {s.usage.requests} input {s.usage.input_tokens}", flush=True)
    if name == "fault": print("  table:", table(deep).strip()[:200])
    for c, a in calls: print("  ", c.name, c.arguments[:160].replace("\n", " "), "->", (a.content if a else "none")[:120].replace("\n", " "))

for name in sys.argv[1:] or TASKS: asyncio.run(one(name))
