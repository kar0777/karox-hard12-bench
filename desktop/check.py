"""Scripted checks of the front-end pages, only behaviour stated in the task texts.
Usage: python desktop/check.py kanban|sales|sheet|golf|bikes|gantt|invoice|solitaire PAGE  -> one JSON line. Written for data/prereg/desk4.md, desk5.md and desk7.md before any page was opened."""
import csv, json, re, sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from playwright.sync_api import sync_playwright
task, page_file = sys.argv[1], Path(sys.argv[2]).resolve()
res, errors, notes = {}, [], {}
T = lambda n: f'[data-testid="{n}"]'

def check(name):
    def deco(f):
        try: res[name] = bool(f())
        except Exception as e: res[name] = False; notes[name] = (str(e) or repr(e)).splitlines()[0][:160]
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
    p.set_viewport_size({"width": 375, "height": 800}); p.wait_for_timeout(1300)  # a layout may glide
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


def gantt(b):
    p = fresh(b); D = lambda s: date.fromisoformat(s); day = lambda n: timedelta(days=n)
    bar = lambda n: p.locator(f'{T("task-bar")}[data-name="{n}"]').first
    names = lambda: p.locator(T("task-bar")).evaluate_all("e => e.map(x => x.dataset.name)")
    span = lambda n: (D(bar(n).get_attribute("data-start")), D(bar(n).get_attribute("data-end")))
    txt = lambda n: p.locator(T(n)).first.inner_text().strip(); number = lambda n: int(re.search(r"-?\d+", txt(n)).group())
    wait = lambda n=350: p.wait_for_timeout(n)
    def fill(name=None, start=None, length=None, progress=None, pred=None):
        for k, v in (("name", name), ("start", start), ("length", length), ("progress", progress)):
            if v is not None: p.locator(T("field-" + k)).fill(str(v))
        if pred is not None: p.locator(T("field-predecessors")).select_option(label=pred)
        p.locator(T("save-task")).click(); wait()
    def close():
        if p.locator(T("panel")).first.is_visible(): p.keyboard.press("Escape"); wait()
    def add(name, start, length, progress=0, pred=None):
        close(); old = names(); p.locator(T("add-task")).first.click(); wait()
        if not p.locator(T("panel")).first.is_visible():  # a page may also put a new bar there at once: open that one
            new = [i for i, n in enumerate(names()) if n not in old] or [len(names()) - 1]; b = p.locator(T("task-bar")).nth(new[0]); b.scroll_into_view_if_needed(); b.click(); wait()
        fill(name, start, length, progress, pred or [])
    def edit(n, **kw): close(); bar(n).scroll_into_view_if_needed(); bar(n).click(); wait(); fill(**kw)
    def pull(n, days, edge=False):  # drags with the real mouse by whole days, measured on the bar itself
        close(); bar(n).scroll_into_view_if_needed(); wait(150); a, z = span(n); w = bar(n).bounding_box(); step = w["width"] / ((z - a).days + 1)
        if edge: h = bar(n).locator(T("resize-handle")).bounding_box(); x, y = h["x"] + h["width"] / 2, h["y"] + h["height"] / 2
        else: x, y = w["x"] + min(w["width"] / 2, step * .5), w["y"] + w["height"] / 2
        p.mouse.move(x, y); p.mouse.down(); p.mouse.move(x + step * days / 2, y, steps=6); p.mouse.move(x + step * days, y, steps=6); wait(100); p.mouse.up(); wait()
    @check("starts with 7 tasks")
    def _(): return len(names()) == 7
    @check("summary fits the first example")
    def _():
        s = [span(n) for n in names()]; a, z = min(x[0] for x in s), max(x[1] for x in s); return txt("project-start") == str(a) and txt("project-end") == str(z) and number("project-length") == (z - a).days + 1
    def clean():
        for _ in range(12):
            if not p.locator(T("task-bar")).count(): break
            close(); x = p.locator(T("task-bar")).first; x.scroll_into_view_if_needed(); x.click(); wait(); p.locator(T("delete-task")).click(); wait()
        close(); return p.locator(T("task-bar")).count() == 0
    @check("tasks can be deleted")
    def _(): return clean()
    @check("add a task: three days from March 3 end on March 5")
    def _(): add("A", "2026-03-03", 3, 50); return span("A") == (D("2026-03-03"), D("2026-03-05"))
    @check("a successor starts on the first allowed day")
    def _(): add("B", "2026-03-01", 2, 0, ["A"]); add("C", "2026-03-12", 2, 10, ["B"]); return span("B") == (D("2026-03-06"), D("2026-03-07")) and span("C")[0] == D("2026-03-12")
    @check("progress weighted by length")
    def _(): return number("project-progress") == 24 and number("project-length") == 11  # (3*50 + 2*0 + 2*10) / 7 = 24.3, without weights 20
    @check("drag moves by whole days")
    def _(): pull("A", 2); return span("A") == (D("2026-03-05"), D("2026-03-07"))
    @check("successors move just as far as needed")
    def _(): return span("B") == (D("2026-03-08"), D("2026-03-09")) and span("C")[0] == D("2026-03-12")
    @check("one drag is one step of undo and redo")
    def _():
        p.locator(T("undo")).click(); wait(); a = span("A")[0] == D("2026-03-03") and span("B")[0] == D("2026-03-06"); p.keyboard.press("Control+y"); wait(); return a and span("A")[0] == D("2026-03-05") and span("B")[0] == D("2026-03-08")
    @check("longer by dragging the edge, along the chain")
    def _(): pull("A", 4, True); return span("A") == (D("2026-03-05"), D("2026-03-11")) and span("B") == (D("2026-03-12"), D("2026-03-13")) and span("C") == (D("2026-03-14"), D("2026-03-15"))
    @check("successors do not move back by themselves")
    def _(): pull("A", -4, True); return span("A")[1] == D("2026-03-07") and span("B")[0] == D("2026-03-12") and span("C")[0] == D("2026-03-14")
    @check("dragged too early: first allowed day")
    def _(): pull("B", -8); return span("B") == (D("2026-03-08"), D("2026-03-09"))
    @check("bars still open after a drag")
    def _(): close(); bar("B").click(); wait(); a = p.locator(T("panel")).first.is_visible() and p.locator(T("field-name")).input_value() == "B"; close(); return a
    @check("a circle is refused with a message")
    def _():
        edit("A", pred=["C"]); m = p.locator(T("message")).first; a = m.is_visible() and len(m.inner_text().strip()) > 5; close(); return a and span("A") == (D("2026-03-05"), D("2026-03-07"))
    @check("Escape changes nothing")
    def _(): bar("A").click(); wait(); p.locator(T("field-name")).fill("ZZZ"); p.keyboard.press("Escape"); wait(); return "ZZZ" not in names() and "A" in names() and not p.locator(T("panel")).first.is_visible()
    @check("two predecessors: after the later one")
    def _(): add("E", "2026-03-20", 5); add("F", "2026-03-01", 1, 0, ["A", "E"]); return span("F")[0] == D("2026-03-25")
    @check("deleting a task removes its links")
    def _(): bar("E").scroll_into_view_if_needed(); bar("E").click(); wait(); p.locator(T("delete-task")).click(); wait(); pull("F", -3); return span("F")[0] == D("2026-03-22")
    @check("across the end of a month")
    def _(): add("G", "2026-02-27", 4); return span("G")[1] == D("2026-03-02") and txt("project-start") == "2026-02-27"
    @check("typed text is not run as HTML")
    def _(): x = "<img src=x onerror=window.__hit=1>"; add(x, "2026-03-10", 2); return x in names() and not p.evaluate("window.__hit")
    @check("kept after a reload")
    def _(): s = {n: span(n) for n in "ABCFG"}; p.reload(); wait(700); return s == {n: span(n) for n in "ABCFG"}
    @check("no sideways scroll at 375 px")
    def _(): return no_sideways(p)

def invoice(b):
    p = fresh(b); L = lambda i: p.locator(T("line")).nth(i); f = lambda i, n: L(i).locator(T("line-" + n)); wait = lambda n=250: p.wait_for_timeout(n)
    amount = lambda n: money(p.locator(T(n)).first.inner_text()); near = lambda n, v: abs((amount(n) if isinstance(n, str) else n) - v) < 0.005
    def shown(n): e = p.locator(T(n)); return e.count() and e.first.is_visible()
    def put(loc, v): loc.fill(str(v)); loc.press("Tab"); wait(120)
    def line(i, text, qty, price, vat): put(f(i, "text"), text); put(f(i, "qty"), qty); put(f(i, "price"), price); f(i, "vat").select_option(str(vat)); wait(120)
    def only(*rows):
        while p.locator(T("line")).count() > len(rows): f(p.locator(T("line")).count() - 1, "remove").click(); wait(120)
        while p.locator(T("line")).count() < len(rows): p.locator(T("add-line")).first.click(); wait(120)
        for i, r in enumerate(rows): line(i, *r)
    tot = lambda i: money(f(i, "total").inner_text()); disc = lambda v: put(p.locator(T("discount")), v)
    @check("starts with 4 lines")
    def _(): return p.locator(T("line")).count() == 4
    @check("German and English numbers")
    def _():
        disc("0"); ok = True
        for s in ("1.234,50", "1234,5", "1234.50", "1,234.50"): only(("Oak", "1", s, 19)); ok &= near(tot(0), 1234.5)
        only(("Oak", "0,125", "8", 19)); return ok and near(tot(0), 1)
    @check("amounts written the German way")
    def _(): only(("Oak", "1", "1234.5", 19)); return "1.234,50" in p.locator(T("sum-lines")).first.inner_text()
    @check("half a cent goes up, no binary slip")
    def _(): only(("a", "1", "0.285", 19), ("b", "3", "0.335", 19), ("c", "1", "-0,285", 19)); return near(tot(0), .29) and near(tot(1), 1.01) and near(tot(2), -.29)
    @check("VAT per rate, not per line")
    def _(): only(*[(x, "1", "0.33", 19) for x in "abc"]); return near("net-19", .99) and near("vat-19", .19) and near("total", 1.18)
    @check("discount lowers each rate, VAT after it")
    def _():
        only(("a", "3", "33.33", 19), ("b", "2", "12.45", 7), ("c", "1", "10", 0)); disc("7,5")  # 99.99 24.90 10.00
        return near("sum-lines", 134.89) and near("net-19", 92.49) and near("vat-19", 17.57) and near("net-7", 23.03) and near("vat-7", 1.61) and near("net-0", 9.25)
    @check("the parts add up to the cent")
    def _(): return near("total", 143.95) and abs(amount("sum-lines") - abs(amount("sum-discount")) - 92.49 - 23.03 - 9.25) < 0.005
    @check("a credit lowers its rate")
    def _(): only(("a", "1", "100", 19), ("b", "1", "-40", 19)); disc("0"); return near("net-19", 60) and near("vat-19", 11.4) and near("total", 71.4)
    @check("rates that are not used are not shown")
    def _(): return shown("net-19") and not shown("net-7") and not shown("net-0")
    @check("not a number: marked, counts as 0")
    def _():
        n = len(p.evaluate("document.body.innerText")); put(f(1, "qty"), "abc"); a = near("total", 119); m = len(p.evaluate("document.body.innerText")) - n
        bad = f(1, "qty").evaluate("e => e.getAttribute('aria-invalid') === 'true' || !!e.closest('[class*=err],[class*=invalid]')"); put(f(1, "qty"), "1"); return a and (m > 5 or bad) and near("total", 71.4)
    def dates(**kw):
        for k, v in kw.items(): e = p.locator(T(k.replace("_", "-"))); e.fill(v); e.press("Tab"); wait(150)
    at = lambda n: p.locator(T(n)).first.get_attribute("data-date")
    @check("due date and cash discount")
    def _(): dates(invoice_date="2026-01-20", term_days="30", skonto_percent="2", skonto_days="14"); return at("due-date") == "2026-02-19" and at("skonto-date") == "2026-02-03" and near("skonto-amount", 69.97)
    @check("dates over the change to summer time")
    def _(): dates(invoice_date="2026-03-28", term_days="2", skonto_days="1"); return at("due-date") == "2026-03-30" and at("skonto-date") == "2026-03-29"
    texts = lambda: [f(i, "text").input_value() for i in range(p.locator(T("line")).count())]
    @check("copy a line")
    def _(): only(("one", "1", "1", 19), ("two", "2", "2", 7), ("three", "3", "3", 0)); f(0, "copy").click(); wait(); return sorted(texts()) == ["one", "one", "three", "two"] and near("sum-lines", 15)
    @check("move a line with the mouse")
    def _():
        only(("one", "1", "1", 19), ("two", "2", "2", 7), ("three", "3", "3", 0)); L(0).scroll_into_view_if_needed(); h, z = f(0, "handle").bounding_box(), L(2).bounding_box(); x, y = h["x"] + h["width"] / 2, h["y"] + h["height"] / 2
        p.mouse.move(x, y); p.mouse.down(); p.mouse.move(x + 2, y + 10, steps=4); p.mouse.move(x + 2, z["y"] + z["height"] - 5, steps=14); wait(150); p.mouse.move(x + 2, z["y"] + z["height"] - 4); wait(100); p.mouse.up(); wait(400); return texts() == ["two", "three", "one"]
    @check("undo and redo of the move")
    def _(): p.locator(T("undo")).click(); wait(); a = texts(); p.locator(T("redo")).click(); wait(); return a == ["one", "two", "three"] and texts() == ["two", "three", "one"]
    @check("undo brings a removed line back")
    def _(): f(1, "remove").click(); wait(); a = texts(); p.locator(T("undo")).click(); wait(); return a == ["two", "one"] and texts() == ["two", "three", "one"] and near("sum-lines", 14)
    num = lambda: p.locator(T("invoice-number")).first.evaluate("e => e.value ?? e.textContent").strip()
    @check("typed text is not run as HTML")
    def _(): x = "<img src=x onerror=window.__hit=1>"; put(f(0, "text"), x); wait(300); return x in p.evaluate("document.body.innerText") and not p.evaluate("window.__hit")
    @check("kept after a reload")
    def _(): a = (texts(), amount("total"), num()); wait(500); p.reload(); wait(700); return a == (texts(), amount("total"), num())
    @check("new invoice: next number, a new year starts at 0001")
    def _():
        a = num(); n = int(a[-4:]); p.locator(T("new-invoice")).click(); wait(400); c = num(); terms = p.locator(T("skonto-percent")).input_value(); rest = [x for x in texts() if x]
        dates(invoice_date="2027-01-04"); d = num(); p.locator(T("new-invoice")).click(); wait(400); return re.fullmatch(r"\d{4}-\d{4}", a) and int(c[-4:]) == n + 1 and terms == "2" and not rest and (d == "2027-0001" or num() == "2027-0001")
    @check("printing hides the form")
    def _(): p.emulate_media(media="print"); wait(); a = p.locator(T("add-line")).first.is_visible() or p.locator(T("new-invoice")).is_visible(); c = p.evaluate("document.body.innerText.length") > 60; p.emulate_media(media="screen"); return not a and c
    @check("no sideways scroll at 375 px")
    def _(): return no_sideways(p)

def solitaire(b):
    p = fresh(b); wait = lambda n=700: p.wait_for_timeout(n); RED = "HD"
    PILE = lambda n: f'[data-pile="{n}"]:not([data-card])'
    def pile(n):  # the cards of a pile from the bottom: inside the pile, or beside it with the pile's name on the card (then the z order counts)
        return [tuple(x) for x in p.evaluate("""n => { const own = e => e.dataset.pile || e.parentElement?.closest('[data-pile]')?.dataset.pile, z = e => +getComputedStyle(e).zIndex || 0;
            const c = [...document.querySelectorAll('[data-card]')].filter(e => own(e) === n); if (c.some(e => !e.parentElement.closest('[data-pile]'))) c.sort((a, b) => z(a) - z(b));
            return c.map(e => [e.dataset.card, e.dataset.face]) }""", n)]
    ups = lambda n: [c for c, s in pile(n) if s == "up"]; num = lambda n: int(re.search(r"\d+", p.locator(T(n)).first.inner_text()).group())
    everything = lambda: {n: pile(n) for n in ["stock", "waste"] + [f"foundation-{i}" for i in range(1, 5)] + [f"tableau-{i}" for i in range(1, 8)]}
    def deal(tops, stock=()):  # tops: pile -> its cards from the bottom; the rest is filled with the cards that are left, high ones first
        allc = [r + s for r in "K Q J 10 9 8 7 6 5 4 3 2 A".split() for s in "SHDC"]; used = {c for v in tops.values() for c in v} | set(stock); left = [c for c in allc if c not in used]; out = []
        for i in range(1, 8): v = list(tops.get(i, [])); fill = [left.pop() for _ in range(i - len(v))]; out += fill + v
        out += left + list(stock); assert len(out) == 52 == len(set(out)); p.evaluate("c => { window.deal(c) }", out); wait(1200); return out
    spot = lambda c: p.locator(f'[data-card="{c}"]').first.bounding_box()
    def drag(c, target):
        s = spot(c); x, y = s["x"] + s["width"] / 2, s["y"] + min(10, s["height"] / 6); d = spot(target) if re.match(r"\d|[AJQK][SHDC]", target) else p.locator(PILE(target)).first.bounding_box()
        tx, ty = d["x"] + d["width"] / 2, d["y"] + min(d["height"] / 2, s["height"] / 2)
        p.mouse.move(x, y); p.mouse.down(); p.mouse.move(x + 6, y + 6, steps=4); p.mouse.move(tx, ty, steps=14); wait(100); p.mouse.up(); wait()
    def click(sel): p.locator(sel).first.click(); wait(500)
    def stock(): s = p.locator(PILE("stock")).first.bounding_box(); p.mouse.click(s["x"] + s["width"] / 2, s["y"] + s["height"] / 2); wait(500)
    @check("a new game is dealt right")
    def _(): e = everything(); return all(len(e[f"tableau-{i}"]) == i and [s for _, s in e[f"tableau-{i}"]] == ["down"] * (i - 1) + ["up"] for i in range(1, 8)) and len(e["stock"]) == 24 and len({c for v in e.values() for c, _ in v}) == 52
    @check("deal takes the given cards")
    def _(): o = deal({1: ["9S"], 2: ["10H"], 3: ["8D"]}, ["5C", "AS"]); return ups("tableau-1") == ["9S"] and ups("tableau-2") == ["10H"] and [c for c, _ in pile("tableau-3")] == o[3:6] and num("score") == 0 and num("moves") == 0
    @check("move by dragging, alternating colours")
    def _(): drag("9S", "10H"); return ups("tableau-2") == ["10H", "9S"] and pile("tableau-1") == [] and num("moves") == 1
    @check("a sequence moves together and uncovers a card")
    def _(): drag("8D", "9S"); return ups("tableau-2") == ["10H", "9S", "8D"] and len(ups("tableau-3")) == 1 and num("score") == 5
    @check("undo turns the card down again, points too")
    def _(): u = ups("tableau-3"); p.locator(T("undo")).click(); wait(); return ups("tableau-3") == ["8D"] and num("score") == 0 and u and dict(pile("tableau-3"))[u[0]] == "down"
    @check("a wrong move is refused")
    def _(): a = everything(); m = num("moves"); drag("10H", "8D"); drag("8D", "tableau-1"); return a == everything() and num("moves") == m
    @check("stock to waste, last of the list first")
    def _(): stock(); a = ups("waste")[-1:] == ["AS"]; stock(); return a and ups("waste")[-1:] == ["5C"] and len(pile("stock")) == 22
    @check("only a king goes on an empty pile, with its cards")
    def _():
        deal({1: ["QH"], 2: ["KS"], 3: ["KD"]}); drag("QH", "KS"); drag("KS", "tableau-1"); return ups("tableau-1") == ["KS", "QH"] and len(ups("tableau-2")) == 1
    @check("ace and two to a foundation, points")
    def _():
        deal({1: ["2S"], 2: ["AS"], 3: ["9H"]}); drag("AS", "foundation-1"); drag("2S", "foundation-1"); return [c for c, _ in pile("foundation-1")][-1:] == ["2S"] and num("score") == 25  # 10 + 5 uncovered + 10
    @check("back from a foundation costs 15")
    def _():
        deal({1: ["2S"], 2: ["AS"], 3: ["3H"]}); drag("AS", "foundation-1"); drag("2S", "foundation-1"); drag("2S", "3H"); return ups("tableau-3") == ["3H", "2S"] and num("score") == 10
    @check("points never below 0")
    def _():
        deal({1: ["AS"], 2: ["2H"]}); drag("AS", "foundation-2"); drag("AS", "2H"); return ups("tableau-2") == ["2H", "AS"] and num("score") == 0
    @check("double click sends a card up")
    def _(): deal({1: ["AH"], 2: ["2H"], 4: ["5S"]}); s = spot("AH"); p.mouse.dblclick(s["x"] + s["width"] / 2, s["y"] + 12); wait(); s = spot("2H"); p.mouse.dblclick(s["x"] + s["width"] / 2, s["y"] + 12); wait(); return any([c for c, _ in pile(f"foundation-{i}")][-1:] == ["2H"] for i in range(1, 5))
    @check("from the waste to the tableau: 5 points")
    def _(): deal({1: ["9C"], 5: ["6H"]}, ["8H"]); stock(); drag("8H", "9C"); return ups("tableau-1") == ["9C", "8H"] and num("score") == 5 and num("moves") == 2
    @check("the empty stock is turned over in the same order")
    def _():
        o = deal({1: ["9C"]}); seen = []
        for _ in range(24): stock(); seen.append(ups("waste")[-1])
        a = len(pile("stock")) == 0; stock(); c = len(pile("stock")) == 24 and pile("waste") == []; stock(); return seen == o[:27:-1] and a and c and ups("waste")[-1:] == [seen[0]]
    @check("undo back to the start")
    def _():
        deal({1: ["9S"], 2: ["10H"], 3: ["8D"]}); a = everything(); drag("9S", "10H"); drag("8D", "9S"); stock(); stock()
        for _ in range(4): p.keyboard.press("Control+z"); wait(350)
        wait(); return a == everything() and num("score") == 0
    @check("fits the window at 1280 and 375 px")
    def _(): p.locator(T("new-game")).first.click(); wait(1200); a = p.evaluate("document.documentElement.scrollHeight <= innerHeight + 1"); return a and no_sideways(p)
    @check("won game says so")
    def _():
        order = [r + s for s in "SHDC" for r in "A 2 3 4 5 6 7 8 9 10 J Q K".split()]; tab = [None] * 28; q = list(reversed(order))  # the stock gives A..K of S, H (without the last two) in order
        stockc = order[:24]; rest = order[24:]; piles = [[] for _ in range(7)]
        for c in reversed(rest): i = max(range(7), key=lambda i: (i + 1 - len(piles[i]) > 0, -len(piles[i]) if i + 1 - len(piles[i]) > 0 else -99, i)); piles[i].append(c)
        p.evaluate("c => { window.deal(c) }", [c for x in piles for c in x] + stockc[::-1]); wait(1200); words = lambda: set(p.evaluate("""() => { const o = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
            while (w.nextNode()) { const e = w.currentNode.parentElement; if (!e.closest('script,style,[data-card]') && e.checkVisibility({opacityProperty: true, visibilityProperty: true})) o.push(...w.currentNode.data.match(/\\p{L}{3,}/gu) || []) } return o }"""))
        before = words()
        for c in stockc: stock(); s = spot(c); p.mouse.dblclick(s["x"] + s["width"] / 2, s["y"] + 12); wait(450)
        for c in rest:
            i = next(i for i in range(1, 8) if any(x == c for x, _ in pile(f"tableau-{i}")))
            if pile(f"tableau-{i}")[-1][0] != c: raise AssertionError(f"{c} is covered")
            s = spot(c); p.mouse.dblclick(s["x"] + s["width"] / 2, s["y"] + 12); wait(450)
        wait(1500); n = sum(len(pile(f"foundation-{i}")) for i in range(1, 5)); said = words() - before; t = p.locator(T("time")).first.inner_text(); wait(2300)
        return n == 52 and bool(said) and p.locator(T("time")).first.inner_text() == t and num("score") >= 520


with sync_playwright() as pw:
    b = pw.chromium.launch(channel="chrome"); globals()[task](b); b.close()
print(json.dumps(dict(passed=sum(res.values()), of=len(res), failed=[k for k, v in res.items() if not v], notes=notes, page_errors=sorted(set(errors))[:5]), ensure_ascii=False))
