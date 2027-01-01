"""Does a real model answer at once when the final check goes on beside the chat, and does it repair
what the check finds later? The real full-screen chat of KaroX, keys from a pipe.
later_probe.py plain|trap new|old   (key in $K; PYTHONPATH: KaroX src and its repository root)"""
import asyncio, os, pathlib, re, subprocess, sys, tempfile, time
from tests.fullscreen_kit import full_screen, eventually
from karox6.core.config import SessionConfig
from karox6.providers.openai_chat import OpenAIChatProvider
from karox6.tui import ChatApp
case, arm = sys.argv[1:3]
TEXT = '''import re


def slugify(text):
    """"Hello, World" -> "hello-world"."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower())
'''
RENDER = 'import time\n\n\ndef render(page):\n    """Lay out one page (loads the fonts each time)."""\n    time.sleep(5)\n    return f"page {page}"\n'
INDEX = 'from site_tool.text import slugify\n\n\ndef key(section, title):\n    """The sort key of an entry: "Q & A:", "Setup" -> "q-a-setup"."""\n    return slugify(section) + slugify(title)\n'
TESTS = {
 'test_text.py': 'from site_tool.text import slugify\n\n\ndef test_words():\n    assert slugify("Hello, World") == "hello-world"\n',
 'test_render.py': 'import pytest\nfrom site_tool.render import render\n\n\n@pytest.mark.parametrize("page", range(20))\ndef test_page(page):\n    assert render(page) == f"page {page}"\n',
 'test_zindex.py': 'from site_tool.index import key\n\n\ndef test_key():\n    assert key("Q & A:", "Setup") == "q-a-setup"\n'}
TASK = ('slugify("Hello, World!") returns "hello-world-"; slugs must not begin or end with a dash. Fix it and add a test. '
        'Finish with a final_check of the new test and the whole tests directory.')
def project(d):
    ws = d / 'ws'; (ws / 'site_tool').mkdir(parents=True); (ws / 'tests').mkdir()
    (ws / 'site_tool/__init__.py').write_text(''); (ws / 'site_tool/text.py').write_text(TEXT); (ws / 'site_tool/render.py').write_text(RENDER)
    (ws / 'conftest.py').write_text(''); (ws / '.gitignore').write_text('__pycache__/\n')
    files = dict(TESTS)
    if case == 'trap': (ws / 'site_tool/index.py').write_text(INDEX)
    else: del files['test_zindex.py']
    for n, t in files.items(): (ws / 'tests' / n).write_text(t)
    for c in (['init', '-q'], ['add', '.'], ['-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-qm', 'base']): subprocess.run(['git', *c], cwd=ws, check=True)
    return ws
async def main():
    d = pathlib.Path(tempfile.mkdtemp()); ws = project(d)
    with full_screen(d, workspace=ws, rows=50, columns=160) as (ui, keys, _):
        app = ChatApp(config=SessionConfig(model='glm-5.3-flash', workspace=ws, home=d / 'home', final_check=True, chat=True),
            provider=OpenAIChatProvider('https://freeinference.org/v1', os.environ['K']), read_line=ui.read_line, read_answer=ui.dialogs.answer,
            read_secret=ui.dialogs.secret, write=ui.write, display_factory=ui.turn_display, color=False, approval_mode='allow')
        ui.attach_app(app)
        if arm == 'old': app.checks.wake = None
        async with ui:
            run = asyncio.create_task(app.run()); await eventually(lambda: ui.mode == 'prompt')
            t0 = time.monotonic(); keys.send_text(TASK + '\r'); await eventually(lambda: app.work.turn_running, 20)
            answers = []; was = True; quiet = None
            while time.monotonic() - t0 < 840:
                await asyncio.sleep(0.25); now = app.work.turn_running
                if was and not now: answers.append(round(time.monotonic() - t0))
                was = now
                later = app.session.later
                if now or (later and later.running) or app.work.jobs(): quiet = None
                elif quiet is None: quiet = time.monotonic()
                elif time.monotonic() - quiet > 3: break
            done = round(time.monotonic() - t0)
            calls = [(c.name, c.arguments[:140]) for m in app.session.messages for c in m.tool_calls]
            finals = [m.content for m in app.session.messages if m.role == 'assistant' and not m.tool_calls]
            keys.send_text('\x04'); await asyncio.wait_for(run, 20)
        early = sum('passed so far' in m.content for m in app.session.messages if m.role == 'tool')
        left = subprocess.run([sys.executable, '-m', 'pytest', '-q', '--deselect', 'tests/test_render.py', 'tests'], cwd=ws, capture_output=True, text=True)
        print('CALLS', *calls, sep='\n  ')
        for f in finals: print('ANSWER', f[:900])
        print('SCREEN', ui.transcript.plain_text[-700:])
        print(f'RESULT {case} {arm} answers_at={answers} all_done={done} early={early} checks={sum(n == "final_check" for n, _ in calls)} '
              f'steps={len(app.session.messages)} good={left.returncode == 0} usage={app.session.usage.to_dict()}', flush=True)
asyncio.run(main())
