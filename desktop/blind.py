"""Blind picture sheets (data/prereg/desk4.md, desk5.md, desk7.md, desk9.md). Usage: python desktop/blind.py ARTIFACTS OUT TASK
ARTIFACTS holds desktop-<task>.<arm>-<n>/result.html. Writes OUT/<task>/<letter>.png (one sheet per page), <letter>.json (errors, fps) and, apart from
them, OUT/key-<task>.json, which stays closed until every score is written down."""
import json, random, sys
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
src, out, task = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
pages = sorted(src.glob(f"desktop-{task}.*")); random.SystemRandom().shuffle(pages)
(out / task).mkdir(parents=True, exist_ok=True)
(out / f"key-{task}.json").write_text(json.dumps({chr(65 + i): p.name for i, p in enumerate(pages)}))
SCENES = ("lighthouse", "clockwork", "tram")
MOUSE_SCENES = ("snowglobe", "carousel")  # the task text names no window.app: the camera is moved like a visitor does it
CAM = """([k, turn, up]) => { const {camera: c, controls: o} = window.app; const w = window; w.__p ??= c.position.clone(); w.__t ??= o.target.clone();
 const v = w.__p.clone().sub(w.__t), s = Math.sin(turn), q = Math.cos(turn); o.minDistance = 0; const d = v.length() * k;
 const x = v.x * q + v.z * s, z = -v.x * s + v.z * q; v.set(x, v.y * up, z).setLength(d); c.position.copy(w.__t).add(v); o.update() }"""
FPS = "new Promise(r => { let n = 0, t = performance.now(); (function f() { n++; const d = performance.now() - t; d > 2000 ? r(Math.round(n / d * 1000)) : requestAnimationFrame(f) })() })"

def shoot(b, page, letter):
    log, shots = [], []
    def new(w=1280, h=800, **kw):
        p = b.new_context(viewport={"width": w, "height": h}, **kw).new_page(); p.set_default_timeout(8000)
        p.on("pageerror", lambda e: log.append("page: " + str(e)[:200])); p.on("console", lambda m: m.type == "error" and log.append("console: " + m.text[:200]))
        p.goto(page.as_uri(), wait_until="load"); p.wait_for_timeout(4000 if task in SCENES + MOUSE_SCENES else 900); return p
    def snap(p, name, full=False):
        f = out / task / f"_{letter}_{name}.png"
        try: p.screenshot(path=str(f), full_page=full, timeout=30000); shots.append(f)
        except Exception as e: log.append(f"shot {name}: {str(e)[:120]}")
    def safely(name, f):
        try: f()
        except Exception as e: log.append(f"step {name}: {str(e).splitlines()[0][:140]}")
    fps = None
    if task in MOUSE_SCENES:
        p = new(); snap(p, "start"); fps = p.evaluate(FPS)
        def look(dx, dy, wheel):
            p.mouse.move(1180, 700)
            if dx or dy: p.mouse.down(); p.mouse.move(1180 + dx, 700 + dy, steps=12); p.mouse.up()
            p.mouse.move(640, 400); [(p.mouse.wheel(0, wheel), p.wait_for_timeout(60)) for _ in range(12) if wheel]; p.wait_for_timeout(1500)
        for name, a in (("close", (0, 0, -240)), ("side", (-420, 0, 0)), ("wide back", (-420, -60, 240))):
            safely(name, lambda: look(*a)); snap(p, name)
        if task == "snowglobe": p = new(); safely("shake", lambda: p.locator('[data-testid="shake"]').first.click()); p.wait_for_timeout(1500); snap(p, "shaken")
        else:
            p = new(); safely("ride", lambda: p.locator('[data-testid="ride"]').first.click()); p.wait_for_timeout(5000); snap(p, "after the button")
            safely("night", lambda: p.locator('[data-testid="time-of-day"]').first.evaluate("e => { Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(e, e.max); for (const t of ['input', 'change']) e.dispatchEvent(new Event(t, {bubbles: true})) }")); p.wait_for_timeout(2500); snap(p, "night")
            safely("night close", lambda: look(0, 0, -240)); snap(p, "night close")
        p = new(w=375, h=800); snap(p, "phone")
    elif task in SCENES:
        p = new(); snap(p, "start"); fps = p.evaluate(FPS)
        for name, a in (("near", [0.5, 0, 1]), ("close", [0.28, 0.5, 1]), ("side", [0.8, 1.6, 0.7]), ("back", [0.9, 3.1, 1.3])):
            safely(name, lambda: p.evaluate(CAM, a)); p.wait_for_timeout(900); snap(p, name)
        safely("home", lambda: p.evaluate(CAM, [0.75, 0, 1]))
        if task != "clockwork": safely("first button", lambda: p.locator("button").first.click())
        else: safely("explode", lambda: p.locator("input[type=range]").last.evaluate("e => { e.value = e.max; for (const t of ['input', 'change']) e.dispatchEvent(new Event(t, {bubbles: true})) }"))
        p.wait_for_timeout(4000); snap(p, "state2")
    else:
        for name, kw in (("light", dict(color_scheme="light")), ("dark", dict(color_scheme="dark")), ("phone", dict(w=375, h=800, color_scheme="light"))):
            p = new(**kw); snap(p, name, full=task in ("sales", "bikes") or task in ("invoice", "seats", "sequencer") and name != "phone")
        p = new(color_scheme="light")
        if task == "kanban": safely("dialog", lambda: p.locator('[data-testid="card"]').first.click())
        elif task == "sheet": safely("range", lambda: (p.locator('[data-testid="cell-A2"]').click(), [p.keyboard.press(k) for k in ("ArrowRight", *["Shift+ArrowDown"] * 3)]))
        elif task == "golf": safely("aim", lambda: (lambda q: (p.mouse.move(q["x"], q["y"]), p.mouse.down(), p.mouse.move(q["x"] - 50, q["y"] - 30, steps=5)))(p.evaluate("({x: game.ball.x, y: game.ball.y})")))
        elif task == "bikes": safely("empty form", lambda: p.locator("form").last.locator("button[type=submit], button:not([type]), input[type=submit]").last.click())
        elif task == "gantt": safely("panel", lambda: p.locator('[data-testid="task-bar"]').nth(1).click())
        elif task == "invoice": safely("edited", lambda: (p.locator('[data-testid="discount"]').fill("10"), p.locator('[data-testid="line-qty"]').first.fill("abc"), p.keyboard.press("Tab")))
        elif task == "solitaire": safely("play", lambda: (lambda q: [(p.mouse.click(q["x"] + 15, q["y"] + 15), p.wait_for_timeout(450)) for _ in range(3)])(p.locator('[data-pile="stock"]:not([data-card])').first.bounding_box()))
        elif task == "calendar": safely("panel", lambda: p.locator('[data-testid="event"]').nth(2).click())
        elif task == "seats": safely("chosen", lambda: (p.locator('[data-testid="best-count"]').fill("6"), p.locator('[data-testid="best-seats"]').click(), p.locator('[data-testid="ticket-kind"]').first.select_option("child")))
        elif task == "sequencer": safely("playing", lambda: (p.locator('[data-testid="solo"]').nth(1).click(), p.locator('[data-testid="play"]').first.click(), p.wait_for_timeout(700), p.locator('[data-testid="pattern-b"]').first.click()))
        else: safely("filter", lambda: p.locator('[data-testid="filter-category"]').select_option(index=2)); safely("hover", lambda: p.locator('[data-testid="chart-month"]').hover())
        p.wait_for_timeout(600); snap(p, "state2")
    W, H = 900, 563; sheet = Image.new("RGB", (W * 2, H * ((len(shots) + 1) // 2)), "#808080")
    for i, f in enumerate(shots):
        im = Image.open(f).convert("RGB"); im.thumbnail((W - 6, H - 6)); sheet.paste(im, (i % 2 * W + 3, i // 2 * H + 3))
    sheet.save(out / task / f"{letter}.png")
    (out / task / f"{letter}.json").write_text(json.dumps(dict(fps=fps, log=sorted(set(log))[:12]), indent=1))

with sync_playwright() as pw:
    for i, d in enumerate(pages):
        letter = chr(65 + i); page = d / "result.html"
        if not page.is_file(): (out / task / f"{letter}.json").write_text('{"no page": true}'); print(letter, "no page"); continue
        b = pw.chromium.launch(channel="chrome", args=["--use-angle=d3d11", "--ignore-gpu-blocklist"])
        try: shoot(b, page.resolve(), letter); print(letter, "ok", flush=True)
        except Exception as e: print(letter, "failed", str(e)[:200], flush=True)
        b.close()
