"""The same question without KaroX: plain Playwright, the same Chrome."""
import asyncio, collections, functools, http.server, os, pathlib, sys, tempfile, threading, time
from playwright.async_api import async_playwright

PAGE = """<!doctype html><meta charset=utf-8><label>Name <input id=name></label> <button id=add>Add</button><ul id=list></ul>
<script>
const $ = id => document.getElementById(id);
let items = JSON.parse(localStorage.items || '[]');
function draw() { $('list').innerHTML = items.map(i => `<li>${i}</li>`).join(''); localStorage.items = JSON.stringify(items); }
$('add').onclick = () => { items.push($('name').value); $('name').value = ''; draw(); };
draw();
</script>"""
folder = pathlib.Path(tempfile.mkdtemp()); (folder / "index.html").write_text(PAGE)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(folder)))
threading.Thread(target=server.serve_forever, daemon=True).start()
FILE, HTTP = (folder / "index.html").as_uri(), f"http://127.0.0.1:{server.server_port}/index.html"
KINDS = {  # address, pause before (ms), how it opens the page again
    "file reload now": (FILE, 0, "reload"), "file reload 100": (FILE, 100, "reload"), "file reload 400": (FILE, 400, "reload"),
    "http reload 100": (HTTP, 100, "reload"), "http reload 400": (HTTP, 400, "reload"),
    "file goto 100": (FILE, 100, "goto"), "file blank 100": (FILE, 100, "blank"), "file reload 1500": (FILE, 1500, "reload"),
}
READ = "() => localStorage.items"


async def one(browser, kind, tally, said):
    url, pause, how = KINDS[kind]
    ctx = await browser.new_context(); page = await ctx.new_page()
    try:
        await page.goto(url)
        for name in ("milk", "bread"):
            await page.fill("#name", name); await page.click("#add")
        before = await page.evaluate(READ)
        await page.wait_for_timeout(pause)
        if how == "blank": await page.goto("about:blank")
        await (page.reload() if how == "reload" else page.goto(url))
        now = await page.evaluate(READ)
        tally[kind, "runs"] += 1
        if now != before:
            tally[kind, "lost"] += 1
            await page.reload(); again = await page.evaluate(READ)
            if len(said) < 8: said.append((kind, before, now, "after a second reload", again))
    finally:
        await ctx.close()


async def main():
    tally, said = collections.Counter(), []
    async with async_playwright() as p:
        browser = await p.chromium.launch(channel="chrome", headless=True)
        print("chrome", browser.version)
        end = time.time() + float(sys.argv[1])
        async def work(k):
            n = k
            while time.time() < end:
                await one(browser, list(KINDS)[n % len(KINDS)], tally, said); n += 1
        await asyncio.gather(*(work(k) for k in range(int(sys.argv[2]))))
        await browser.close()
    for kind in KINDS: print(f"{kind:18} lost {tally[kind, 'lost']:3} of {tally[kind, 'runs']}")
    for line in said: print(line)


asyncio.run(main())
