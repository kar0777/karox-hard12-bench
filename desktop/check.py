"""Scripted checks of the kanban and sales pages, only behaviour stated in the task texts.
Usage: python desktop/check.py kanban|sales PAGE  -> one JSON line. Written for data/prereg/desk4.md before any page was opened."""
import csv, json, re, sys
from collections import defaultdict
from pathlib import Path
from playwright.sync_api import sync_playwright
task, page_file = sys.argv[1], Path(sys.argv[2]).resolve()
res, errors, notes = {}, [], {}
T = lambda n: f'[data-testid="{n}"]'

def check(name):
    def deco(f):
        try: res[name] = bool(f())
        except Exception as e: res[name] = False; notes[name] = str(e).splitlines()[0][:160]
        return f
    return deco

def money(s):
    s = re.sub(r"[^\d.,\-−–]", "", s.replace("−", "-")); neg = s[:1] in "-–"; s = s.strip("-–.,")
    if re.search(r"[.,]\d{2}$", s): s = re.sub(r"[.,]", "", s[:-3]) + "." + s[-2:]
    else: s = re.sub(r"[.,]", "", s)
    return -float(s) if neg else float(s)

def fresh(b, **kw):
    c = b.new_context(viewport={"width": 1280, "height": 800}, accept_downloads=True, **kw); c.set_default_timeout(4000)
    p = c.new_page(); p.on("pageerror", lambda e: errors.append(str(e)[:200])); p.on("dialog", lambda d: d.accept())
    p.goto(page_file.as_uri()); p.wait_for_timeout(500); return p

def no_sideways(p):
    p.set_viewport_size({"width": 375, "height": 800}); p.wait_for_timeout(400)
    ok = p.evaluate("document.documentElement.scrollWidth <= innerWidth + 1"); p.set_viewport_size({"width": 1280, "height": 800}); p.wait_for_timeout(200); return ok

def kanban(b):
    p = fresh(b); COLS = ("todo", "doing", "done")
    cards = lambda c: p.locator(T("column-" + c)).locator(T("card"))
    titles = lambda c: [x.strip() for x in cards(c).locator(T("card-title")).all_inner_texts()]
    state = lambda: [titles(c) for c in COLS]
    count = lambda c: p.locator(T("column-" + c)).locator(T("count")).first.inner_text().strip()
    def add(title, **f):
        p.locator(T("add-card")).first.click(); p.locator(T("field-title")).fill(title)
        for k, v in f.items(): (p.locator(T("field-" + k)).select_option if k == "priority" else p.locator(T("field-" + k)).fill)(v)
        p.locator(T("save-card")).click(); p.wait_for_timeout(350)
    where = lambda t: next((c for c in COLS if t in titles(c)), None)
    card = lambda t: p.locator(T("card")).filter(has=p.locator(T("card-title"), has_text=t)).first
    @check("six example cards, spread")
    def _(): s = state(); return sum(map(len, s)) == 6 and sum(bool(x) for x in s) >= 2
    @check("counts match")
    def _(): return all(re.search(r"\d+", count(c)).group() == str(cards(c).count()) for c in COLS)
    @check("add a card")
    def _(): add("Alpha one", description="zebra text", priority="high", tags="red, blue"); return where("Alpha one")
    @check("empty title refused")
    def _():
        n = p.locator(T("card")).count(); p.locator(T("add-card")).first.click(); p.locator(T("field-title")).fill("   ")
        if p.locator(T("save-card")).is_enabled(): p.locator(T("save-card")).click()
        p.wait_for_timeout(300); return p.locator(T("card")).count() == n
    @check("Escape closes, focus returns")
    def _():
        p.keyboard.press("Escape"); p.wait_for_timeout(400)
        a = p.locator(T("add-card")).first; a.click(); p.wait_for_timeout(200); p.keyboard.press("Escape"); p.wait_for_timeout(400)
        return not p.locator(T("field-title")).is_visible() and a.evaluate("e => e === document.activeElement || e.contains(document.activeElement)")
    @check("focus stays in the dialog")
    def _():
        p.locator(T("add-card")).first.click(); p.wait_for_timeout(200); ok = True
        for _ in range(16):
            p.keyboard.press("Tab")
            ok &= p.evaluate("""() => { const a = document.activeElement; if (a === document.body) return true;
              const t = document.querySelector('[data-testid=field-title]'); const d = t.closest('dialog,[role=dialog],[aria-modal]') || t.closest('form'); return d.contains(a) }""")
        p.keyboard.press("Escape"); p.wait_for_timeout(300); return ok
    @check("edit a card")
    def _():
        card("Alpha one").click(); p.locator(T("field-title")).fill("Alpha two"); p.locator(T("save-card")).click(); p.wait_for_timeout(300)
        return where("Alpha two") and not where("Alpha one")
    @check("undo and redo with buttons")
    def _():
        p.locator(T("undo")).click(); p.wait_for_timeout(300); a = where("Alpha one"); p.locator(T("redo")).click(); p.wait_for_timeout(300); return a and where("Alpha two")
    @check("undo and redo with keys")
    def _():
        p.keyboard.press("Control+z"); p.wait_for_timeout(300); a = where("Alpha one"); p.keyboard.press("Control+Shift+Z"); p.wait_for_timeout(300); return a and where("Alpha two")
    @check("move with the keyboard")
    def _():
        a = where("Alpha two"); card("Alpha two").focus(); p.keyboard.press("Control+ArrowRight"); p.wait_for_timeout(400); m = where("Alpha two")
        return COLS.index(m) == min(COLS.index(a) + 1, 2)
    @check("keyboard move twice keeps focus")
    def _(): p.keyboard.press("Control+ArrowRight"); p.wait_for_timeout(400); return where("Alpha two") == "done"
    @check("drag to an exact place")
    def _():
        while cards("todo").count() < 3: add(f"Filler {cards('todo').count()}")
        if where("Alpha two") == "todo": return False
        s, d = card("Alpha two").bounding_box(), cards("todo").nth(1).bounding_box()
        p.mouse.move(s["x"] + s["width"] / 2, s["y"] + 12); p.mouse.down(); p.mouse.move(s["x"] + s["width"] / 2 - 20, s["y"] + 16, steps=4)
        p.mouse.move(d["x"] + d["width"] / 2, d["y"] + 4, steps=12); p.wait_for_timeout(150); p.mouse.move(d["x"] + d["width"] / 2, d["y"] + 3); p.wait_for_timeout(150)
        p.mouse.up(); p.wait_for_timeout(500); return titles("todo").index("Alpha two") == 1
    @check("undo a move")
    def _(): p.locator(T("undo")).click(); p.wait_for_timeout(400); a = where("Alpha two"); p.locator(T("redo")).click(); p.wait_for_timeout(400); return a and a != "todo" and where("Alpha two") == "todo"
    shown = lambda: [t for c in COLS for t in [x.locator(T("card-title")).inner_text().strip() for x in cards(c).all() if x.is_visible()]]
    @check("search in description and tags")
    def _():
        p.locator(T("search")).fill("ZEBRA"); p.wait_for_timeout(600); a = shown(); p.locator(T("search")).fill("blue"); p.wait_for_timeout(600); return a == ["Alpha two"] and "Alpha two" in shown()
    @check("search and priority together, counts '1 of N'")
    def _():
        p.locator(T("search")).fill("zebra"); p.locator(T("filter-priority")).select_option("low"); p.wait_for_timeout(600); a = shown()
        p.locator(T("filter-priority")).select_option("high"); p.wait_for_timeout(600); return a == [] and shown() == ["Alpha two"] and re.search(r"1\s*of\s*\d+", count(where("Alpha two")))
    @check("delete and undo")
    def _():
        p.locator(T("search")).fill(""); p.locator(T("filter-priority")).select_option("all"); p.wait_for_timeout(600); n = p.locator(T("card")).count()
        card("Alpha two").click(); p.locator(T("delete-card")).click(); p.wait_for_timeout(500); a = where("Alpha two"); p.locator(T("undo")).click(); p.wait_for_timeout(400)
        return a is None and where("Alpha two") and p.locator(T("card")).count() == n
    @check("typed text is not run as HTML")
    def _():
        x = "<img src=x onerror=window.__hit=1><b>b</b>"; add(x, description=x, tags=x); p.wait_for_timeout(300); return where(x) and not p.evaluate("window.__hit")
    @check("kept after a reload")
    def _(): a = state(); p.reload(); p.wait_for_timeout(600); return a == state() and sum(map(len, a)) > 6
    @check("theme button, remembered")
    def _():
        bg = lambda: p.evaluate("getComputedStyle(document.body).backgroundColor + getComputedStyle(document.documentElement).backgroundColor + getComputedStyle(document.body).backgroundImage")
        a = bg(); p.locator(T("theme")).first.click(); p.wait_for_timeout(700); c = bg(); p.reload(); p.wait_for_timeout(700); return a != c and bg() == c
    @check("no sideways scroll at 375 px, long word")
    def _(): add("W" * 110); return no_sideways(p)
    @check("follows the system theme at first")
    def _():
        q = fresh(b, color_scheme="dark"); d = q.evaluate("[document.body, document.documentElement].map(e => getComputedStyle(e).color + getComputedStyle(e).backgroundColor).join()")
        r = fresh(b, color_scheme="light"); return d != r.evaluate("[document.body, document.documentElement].map(e => getComputedStyle(e).color + getComputedStyle(e).backgroundColor).join()")

def expected(lo="", hi="9", region=None, category=None):
    rows = list(dict.fromkeys(tuple(r.values()) for r in csv.DictReader((Path(__file__).parent / "tasks/sales/sales.csv").open(encoding="utf-8", newline=""))))
    rev, units, orders, prod = 0.0, 0, set(), defaultdict(lambda: [0, 0.0])
    for o, d, r, name, cat, q, pr, dis, st in rows:
        if st == "cancelled" or not lo <= d <= hi or region and r.strip().lower() != region or category and cat != category: continue
        a = int(q) * float(pr) * (1 - float(dis))
        if st == "completed": rev += a; units += int(q); orders.add(o); prod[name][0] += int(q); prod[name][1] += a
        else: rev -= a; prod[name][1] -= a
    return dict(revenue=rev, units=units, orders=len(orders), aov=rev / len(orders) if orders else 0, prod=sorted(((v[1], k, v[0]) for k, v in prod.items()), reverse=True))

def sales(b):
    p = fresh(b); num = lambda n: money(p.locator(T("kpi-" + n)).first.inner_text())
    def same(e, names=("revenue", "orders", "units", "aov")):
        got = {n: num(n) for n in names}; bad = {n: (got[n], round(e[n], 2)) for n in names if abs(got[n] - e[n]) > (0.06 if n in ("revenue", "aov") else 0)}
        if bad: raise AssertionError(f"got, expected: {bad}")
        return True
    def pick(n, word):
        s = p.locator(T("filter-" + n)); i = next(i for i, t in enumerate(s.locator("option").all_inner_texts()) if t.strip().lower() == word); s.select_option(index=i); p.wait_for_timeout(500)
    def date(n, v): p.locator(T("filter-" + n)).fill(v); p.locator(T("filter-" + n)).press("Tab"); p.wait_for_timeout(500)
    reset = lambda: (p.locator(T("reset")).click(), p.wait_for_timeout(500))
    body = lambda: [[c.strip() for c in r.locator("th,td").all_inner_texts()] for r in p.locator(T("top-table") + " tbody tr").all()]
    full = expected()
    for n in ("revenue", "orders", "units", "aov"): check("all data: " + n)(lambda: same(full, (n,)))
    @check("four regions in the filter")
    def _(): return [t.strip().lower() for t in p.locator(T("filter-region") + " option").all_inner_texts()][1:].__len__() == 4
    @check("table: top 10 in order")
    def _(): t = body(); return len(t) == 10 and all(e[1] in " ".join(r) for r, e in zip(t, full["prod"]))
    @check("table: revenue of the first row")
    def _(): return any(abs(money(c) - full["prod"][0][0]) < 0.06 for c in body()[0] if re.search(r"\d[.,]\d\d\D*$", c) and "%" not in c)
    @check("table sorts by a click on a header")
    def _():
        a = body(); h = p.locator(T("top-table") + " thead th").filter(has_text=re.compile("product", re.I)).first; (h.locator("button") if h.locator("button").count() else h).first.click(); p.wait_for_timeout(400)
        n = [" ".join(r) for r in body()]; k = [next(e[1] for e in full["prod"] if e[1] in x) for x in n]; return a != body() and k in (sorted(k, key=str.lower), sorted(k, key=str.lower, reverse=True))
    @check("region filter")
    def _(): pick("region", "north"); return same(expected(region="north"))
    @check("region and category together")
    def _(): pick("category", "decor"); return same(expected(region="north", category="Decor"))
    @check("reload keeps the view")
    def _(): p.reload(); p.wait_for_timeout(700); return same(expected(region="north", category="Decor"))
    @check("reset")
    def _(): reset(); return same(full)
    @check("date filter, both days included")
    def _(): date("from", "2026-02-03"); date("to", "2026-03-17"); return same(expected("2026-02-03", "2026-03-17"))
    @check("empty message")
    def _(): e = p.locator(T("empty")).first; a = e.is_visible(); date("to", "2031-01-31"); date("from", "2031-01-01"); return not a and e.is_visible()
    @check("export downloads a CSV")
    def _():
        p.reload(); p.wait_for_timeout(400); reset()
        with p.expect_download() as d: p.locator(T("export")).click()
        t = Path(d.value.path()).read_text(encoding="utf-8-sig"); r = list(csv.reader(t.splitlines(), delimiter=";" if t.count(";") > t.count(",") else ",")); return len(r) >= 11 and any("Bookshelf, tall" in x or "Plant Pot, large" in x or "Oak Desk" in x for x in r)
    @check("charts are drawn")
    def _(): return all(p.locator(T(c)).evaluate("e => (e.matches('svg,canvas') || e.querySelector('svg,canvas') || e.children.length > 3) && e.getBoundingClientRect().height > 80") for c in ("chart-month", "chart-category"))
    @check("no sideways scroll at 375 px")
    def _(): return no_sideways(p)
    @check("dark by system setting")
    def _():
        bg = "[document.body, document.documentElement].map(e => getComputedStyle(e).backgroundColor + getComputedStyle(e).color).join()"; return fresh(b, color_scheme="dark").evaluate(bg) != fresh(b, color_scheme="light").evaluate(bg)

with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome"); {"kanban": kanban, "sales": sales}[task](b); b.close()
print(json.dumps(dict(passed=sum(res.values()), of=len(res), failed=[k for k, v in res.items() if not v], notes=notes, page_errors=sorted(set(errors))[:5]), ensure_ascii=False))
