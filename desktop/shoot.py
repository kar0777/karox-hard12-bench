"""Pictures and errors of the page, drawn by the installed Chrome. Usage: python desktop/shoot.py PAGE OUT_DIR"""
import json, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
page_file, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
rep = {"console_errors": [], "page_errors": [], "failed_requests": []}
with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome", args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    p = b.new_page(viewport={"width": 1280, "height": 720}); p.set_default_timeout(180_000)
    p.on("console", lambda m: m.type == "error" and rep["console_errors"].append(m.text[:500]))
    p.on("pageerror", lambda e: rep["page_errors"].append(str(e)[:500]))
    p.on("requestfailed", lambda r: rep["failed_requests"].append(f"{r.url} {r.failure}"))
    p.goto(page_file.as_uri(), wait_until="load")
    for s in (2, 10, 20):
        p.wait_for_timeout(8000 if s > 2 else 2000); p.screenshot(path=str(out / f"t{s:02d}.png"))
    p.mouse.move(640, 360); p.mouse.down(); p.mouse.move(920, 300, steps=8); p.mouse.up(); p.wait_for_timeout(5000); p.screenshot(path=str(out / "orbit.png"))
    for _ in range(5): p.mouse.wheel(0, -300); p.wait_for_timeout(300)
    p.wait_for_timeout(5000); p.screenshot(path=str(out / "zoom.png"))
    rep["canvas"] = p.evaluate("document.querySelectorAll('canvas').length"); b.close()
(out / "report.json").write_text(json.dumps(rep, indent=1)); print(json.dumps(rep, indent=1))
sys.exit(0)  # the pages are judged later, from the saved files
