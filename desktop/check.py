"""Scripted checks of the front-end pages, only behaviour stated in the task texts.
Usage: python desktop/check.py kanban|sales|sheet|golf|bikes PAGE  -> one JSON line. Written for data/prereg/desk4.md and desk5.md before any page was opened."""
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
    def _(): date("from", "2026-02-04"); date("to", "2026-03-18"); return same(expected("2026-02-04", "2026-03-18"))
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

def sheet(b):
    p = fresh(b); C = lambda a: p.locator(T("cell-" + a)); val = lambda a: C(a).inner_text().strip()
    num = lambda a: float(val(a).replace(",", "")); k = lambda *a: [(p.keyboard.press(x), p.wait_for_timeout(60)) for x in a]
    near = lambda a, v: abs(num(a) - v) < 0.006
    def put(a, s): C(a).click(); p.wait_for_timeout(60); p.keyboard.type(s); k("Enter"); p.wait_for_timeout(60)
    def many(**d): [put(a, s) for a, s in d.items()]
    raw = lambda a: (C(a).click(), p.wait_for_timeout(80), p.locator(T("formula-bar")).input_value())[2]
    @check("starts with an example that uses formulas")
    def _():
        ids = [f"{c}{r}" for r in range(1, 16) for c in "ABCDE"]; full = [a for a in ids if val(a)]; return len(full) >= 8 and any(raw(a).startswith("=") for a in full)
    @check("clear empties the sheet")
    def _(): p.locator(T("clear")).click(); p.wait_for_timeout(400); return not any(val(f"{c}{r}") for r in range(1, 16) for c in "ABCDE")
    @check("order of operations")
    def _(): many(A1="=2+3*4", A2="=-(2+3)*2", A3="=10-4-3", A4="=12/4/3"); return near("A1", 14) and near("A2", -10) and near("A3", 3) and near("A4", 1)
    @check("dependants change at once, along a chain")
    def _(): many(B1="5", B2="=B1*2", B3="=B2+b1"); a = near("B3", 15); put("B1", "7"); return a and near("B2", 14) and near("B3", 21)
    @check("range functions count only numbers")
    def _(): many(C1="1", C2="2", C3="text", C4="6", C6="=SUM(C1:C4)", C7="=average(C1:C5)", C8="=MIN(C1:C4)", C9="=MAX(C1:C4)", C10="=COUNT(C1:C5)"); return near("C6", 9) and near("C7", 3) and near("C8", 1) and near("C9", 6) and near("C10", 3)
    @check("IF with comparisons, nested")
    def _(): many(D1="=IF(C4>=6,1,2)", D2="=if(C1<>1,1,IF(C2<3,30,40))", D3="=IF(SUM(C1:C4)=9,C4*2,0)"); return near("D1", 1) and near("D2", 30) and near("D3", 12)
    @check("division by zero, also in a dependant")
    def _(): many(E1="0", E2="=1/E1", E3="=E2+1"); a = val("E2") == "#DIV/0!" and val("E3") == "#DIV/0!"; put("E1", "4"); return a and near("E2", 0.25) and near("E3", 1.25)
    @check("cycle found and gone again")
    def _(): many(F1="=F2+1", F2="=F1+1", F3="=F3"); a = [val(x) for x in ("F1", "F2", "F3")] == ["#CYCLE!"] * 3; put("F2", "3"); return a and near("F1", 4)
    @check("nonsense formulas show #ERROR!")
    def _(): many(G1="=2+", G2="=FOO(1)", G3="=(1+2"); return [val(x) for x in ("G1", "G2", "G3")] == ["#ERROR!"] * 3
    @check("Enter goes down, Tab goes right")
    def _():
        C("H1").click(); p.keyboard.type("11"); k("Enter"); p.keyboard.type("12"); k("Tab"); p.keyboard.type("13"); k("Enter"); return near("H1", 11) and near("H2", 12) and near("I2", 13)
    @check("Escape cancels an edit")
    def _(): C("H1").click(); p.keyboard.type("99"); k("Escape"); return near("H1", 11)
    @check("F2 edits, typing replaces")
    def _(): C("H1").click(); k("F2", "End"); p.keyboard.type("5"); k("Enter"); a = near("H1", 115); put("H1", "11"); return a and near("H1", 11)
    @check("arrow keys move, Delete empties")
    def _(): C("H1").click(); k("ArrowRight", "ArrowDown", "Delete"); return val("I2") == "" and near("H1", 11) and near("H2", 12)
    @check("formula bar shows and edits")
    def _():
        a = raw("C6").replace(" ", "").upper() == "=SUM(C1:C4)"; C("H1").click(); f = p.locator(T("formula-bar")); f.click(); f.fill("=5*5"); k("Enter"); p.wait_for_timeout(150); return a and near("H1", 25)
    @check("copy moves references, $ stays")
    def _():
        many(A10="1", A11="2", B10="=A10*10", B12="=$A$10+A10"); C("B10").click(); k("Control+c", "ArrowDown", "Control+v"); p.wait_for_timeout(300)
        a = near("B11", 20); C("B12").click(); k("Control+c"); C("B13").click(); k("Control+v"); p.wait_for_timeout(300); return a and near("B13", 3)
    @check("undo and redo with keys and buttons")
    def _():
        put("J1", "1"); put("J1", "2"); k("Control+z"); a = near("J1", 1); k("Control+y"); c = near("J1", 2); p.locator(T("undo")).click(); p.wait_for_timeout(150); d = near("J1", 1)
        p.locator(T("redo")).click(); p.wait_for_timeout(150); return a and c and d and near("J1", 2)
    @check("line below shows sum, average, count")
    def _():
        many(J5="10", J6="20", J7="60"); C("J5").click(); k("Shift+ArrowDown", "Shift+ArrowDown"); p.wait_for_timeout(150)
        n = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", p.locator(T("status")).inner_text().replace(",", ""))]; return {90, 30, 3} <= set(n)
    @check("typed text is not run as HTML")
    def _(): x = "<img src=x onerror=window.__hit=1>"; put("J9", x); C("J9").click(); p.wait_for_timeout(300); return x in val("J9") and not p.evaluate("window.__hit")
    @check("numbers right, text left")
    def _(): al = lambda a: C(a).evaluate("e => { const f = x => getComputedStyle(x); const k = e.firstElementChild; return [f(e).textAlign, f(e).justifyContent, k ? f(k).textAlign : ''].join() }"); return re.search("right|end", al("J5")) and not re.search("right|flex-end", al("C3"))
    @check("kept after a reload")
    def _(): p.wait_for_timeout(500); p.reload(); p.wait_for_timeout(600); return near("C6", 9) and raw("C6").upper().startswith("=SUM") and near("B3", 21)
    @check("export downloads the shown values")
    def _():
        with p.expect_download() as d: p.locator(T("export")).click()
        t = Path(d.value.path()).read_text(encoding="utf-8-sig"); r = list(csv.reader(t.splitlines(), delimiter=";" if t.count(";") > t.count(",") else ",")); return float(r[5][2]) == 9 and "=SUM" not in t.upper()
    @check("no sideways scroll at 375 px")
    def _(): return no_sideways(p)

def golf(b):
    p = fresh(b); g = lambda: p.evaluate("(({ball: b, cup: c, moving, hole, strokes, total}) => ({bx: b.x, by: b.y, cx: c.x, cy: c.y, moving: !!moving, hole, strokes, total}))(window.game)")
    def rest(s=25):
        for _ in range(s * 10):
            if not g()["moving"]: return g()
            p.wait_for_timeout(100)
        raise AssertionError("still rolling")
    def hit(dx, dy, wait=True):  # the ball goes towards (dx, dy)
        s = rest(); room = [(s["bx"] - 6) / dx if dx > 0 else (1274 - s["bx"]) / -dx if dx else 9, (s["by"] - 6) / dy if dy > 0 else (794 - s["by"]) / -dy if dy else 9]
        f = max(0, min(1, *room)); dx, dy = dx * f, dy * f  # the drag ends inside the window
        p.mouse.move(s["bx"], s["by"]); p.mouse.down(); p.mouse.move(s["bx"] - dx / 2, s["by"] - dy / 2, steps=4); p.mouse.move(s["bx"] - dx, s["by"] - dy, steps=4); p.mouse.up(); p.wait_for_timeout(120); return s, rest() if wait else g()
    def restart(): p.locator(T("restart")).first.click(); p.wait_for_timeout(700); return rest()
    def aim(n, power): s = rest(); x, y = s["cx"] - s["bx"], s["cy"] - s["by"]; d = max(1, (x * x + y * y) ** .5); return hit(x / d * power, y / d * power, n)
    @check("starts on hole 1, ball at rest and in view")
    def _(): s = g(); return s["hole"] == 1 and s["strokes"] == 0 and not s["moving"] and 0 < s["bx"] < 1280 and 0 < s["by"] < 800 and 0 < s["cx"] < 1280 and 0 < s["cy"] < 800
    @check("a hit moves the ball against the drag and counts one stroke")
    def _():
        s = g(); x, y = s["cx"] - s["bx"], s["cy"] - s["by"]; a, z = aim(True, 40); return z["strokes"] == 1 and z["total"] == 1 and (z["bx"] - a["bx"]) * x + (z["by"] - a["by"]) * y > 0
    @check("a longer drag goes further")
    def _(): d = []; [(restart(), d.append((lambda a, z: ((z["bx"] - a["bx"]) ** 2 + (z["by"] - a["by"]) ** 2) ** .5)(*aim(True, w)))) for w in (15, 45)]; return d[1] > d[0] * 1.3
    @check("cannot be hit while it rolls")
    def _():
        restart(); aim(False, 90); s = g()
        if not s["moving"]: raise AssertionError("not rolling")
        p.mouse.move(s["bx"], s["by"]); p.mouse.down(); p.mouse.move(s["bx"] + 40, s["by"] + 40, steps=2); p.mouse.up(); return g()["strokes"] == 1
    @check("full power never leaves the course")
    def _():
        restart()
        for dx, dy in ((300, 0), (0, 300), (-300, 0), (0, -300), (210, 210), (-210, 170)):
            _, z = hit(dx, dy)
            if not (0 < z["bx"] < 1280 and 0 < z["by"] < 800): return False
        return True
    @check("hole 1 can be finished, the next one comes by itself")
    def _():
        restart()
        for power in (60, 45, 80, 35, 100, 50, 25, 70, 40, 30, 55, 20, 45, 30):
            aim(True, power); p.wait_for_timeout(300)
            for _ in range(45):
                if g()["hole"] == 2: s = g(); return s["strokes"] == 0 and s["total"] >= 1
                q = g()
                if ((q["bx"] - q["cx"]) ** 2 + (q["by"] - q["cy"]) ** 2) ** .5 > 12: break
                p.wait_for_timeout(100)
        return False
    @check("restart goes back to hole 1")
    def _(): s = restart(); return s["hole"] == 1 and s["strokes"] == 0 and s["total"] == 0
    @check("fits the window at 1280 and 375 px")
    def _(): a = p.evaluate("document.documentElement.scrollHeight <= innerHeight + 1"); return a and no_sideways(p)

def bikes(b):
    p = fresh(b)
    @check("no sideways scroll at 375 px")
    def _(): return no_sideways(p)
    @check("all prices and facts are there")
    def _(): t = p.evaluate("document.body.textContent"); return all(x in t for x in ("45", "95", "35", "20", "15", "60", "Lindenstra", "0341 555 0142", "1987", "Jonas", "Mira"))
    @check("empty form is refused with words at the field")
    def _():
        f = p.locator("form").last; n = len(f.inner_text()); f.locator("button[type=submit], button:not([type]), input[type=submit]").last.click(); p.wait_for_timeout(400)
        return len(f.inner_text()) > n or p.evaluate("!!document.querySelector('form :invalid') && document.activeElement.matches(':invalid')")
    @check("still with reduced motion")
    def _(): q = fresh(b, reduced_motion="reduce"); q.wait_for_timeout(500); return q.evaluate("document.getAnimations().filter(a => a.playState === 'running' && a.effect.getComputedTiming().iterations === Infinity && a.effect.getComputedTiming().duration > 1).length") == 0


with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome"); globals()[task](b); b.close()
print(json.dumps(dict(passed=sum(res.values()), of=len(res), failed=[k for k, v in res.items() if not v], notes=notes, page_errors=sorted(set(errors))[:5]), ensure_ascii=False))
