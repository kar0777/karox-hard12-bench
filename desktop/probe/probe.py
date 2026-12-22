"""How long KaroX's own page_screenshot needs for a glass scene here, and what it shows. python probe.py OUT"""
import asyncio, base64, sys, time, os
from pathlib import Path
from types import SimpleNamespace
from karox6.tools.browser import PageScreenshotTool, find_browser
here = Path(__file__).resolve().parent; out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
async def main():
    b = find_browser(); print("browser", b, "cpus", os.cpu_count())
    ctx = SimpleNamespace(resolve=lambda p: here / p, workspace=here, cwd=here)
    for i, (page, w) in enumerate((("glass.html", 1000), ("glass.html", 3000), ("frames.html", 2500))):
        t = time.time(); r = await PageScreenshotTool(b).run({"target": page, "wait_ms": w}, ctx)
        print("wait_ms", w, "took", round(time.time() - t, 1), "ERROR" if r.is_error else "ok", r.content[:600].replace("\n", " | "), flush=True)
        png = (r.meta or {}).get("image_png")
        if png: (out / f"shot{i}.png").write_bytes(png if isinstance(png, bytes) else base64.b64decode(png))
asyncio.run(main())
