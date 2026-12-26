"""Does the page's localStorage outlive page.reload()? (KaroX page tests, real Chrome.)"""
import collections, os, re, time
from test_page_tests import PAGE, run

ONE = """test('%(kind)s %(n)d', async ({ page }) => { await page.goto('file:///index.html');
  await page.fill('#name', 'milk'); await page.click('#add'); await page.fill('#name', 'bread'); await page.click('#add');
  await expect(page.locator('#list li')).toHaveCount(2);
  const get = () => page.evaluate(() => [localStorage.items, performance.getEntriesByType('navigation')[0].type, location.href, Math.round(performance.now())]);
  const before = await get();
  %(wait)s await page.reload();
  const now = await get();
  if (now[0] !== before[0]) { await page.waitForTimeout(700); const later = await get(); await page.reload(); throw new Error('LOST ' + JSON.stringify([before, now, later, await get()])); }
});"""


def test_store(tmp_path):
    (tmp_path / "index.html").write_text(PAGE, encoding="utf-8")
    waits = {"now": "", "w100": "await page.waitForTimeout(100);", "w400": "await page.waitForTimeout(400);"}
    tests = [ONE % {"kind": k, "n": n, "wait": w} for n in range(12) for k, w in waits.items()]
    code = "import { test, expect } from '@playwright/test';\n" + "\n".join(tests)
    end = time.time() + float(os.environ.get("SECS", "300"))
    lost, runs, said = collections.Counter(), 0, 0
    while time.time() < end:
        out = run(tmp_path, {"url": "index.html", "code": code})[0].content
        runs += 1
        for kind in re.findall(r'FAILED "(\w+) \d+"', out):
            lost[kind] += 1
        more = re.search(r"(\d+) of (\d+) page tests", out)
        if not more or int(more[1]) < int(more[2]):
            said += 1
            if said < 6:
                print(out[:2500])
    print("runs", runs, "x 12 per kind; lost (listed failures):", dict(lost))
