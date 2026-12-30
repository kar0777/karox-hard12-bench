"""ui.py SEED N: the full-screen chat under random keys, pastes, mouse and window sizes. No model, no network.
After each round the chat must still take a message and paint it; no error may reach the event loop."""
import asyncio, os, random, sys, tempfile, time, traceback
from pathlib import Path
tmp = Path(tempfile.mkdtemp(prefix="ui")); clip = tmp / "clip"; clip.mkdir(); (clip / "text").write_text("буфер\nline 2\n" * 3, encoding="utf-8")
os.environ.update(KAROX_HOME=str(tmp / "h"), KAROX_MODEL_CATALOG="0", KAROX_SKILLS="0", KAROX_HOOKS="0", KAROX_BROWSER="0", KAROX_DESKTOP="0", KAROX_FAKE_CLIPBOARD=str(clip))
from karox6 import clipboard
assert clipboard._fake_dir() is not None
from prompt_toolkit.data_structures import Size, Point
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput
from prompt_toolkit.mouse_events import MouseButton, MouseEvent, MouseEventType
from karox6.core.messages import Usage
from karox6.core.session import SessionConfig
from karox6.providers.scripted import ScriptedProvider, Turn
from karox6.tui import ChatApp
from karox6.tui_app import FullScreenTui
class Out(DummyOutput):
    size = Size(rows=24, columns=100)
    def get_size(self): return self.size
KEYS = {"left": "\x1b[D", "right": "\x1b[C", "up": "\x1b[A", "down": "\x1b[B", "home": "\x1b[H", "end": "\x1b[F", "pgup": "\x1b[5~", "pgdn": "\x1b[6~", "c-home": "\x1b[1;5H", "c-end": "\x1b[1;5F", "bs": "\x7f", "del": "\x1b[3~",
        "c-w": "\x17", "c-u": "\x15", "c-k": "\x0b", "c-y": "\x19", "c-a": "\x01", "c-e": "\x05", "c-r": "\x12", "c-l": "\x0c", "c-o": "\x0f", "c-v": "\x16", "tab": "\t", "s-tab": "\x1b[Z", "c-j": "\n", "a-enter": "\x1b\r", "a-v": "\x1bv", "a-b": "\x1bb", "c-_": "\x1f", "c-t": "\x14", "c-x": "\x18", "c-g": "\x07", "f5": "\x1b[15~", "c-s": "\x13", "c-c": "\x03", "enter": "\r", "enter2": "\r"}
WORDS = ["hello ", "привет ", "漢字かな", "👩‍👩‍👧 ", "e\u0301", "\u200b", "a" * 150, "@src", "@", "\\", "`x`", "**b**", "\x7f", "  ", "ﷺ", "\U0001F1FA\U0001F1E6", "{", "\u202e"]
TEXTS = ["ok", "# T\n\n- a\n- b\n\n```py\nprint(1)\n```\n", "| a | b |\n|---|---|\n| 漢字 | " + "x" * 200 + " |\n", "длинный текст " * 60, "👩‍👩‍👧" * 50, "a\tb\r\nc", "\x1b[31mred\x1b[0m \x1b]0;t\x07"]
CMDS = ["/help", "/undo", "/redo", "/compact", "/new", "/cost", "/status", "/context", "/nonsense", "/"]
async def game(seed, steps, log):
    r = random.Random(seed); out = Out(); errors = []
    loop = asyncio.get_running_loop(); loop.set_exception_handler(lambda l, c: errors.append(str(c.get("message")) + " " + "".join(traceback.format_exception(c["exception"]))[-900:] if c.get("exception") else str(c)[:500]))
    ws = tmp / f"ws{seed}"; (ws / "src").mkdir(parents=True); (ws / "src" / "a.py").write_text("x=1\n" * 50)
    turns = [Turn(calls=[("read", {"file_path": "src/a.py"})]) if r.random() < .3 else Turn(text=r.choice(TEXTS), usage=Usage(input_tokens=r.randint(0, 90000), output_tokens=9)) for _ in range(4000)]
    with create_pipe_input() as keys:
        ui = FullScreenTui(workspace=ws, home=tmp / f"h{seed}", input=keys, output=out, complete_in_thread=False)
        app = ChatApp(config=SessionConfig(model="m", workspace=ws, home=tmp / f"h{seed}", stream_deltas=True), provider=ScriptedProvider(turns), read_line=ui.read_line, read_answer=ui.read_answer, read_secret=ui.read_secret, write=ui.write, display_factory=ui.turn_display, color=True)
        ui.attach_app(app)
        async with ui:
            run = asyncio.create_task(app.run()); await asyncio.sleep(.05)
            for i in range(steps):
                k = r.random()
                if k < .35: act = ("key", r.choice(list(KEYS)))
                elif k < .6: act = ("type", r.choice(WORDS))
                elif k < .68: act = ("paste", r.choice(TEXTS + ["", "x\n" * 400, "/new", "!x"]))
                elif k < .78: act = ("size", r.choice([(1, 1), (2, 5), (3, 20), (5, 8), (10, 3), (24, 80), (50, 200), (8, 40), (r.randint(1, 60), r.randint(1, 250))]))
                elif k < .86: act = ("mouse", (r.choice([0, 0, 32, 64, 65, 2]), r.randint(1, 120), r.randint(1, 50), r.choice("Mm")))
                elif k < .92: act = ("cmd", r.choice(CMDS))
                elif k < .96: act = ("write", r.choice(TEXTS))
                else: act = ("burst", r.randint(2, 6))
                log.append(act); kind, v = act
                if kind == "key": keys.send_text(KEYS[v])
                elif kind == "type": keys.send_text(v)
                elif kind == "paste": keys.send_text("\x1b[200~" + v + "\x1b[201~")
                elif kind == "size": out.size = Size(rows=v[0], columns=v[1]); ui.app._on_resize()
                elif kind == "mouse": keys.send_text(f"\x1b[<{v[0]};{v[1]};{v[2]}{v[3]}")
                elif kind == "cmd": keys.send_text("\x03\x03"[:1]); await asyncio.sleep(0); keys.send_text(v + "\r")
                elif kind == "write": ui.write(v)
                else:
                    for _ in range(v): keys.send_text(r.choice(WORDS) + r.choice(["\r", "\x1b", "\x0f", ""]))
                await asyncio.sleep(r.choice([0, 0, .001, .01]))
                if errors: return f"error after {i} steps: {errors[0]}"
                if run.done(): 
                    if run.exception(): return f"the chat ended after {i}: " + "".join(traceback.format_exception(run.exception()))[-1200:]
                    left.append(i); return None  # two Ctrl+C at an empty prompt leave the chat: as designed
            out.size = Size(rows=30, columns=100); ui.app._on_resize()
            for _ in range(200):  # settle: close what is open
                if ui.mode == "prompt" and not ui._turn_active: break
                keys.send_text("\x1b"); await asyncio.sleep(.02)
            keys.send_text("\x07"); await asyncio.sleep(.1)  # an open Ctrl+R search takes the first Enter for itself
            await asyncio.sleep(.3)
            if ui.input_buffer.text: keys.send_text("\x03")
            await asyncio.sleep(.6); 
            if run.done(): return None
            for ch in "still-alive\r":  # by hand: text that comes at once is taken for a paste, and its Enter for a new line
                keys.send_text(ch); await asyncio.sleep(.02)
            t = time.time()
            while time.time() - t < 6:
                if "still-alive" in ui.transcript.plain_text: break
                await asyncio.sleep(.02)
            else: return f"does not take a message any more: mode {ui.mode} turn {ui._turn_active} buffer {ui.input_buffer.text[:60]!r} queued {len(ui._queued_inputs)}"
            if errors: return "error at the end: " + errors[0]
            run.cancel()
    return None
left = []; seed, n = int(sys.argv[1]), int(sys.argv[2]); bad = 0; t0 = time.time()
for s in range(seed, seed + n):
    log = []
    try: said = asyncio.run(asyncio.wait_for(game(s, 120, log), 60))
    except BaseException as e: said = "raised " + "".join(traceback.format_exception(e))[-1500:]
    if said: bad += 1; print("SEED", s, said, "\n   last:", str(log[-6:])[-400:], flush=True)
    if bad > 5: break
print("games", s - seed + 1, "bad", bad, "left by keys", len(left), "after steps", left, round(time.time() - t0), "s")
