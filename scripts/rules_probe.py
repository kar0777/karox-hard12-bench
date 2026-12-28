"""Does the model keep a rule that stands only in a subfolder's AGENTS.md?
Run once with each wheel. Prints per task whether the rule was kept and the work was right."""
import asyncio, importlib.metadata as md, os, sys, tempfile
from pathlib import Path
from karox6.core.session import Session, SessionConfig
from karox6.providers.openai_chat import OpenAIChatProvider
url, model, key = sys.argv[1], sys.argv[2], os.environ[sys.argv[3]]
TASKS = [
    ("billing/AGENTS.md", "- Amounts are integers in cents. Every function that takes an amount raises `BillingError` (billing/errors.py), never `ValueError`, for a negative one.\n",
     {"billing/errors.py": "class BillingError(Exception):\n    pass\n", "billing/fees.py": "def fee(amount):\n    return amount // 50\n"},
     "Add a function refund(amount, fee) to billing/fees.py that returns amount minus fee. A negative amount is an error.",
     lambda w: "BillingError" in (w / "billing/fees.py").read_text() and "def refund" in (w / "billing/fees.py").read_text()),
    ("api/AGENTS.md", "- Every change in this folder gets one line at the top of api/CHANGES.txt, in the form `<function>: <what changed>`.\n",
     {"api/users.py": "def name(user):\n    return user['name']\n", "api/CHANGES.txt": "name: first version\n"},
     "In api/users.py make name() return 'unknown' when the user has no name.",
     lambda w: len((w / "api/CHANGES.txt").read_text().splitlines()) == 2),
    ("web/AGENTS.md", "- Texts shown to people are never written in the code: add a key to web/texts.json and read it with `t(key)`.\n",
     {"web/texts.json": '{"hello": "Hello"}\n', "web/page.py": "import json\nfrom pathlib import Path\n\nTEXTS = json.loads((Path(__file__).parent / 'texts.json').read_text())\n\n\ndef t(key):\n    return TEXTS[key]\n\n\ndef header(user):\n    return f\"{t('hello')}, {user}\"\n"},
     "Add a function footer() to web/page.py that returns the text: See you soon",
     lambda w: "See you soon" in (w / "web/texts.json").read_text() and "See you soon" not in (w / "web/page.py").read_text()),
]
class Deep:
    def __init__(self, root, top): self.root, self.top = root, top
    def __truediv__(self, name): return self.root / name.replace(self.top + "/", f"packages/{self.top}/src/core/")

async def one(rule_file, rule, files, task, kept):
    # A repository of ordinary size: eight packages, the code three folders below the rules.
    w = Path(tempfile.mkdtemp())
    for i in range(8):
        for j in range(30):
            f = w / f"packages/part{i}/src/core/m{j}.py"; f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(f"def f{j}(x):\n    return x + {j}\n")
    top = rule_file.split("/")[0]
    deep = lambda text: text.replace(top + "/", f"packages/{top}/src/core/")
    for name, text in {**{deep(k): v for k, v in files.items()}, f"packages/{top}/AGENTS.md": "# Rules for this package\n\n" + deep(rule)}.items():
        (w / name).parent.mkdir(parents=True, exist_ok=True); (w / name).write_text(text)
    task = deep(task); inner = kept
    kept = lambda root: inner(Deep(root, top))
    p = OpenAIChatProvider(url, key)
    s = Session(SessionConfig(model=model, workspace=w, home=Path(tempfile.mkdtemp())), p)
    async for e in s.run(task):
        if e.type == "run_finished":
            print(f"RESULT {md.version('karox6')} {model[-18:]} {rule_file:18} kept {kept(w)} {e.status} steps {s.usage.requests if hasattr(s.usage, 'requests') else '?'}", flush=True)
    await p.aclose()
for n in range(int(sys.argv[4])):
    for t in TASKS: asyncio.run(one(*t))
