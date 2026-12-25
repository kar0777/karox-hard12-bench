// ---------------- helpers ----------------
const S = (page, id) => page.locator(`[data-testid="seat"][data-seat="${id}"]`);
const state = async (page, id) => await S(page, id).getAttribute('data-state');
const msg   = (page) => page.locator('[data-testid="message"]');
const count = (page) => page.locator('[data-testid="count"]');
const total = (page) => page.locator('[data-testid="total"]');
const disc  = (page) => page.locator('[data-testid="discount"]');
const tleft = (page) => page.locator('[data-testid="time-left"]');
const bestN = (page) => page.locator('[data-testid="best-count"]');

async function clearHall(page){ await page.evaluate(() => setTaken([])); }
async function choose(page, ids){
  for (const id of ids) await page.click(`[data-seat="${id}"]`);
}
function range(row, a, b){
  const out = []; for (let n = a; n <= b; n++) out.push(row + n); return out;
}
async function expectChosenExactly(page, ids){
  const chosen = await page.locator('[data-state="chosen"]').evaluateAll(
    els => els.map(e => e.getAttribute('data-seat')).sort());
  expect(chosen).toEqual(ids.slice().sort());
}
async function bg(page, id){
  return await S(page, id).evaluate(el => getComputedStyle(el).backgroundColor);
}

// ---------------- structure ----------------
test('hall: 96 seats, rows A–H with 12 each, aisle, screen, prices, film/day/time', async ({ page }) => {
  expect(await page.locator('[data-testid="seat"]').count()).toBe(96);
  for (const r of ['A','B','C','D','E','F','G','H']) {
    const n = await page.evaluate(row => document.querySelectorAll(
      `[data-seat^="${row}"]`).length, r);
    expect(n).toBe(12);
  }
  // aisle between 6 and 7 in every row
  expect(await page.locator('.aisle').count()).toBe(8);
  await expect(page.locator('.screenlabel')).toHaveText(/Screen/i);
  await expect(page.locator('.pricechips')).toContainText(['9.00 €', '11.00 €', '14.00 €']);
  await expect(page.locator('h1')).toContainText('Clockwork Garden');
  await expect(page.locator('.meta')).toContainText(['20:15', 'Saturday']);
  // every seat carries data-seat and data-state
  expect(await S(page, 'A1').getAttribute('data-seat')).toBe('A1');
  expect(['free','chosen','taken']).toContain(await S(page, 'A1').getAttribute('data-state'));
  // legend distinguishes states not only by colour (marks)
  await expect(page.locator('.legend')).toContainText(['free', 'your choice', 'taken']);
});

test('first start: a sensible part of the seats is already taken', async ({ page }) => {
  const taken = await page.locator('[data-state="taken"]').count();
  expect(taken).toBeGreaterThanOrEqual(12);
  expect(taken).toBeLessThanOrEqual(60);
  // a reload keeps exactly the same pre-sale
  const before = await page.evaluate(() => localStorage.getItem('lumina.hall1.v1'));
  await page.reload();
  const after = await page.evaluate(() => localStorage.getItem('lumina.hall1.v1'));
  expect(after).toBe(before);
});

test('setTaken(list) makes exactly these seats taken and empties the choice', async ({ page }) => {
  await clearHall(page);
  await page.click('[data-seat="A1"]');
  await page.evaluate(() => setTaken(['A1', 'A2']));
  expect(await state(page, 'A1')).toBe('taken');
  expect(await state(page, 'A2')).toBe('taken');
  expect(await state(page, 'A3')).toBe('free');
  await expect(count(page)).toHaveText('0');
  expect(await page.locator('[data-testid="ticket"]').count()).toBe(0);
});

// ---------------- choosing, tickets, prices ----------------
test('click chooses and releases; ticket line with price and kind select', async ({ page }) => {
  await clearHall(page);
  await page.click('[data-seat="A1"]');
  expect(await state(page, 'A1')).toBe('chosen');
  await expect(count(page)).toHaveText('1');
  const line = page.locator('[data-testid="ticket"][data-seat="A1"]');
  await expect(line.locator('[data-testid="ticket-price"]')).toHaveText('9.00 €');
  const kinds = line.locator('[data-testid="ticket-kind"]');
  expect(await kinds.evaluate(el => Array.from(el.options).map(o => o.value)))
    .toEqual(['adult', 'reduced', 'child']);
  // release again
  await page.click('[data-seat="A1"]');
  expect(await state(page, 'A1')).toBe('free');
  await expect(count(page)).toHaveText('0');
  expect(await page.locator('[data-testid="ticket"]').count()).toBe(0);
  await expect(total(page)).toHaveText('0.00 €');
});

test('prices: A/B 9.00, C–F 11.00, G/H 14.00; reduced −2.50, child half', async ({ page }) => {
  await clearHall(page);
  await page.click('[data-seat="A1"]');
  await expect(page.locator('[data-testid="ticket"][data-seat="A1"] [data-testid="ticket-price"]')).toHaveText('9.00 €');
  await page.click('[data-seat="A1"]');
  await page.click('[data-seat="C1"]');
  await expect(page.locator('[data-testid="ticket"][data-seat="C1"] [data-testid="ticket-price"]')).toHaveText('11.00 €');
  await page.click('[data-seat="C1"]');
  await page.click('[data-seat="H1"]');
  await expect(page.locator('[data-testid="ticket"][data-seat="H1"] [data-testid="ticket-price"]')).toHaveText('14.00 €');
  await page.click('[data-seat="H1"]');
  // kinds on a 9.00 € seat
  await page.click('[data-seat="A1"]');
  const kind = '[data-testid="ticket"][data-seat="A1"] [data-testid="ticket-kind"]';
  await page.selectOption(kind, 'reduced');
  await expect(page.locator('[data-testid="ticket"][data-seat="A1"] [data-testid="ticket-price"]')).toHaveText('6.50 €');
  await expect(total(page)).toHaveText('6.50 €');
  await page.selectOption(kind, 'child');
  await expect(page.locator('[data-testid="ticket"][data-seat="A1"] [data-testid="ticket-price"]')).toHaveText('4.50 €');
  await expect(total(page)).toHaveText('4.50 €');
  await page.selectOption(kind, 'adult');
  await expect(total(page)).toHaveText('9.00 €');
  await expect(disc(page)).toHaveText('0.00 €');
});

test('at most 8 seats; the ninth is refused with a message', async ({ page }) => {
  await clearHall(page);
  await choose(page, range('A', 1, 8));
  await expect(count(page)).toHaveText('8');
  await page.click('[data-seat="A9"]');
  await expect(msg(page)).toContainText('at most 8');
  expect(await state(page, 'A9')).toBe('free');
  await expect(count(page)).toHaveText('8');
});

test('clicking a taken seat is refused', async ({ page }) => {
  await clearHall(page);
  await page.evaluate(() => setTaken(['B2']));
  await page.click('[data-seat="B2"]');
  await expect(msg(page)).toContainText('B2');
  expect(await state(page, 'B2')).toBe('taken');
  await expect(count(page)).toHaveText('0');
});

// ---------------- lonely-seat rule ----------------
test('lonely rule: refused, seat named and flagged; already-lonely may be closed', async ({ page }) => {
  await clearHall(page);
  // A1,A2,A5 taken → free: A3,A4,A6 (A6 already lonely: A5 taken + block end)
  await page.evaluate(() => setTaken(['A1', 'A2', 'A5']));
  await page.click('[data-seat="A3"]');   // would leave A4 between A3 and A5
  await expect(msg(page)).toContainText('A4');
  expect(await state(page, 'A3')).toBe('free');
  expect(await S(page, 'A4').getAttribute('data-flag')).toBe('lonely');
  await expect(count(page)).toHaveText('0');
  await page.click('[data-seat="A4"]');   // would leave A3 between A2 and A4
  await expect(msg(page)).toContainText('A3');
  expect(await state(page, 'A4')).toBe('free');
  await expect(count(page)).toHaveText('0');
  await page.click('[data-seat="A6"]');   // allowed (no new lonely seat)
  expect(await state(page, 'A6')).toBe('chosen');
  await expect(count(page)).toHaveText('1');
});

test('lonely rule: block end counts as missing', async ({ page }) => {
  await clearHall(page);
  await page.evaluate(() => setTaken(['D1', 'D2']));
  await page.click('[data-seat="D4"]');   // would leave D3 alone (D2 taken, D4 taken)
  await expect(msg(page)).toContainText('D3');
  expect(await state(page, 'D4')).toBe('free');
  await page.click('[data-seat="D3"]');   // fine: D4 keeps free neighbour D5
  expect(await state(page, 'D3')).toBe('chosen');
});

// ---------------- discount and total ----------------
test('10 % off from 6 tickets; amounts in whole cents', async ({ page }) => {
  await clearHall(page);
  await choose(page, range('C', 1, 6));          // 6 × 11.00 = 66.00
  await expect(count(page)).toHaveText('6');
  await expect(disc(page)).toHaveText('6.60 €');
  await expect(total(page)).toHaveText('59.40 €');
  const kind = '[data-testid="ticket"][data-seat="C1"] [data-testid="ticket-kind"]';
  await page.selectOption(kind, 'reduced');      // sum 63.50 → −10 % = 57.15
  await expect(page.locator('[data-testid="ticket"][data-seat="C1"] [data-testid="ticket-price"]')).toHaveText('8.50 €');
  await expect(disc(page)).toHaveText('6.35 €');
  await expect(total(page)).toHaveText('57.15 €');
});

// ---------------- best seats ----------------
test('best seats: nearest row F, middle of row, block for ≤6, across aisle for 7–8', async ({ page }) => {
  const cases = [
    [1, ['F6']],
    [2, ['F5', 'F6']],                 // tie 5.5 vs 7.5 → lower numbers
    [4, ['F3', 'F4', 'F5', 'F6']],     // tie mid 4.5 vs 8.5 → lower numbers
    [7, range('F', 3, 9)],             // across the aisle, mid 6.5
    [8, range('F', 3, 10)],
  ];
  for (const [n, expected] of cases) {
    await clearHall(page);
    await bestN(page).fill(String(n));
    await page.click('[data-testid="best-seats"]');
    await expect(count(page)).toHaveText(String(n));
    await expectChosenExactly(page, expected);
    for (const id of expected) expect(await state(page, id)).toBe('chosen');
  }
});

test('best seats: equal row distance → the row further back', async ({ page }) => {
  await clearHall(page);
  await page.evaluate(() => setTaken(['F1','F3','F5','F7','F9','F11'])); // row F unusable
  await bestN(page).fill('2');
  await page.click('[data-testid="best-seats"]');
  await expectChosenExactly(page, ['G5', 'G6']);   // G beats E (further back)
});

test('best seats: offers that would leave a lonely seat are skipped', async ({ page }) => {
  await clearHall(page);
  await page.evaluate(() => setTaken(['F1','F3','F5','F10']));
  await bestN(page).fill('2');
  await page.click('[data-testid="best-seats"]');
  // F7,F8 (F9 lonely) and F8,F9 (F7 lonely) refused → F11,F12
  await expectChosenExactly(page, ['F11', 'F12']);
  await expect(msg(page)).toContainText('F11');
});

test('best seats: none found → message, choice left as it was', async ({ page }) => {
  await clearHall(page);
  await page.evaluate(() => setTaken(['A6','B6','C6','D6','E6','F6','G6','H6']));
  await page.click('[data-seat="H12"]');
  await bestN(page).fill('7');
  await page.click('[data-testid="best-seats"]');
  await expect(msg(page)).toContainText(/no 7 seats/i);
  expect(await state(page, 'H12')).toBe('chosen');
  await expect(count(page)).toHaveText('1');
});

test('best seats replace the former choice', async ({ page }) => {
  await clearHall(page);
  await page.click('[data-seat="A1"]');
  await bestN(page).fill('2');
  await page.click('[data-testid="best-seats"]');
  await expectChosenExactly(page, ['F5', 'F6']);
  expect(await state(page, 'A1')).toBe('free');
  await expect(count(page)).toHaveText('2');
});

test('best seats: invalid number refused with message', async ({ page }) => {
  await clearHall(page);
  await bestN(page).fill('9');
  await page.click('[data-testid="best-seats"]');
  await expect(msg(page)).not.toHaveText('');
  await expect(count(page)).toHaveText('0');
});

// ---------------- hold timer ----------------
test('hold: starts at first seat, counts down, stops when all released', async ({ page }) => {
  await clearHall(page);
  await expect(tleft(page)).toHaveText('–:––');
  await page.click('[data-seat="A1"]');
  const t1 = await tleft(page).textContent();
  expect(t1).toMatch(/^\d:\d{2}$/);
  await page.waitForTimeout(2300);
  const t2 = await tleft(page).textContent();
  expect(t2 < t1).toBeTruthy();
  await page.click('[data-seat="A1"]');            // release the only seat
  await expect(tleft(page)).toHaveText('–:––');
  await page.waitForTimeout(1200);
  await expect(tleft(page)).toHaveText('–:––');
});

test('choice and taken seats survive a reload, remaining time kept', async ({ page }) => {
  await clearHall(page);
  await page.evaluate(() => setTaken(['A1', 'A2']));
  await page.click('[data-seat="C3"]');
  await page.selectOption('[data-testid="ticket"][data-seat="C3"] [data-testid="ticket-kind"]', 'reduced');
  await page.reload();
  expect(await state(page, 'A1')).toBe('taken');
  expect(await state(page, 'A2')).toBe('taken');
  expect(await state(page, 'C3')).toBe('chosen');
  await expect(count(page)).toHaveText('1');
  await expect(page.locator('[data-testid="ticket"][data-seat="C3"] [data-testid="ticket-kind"]')).toHaveValue('reduced');
  await expect(page.locator('[data-testid="ticket"][data-seat="C3"] [data-testid="ticket-price"]')).toHaveText('8.50 €');
  await expect(total(page)).toHaveText('8.50 €');
  expect(await tleft(page).textContent()).toMatch(/^\d:\d{2}$/);
});

test('expired hold: choice dropped with a message', async ({ page }) => {
  await clearHall(page);
  await page.click('[data-seat="C3"]');
  await page.evaluate(() => {
    const max = setTimeout(() => {}, 0);
    for (let i = 0; i <= max; i++) { clearInterval(i); clearTimeout(i); }
    const d = JSON.parse(localStorage.getItem('lumina.hall1.v1'));
    d.expires = Date.now() - 1000;
    localStorage.setItem('lumina.hall1.v1', JSON.stringify(d));
  });
  await page.reload();
  await expect(count(page)).toHaveText('0');
  expect((await msg(page).textContent()).length).toBeGreaterThan(0);
  expect(await state(page, 'C3')).toBe('free');
  await expect(tleft(page)).toHaveText('–:––');
});

// ---------------- booking ----------------
test('book: confirmation with seats, total, number; seats become taken and stay taken', async ({ page }) => {
  await clearHall(page);
  await page.click('[data-seat="A1"]');
  await page.click('[data-seat="A2"]');
  await expect(total(page)).toHaveText('18.00 €');
  await page.click('[data-testid="book"]');
  const conf = page.locator('[data-testid="confirmation"]');
  await expect(conf).toContainText('A1, A2');
  await expect(conf).toContainText('18.00 €');
  await expect(conf).toContainText('KX-');
  await expect(count(page)).toHaveText('0');
  expect(await state(page, 'A1')).toBe('taken');
  expect(await state(page, 'A2')).toBe('taken');
  await page.reload();
  expect(await state(page, 'A1')).toBe('taken');
  expect(await state(page, 'A2')).toBe('taken');
  await page.click('[data-seat="A1"]');
  await expect(msg(page)).toContainText('taken');
  await expect(count(page)).toHaveText('0');
});

test('book without a choice is refused with a message', async ({ page }) => {
  await clearHall(page);
  await page.click('[data-testid="book"]');
  await expect(msg(page)).not.toHaveText('');
  await expect(count(page)).toHaveText('0');
});

// ---------------- keyboard ----------------
test('keyboard: one tab stop, arrows move seat to seat, Space/Enter choose', async ({ page }) => {
  await clearHall(page);
  // the plan is a single tab stop: no focusable elements inside it
  expect(await page.evaluate(() =>
    document.querySelectorAll('#plan [tabindex], #plan button, #plan select, #plan input').length
  )).toBe(0);
  await page.keyboard.press('Tab');
  expect(await page.evaluate(() => document.activeElement.id)).toBe('plan');
  expect(await page.evaluate(() => document.getElementById('plan').getAttribute('aria-activedescendant'))).toBe('seat-A1');
  expect(await S(page, 'A1').evaluate(el => el.classList.contains('kb-focus'))).toBe(true);
  await page.keyboard.press('Tab');
  expect(await page.evaluate(() => document.activeElement.id)).toBe('best-count'); // next stop after the plan

  await page.reload();
  await clearHall(page);
  await page.keyboard.press('Tab');   // plan, highlights first free seat A1
  await page.keyboard.press('ArrowRight');
  expect(await page.evaluate(() => document.getElementById('plan').getAttribute('aria-activedescendant'))).toBe('seat-A2');
  await page.keyboard.press('Space');
  expect(await state(page, 'A2')).toBe('chosen');
  await expect(count(page)).toHaveText('1');
  await page.keyboard.press('ArrowDown');
  expect(await page.evaluate(() => document.getElementById('plan').getAttribute('aria-activedescendant'))).toBe('seat-B2');
  await page.keyboard.press('Enter');
  expect(await state(page, 'B2')).toBe('chosen');
  await expect(count(page)).toHaveText('2');
});

// ---------------- appearance / responsive ----------------
test('hover and focus states are visible', async ({ page }) => {
  await clearHall(page);
  const before = await bg(page, 'A1');
  await page.hover('[data-seat="A1"]');
  const after = await bg(page, 'A1');
  expect(after).not.toBe(before);
});

test('light and dark by system setting, both AA-dark enough backgrounds', async ({ page }) => {
  expect(await page.evaluate(() => getComputedStyle(document.body).backgroundColor)).toBe('rgb(238, 241, 246)');
  await page.emulateMedia({ colorScheme: 'dark' });
  expect(await page.evaluate(() => getComputedStyle(document.body).backgroundColor)).toBe('rgb(17, 21, 27)');
});

test('375 px: everything usable, no sideways scrolling', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 740 });
  await page.reload();
  const sw = await page.evaluate(() => document.documentElement.scrollWidth);
  expect(sw).toBeLessThanOrEqual(375);
  const box = await S(page, 'C1').boundingBox();
  expect(box.height).toBeGreaterThanOrEqual(36);
  expect(box.width).toBeGreaterThanOrEqual(22);
  await expect(page.locator('[data-testid="book"]')).toBeVisible();
  await expect(page.locator('[data-testid="best-seats"]')).toBeVisible();
  // a seat can still be chosen at this size
  await clearHall(page);
  await page.click('[data-seat="E5"]');
  expect(await state(page, 'E5')).toBe('chosen');
});
