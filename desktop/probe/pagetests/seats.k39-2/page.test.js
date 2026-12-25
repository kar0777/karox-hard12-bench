const URL = 'index.html';

/* ---------- helpers (expected values worked out from the task, not the code) ---------- */
const seat      = (page, id) => page.locator(`[data-testid="seat"][data-seat="${id}"]`);
const msg       = page => page.locator('[data-testid="message"]');
const count     = page => page.locator('[data-testid="count"]');
const total     = page => page.locator('[data-testid="total"]');
const disc      = page => page.locator('[data-testid="discount"]');
const timeLeft  = page => page.locator('[data-testid="time-left"]');
const tickets   = page => page.locator('[data-testid="ticket"]');
const ticketOf  = (page, id) => page.locator(`[data-testid="ticket"][data-seat="${id}"]`);
const priceOf   = (page, id) => ticketOf(page, id).locator('[data-testid="ticket-price"]');
const kindOf    = (page, id) => ticketOf(page, id).locator('[data-testid="ticket-kind"]');
const setTaken  = (page, list) => page.evaluate(l => window.setTaken(l), list);
const clickSeat = (page, id) => seat(page, id).click();
const range = (row, a, b) => { const o = []; for (let n = a; n <= b; n++) o.push(row + n); return o; };
const chosenSeats = page => page.evaluate(() => {
  const r = s => s[0], n = s => +s.slice(1);
  return [...document.querySelectorAll('[data-testid="seat"][data-state="chosen"]')]
    .map(e => e.dataset.seat)
    .sort((a, b) => r(a).localeCompare(r(b)) || n(a) - n(b));
});
const best = async (page, n) => {
  await page.locator('[data-testid="best-count"]').fill(String(n));
  await page.locator('[data-testid="best-seats"]').click();
};

/* ---------- hall ---------- */
test('hall: 96 seats A1–H12, screen, row prices, aisle, legend', async ({ page }) => {
  await page.goto(URL);
  await expect(page.locator('[data-testid="seat"]')).toHaveCount(96);
  await expect(seat(page, 'A1')).toHaveAttribute('data-seat', 'A1');
  await expect(seat(page, 'H12')).toHaveAttribute('data-seat', 'H12');
  const prices = await page.evaluate(() =>
    [...document.querySelectorAll('.row-price')].map(e => e.textContent.trim()));
  expect(prices).toEqual([
    '9.00 € / seat', '9.00 € / seat',
    '11.00 € / seat', '11.00 € / seat', '11.00 € / seat', '11.00 € / seat',
    '14.00 € / seat', '14.00 € / seat']);
  const gap = await page.evaluate(() => {
    const r = s => document.querySelector(`[data-seat="${s}"]`).getBoundingClientRect();
    return { aisle: r('A7').left - r('A6').right, normal: r('A2').left - r('A1').right };
  });
  expect(gap.aisle).toBeGreaterThan(gap.normal * 2);
  await expect(page.locator('.screen')).toContainText('SCREEN');
  await expect(page.locator('.legend')).toContainText('Free');
  await expect(page.locator('.legend')).toContainText('Taken');
  await expect(page.locator('.legend')).toContainText('6 and 7');
});

test('first start: a sensible part taken, empty choice, film + time shown', async ({ page }) => {
  await page.goto(URL);
  const takenCount = await page.evaluate(() =>
    document.querySelectorAll('[data-testid="seat"][data-state="taken"]').length);
  expect(takenCount).toBeGreaterThan(0);
  expect(takenCount).toBeLessThan(96);
  const lonely = await page.evaluate(() => {
    const st = id => document.querySelector(`[data-seat="${id}"]`).dataset.state;
    const out = [];
    for (let r = 0; r < 8; r++) for (let n = 1; n <= 12; n++) {
      const id = 'ABCDEFGH'[r] + n;
      if (st(id) !== 'free') continue;
      const lo = n <= 6 ? 1 : 7, hi = n <= 6 ? 6 : 12;
      const L = n > lo ? 'ABCDEFGH'[r] + (n - 1) : null;
      const R = n < hi ? 'ABCDEFGH'[r] + (n + 1) : null;
      const bad = s => s === null || st(s) === 'taken';
      if (bad(L) && bad(R)) out.push(id);
    }
    return out;
  });
  expect(lonely).toEqual([]);
  await expect(count(page)).toHaveText('0');
  await expect(tickets(page)).toHaveCount(0);
  await expect(timeLeft(page)).toHaveText('—');
  await expect(page.locator('[data-testid="confirmation"]')).toBeHidden();
  const h1 = await page.locator('h1').textContent();
  expect(h1.trim().length).toBeGreaterThan(0);
  await expect(page.locator('#when')).toContainText(/\d{1,2}:\d{2}/);
});

/* ---------- choosing ---------- */
test('click chooses a free seat and lets it go again', async ({ page }) => {
  await setTaken(page, []);
  await clickSeat(page, 'A1');
  await expect(seat(page, 'A1')).toHaveAttribute('data-state', 'chosen');
  await expect(count(page)).toHaveText('1');
  await expect(tickets(page)).toHaveCount(1);
  await expect(ticketOf(page, 'A1')).toHaveCount(1);
  await clickSeat(page, 'A1');
  await expect(seat(page, 'A1')).toHaveAttribute('data-state', 'free');
  await expect(count(page)).toHaveText('0');
  await expect(tickets(page)).toHaveCount(0);
});

test('at most 8 seats, the ninth is refused with a message', async ({ page }) => {
  await setTaken(page, []);
  for (const n of [1, 2, 3, 4, 5, 6, 7, 8]) await clickSeat(page, 'A' + n);
  await expect(count(page)).toHaveText('8');
  await clickSeat(page, 'A9');
  await expect(msg(page)).toContainText('8');
  await expect(seat(page, 'A9')).toHaveAttribute('data-state', 'free');
  await expect(count(page)).toHaveText('8');
});

test('clicking a taken seat says so', async ({ page }) => {
  await setTaken(page, ['A1']);
  await clickSeat(page, 'A1');
  await expect(msg(page)).toContainText('A1');
  await expect(count(page)).toHaveText('0');
});

/* ---------- prices, kinds, discount ---------- */
test('ticket lines: row prices and kinds adult / reduced (−2.50) / child (half)', async ({ page }) => {
  await setTaken(page, []);
  await clickSeat(page, 'B1');
  await expect(priceOf(page, 'B1')).toHaveText('9.00 €');
  await kindOf(page, 'B1').selectOption('reduced');
  await expect(priceOf(page, 'B1')).toHaveText('6.50 €');
  await kindOf(page, 'B1').selectOption('child');
  await expect(priceOf(page, 'B1')).toHaveText('4.50 €');
  await kindOf(page, 'B1').selectOption('adult');
  await expect(priceOf(page, 'B1')).toHaveText('9.00 €');
  await clickSeat(page, 'D1');
  await expect(priceOf(page, 'D1')).toHaveText('11.00 €');
  await kindOf(page, 'D1').selectOption('child');
  await expect(priceOf(page, 'D1')).toHaveText('5.50 €');
  await clickSeat(page, 'H3');
  await expect(priceOf(page, 'H3')).toHaveText('14.00 €');
  await kindOf(page, 'H3').selectOption('reduced');
  await expect(priceOf(page, 'H3')).toHaveText('11.50 €');
  await expect(count(page)).toHaveText('3');
  await expect(total(page)).toHaveText('34.00 €');
});

test('10 % off the sum from 6 tickets (6 × 9.00 = 54.00 → 48.60)', async ({ page }) => {
  await setTaken(page, []);
  for (const n of [1, 2, 3, 4, 5, 6]) await clickSeat(page, 'A' + n);
  await expect(count(page)).toHaveText('6');
  await expect(disc(page)).toContainText('5.40 €');
  await expect(total(page)).toHaveText('48.60 €');
  await clickSeat(page, 'A6');
  await expect(count(page)).toHaveText('5');
  await expect(disc(page)).toHaveText('0.00 €');
  await expect(total(page)).toHaveText('45.00 €');
});

test('discount combines with ticket kinds (3×11.00 + 3×7.00 = 54.00 → 48.60)', async ({ page }) => {
  await setTaken(page, []);
  for (const n of [1, 2, 3]) { await clickSeat(page, 'C' + n); await clickSeat(page, 'G' + n); }
  for (const n of [1, 2, 3]) await kindOf(page, 'G' + n).selectOption('child');
  await expect(count(page)).toHaveText('6');
  await expect(disc(page)).toContainText('5.40 €');
  await expect(total(page)).toHaveText('48.60 €');
});

/* ---------- lonely-seat rule ---------- */
test('refused when a free seat would get two occupied neighbours; message names it, plan marks it', async ({ page }) => {
  await setTaken(page, ['A1', 'A2']);
  await clickSeat(page, 'A4');
  await expect(msg(page)).toContainText('A3');
  await expect(seat(page, 'A4')).toHaveAttribute('data-state', 'free');
  await expect(count(page)).toHaveText('0');
  await expect(seat(page, 'A3')).toHaveClass(/flash/);
});

test('block ends count as missing (A1 taken, A3 refused because of A2)', async ({ page }) => {
  await setTaken(page, ['A1']);
  await clickSeat(page, 'A3');
  await expect(msg(page)).toContainText('A2');
  await expect(count(page)).toHaveText('0');
});

test('allowed when the seat was already lonely before (A2, A4 taken → A5 ok)', async ({ page }) => {
  await setTaken(page, ['A2', 'A4']);
  await clickSeat(page, 'A5');
  await expect(seat(page, 'A5')).toHaveAttribute('data-state', 'chosen');
  await expect(count(page)).toHaveText('1');
  await expect(msg(page)).toHaveText('');
});

/* ---------- best seats ---------- */
test('best seats: nearest row F, middle of row, ties to lower numbers', async ({ page }) => {
  await setTaken(page, []);
  await best(page, 2);
  expect(await chosenSeats(page)).toEqual(['F6', 'F7']);
  await best(page, 4);                       // tie F3–F6 vs F7–F10 → lower numbers
  expect(await chosenSeats(page)).toEqual(['F3', 'F4', 'F5', 'F6']);
  await best(page, 6);                       // tie block 1–6 vs 7–12 → lower
  expect(await chosenSeats(page)).toEqual(['F1', 'F2', 'F3', 'F4', 'F5', 'F6']);
  await best(page, 7);                       // across the aisle
  expect(await chosenSeats(page)).toEqual(['F4', 'F5', 'F6', 'F7', 'F8', 'F9', 'F10']);
  await best(page, 8);
  expect(await chosenSeats(page)).toEqual(['F3', 'F4', 'F5', 'F6', 'F7', 'F8', 'F9', 'F10']);
  await expect(count(page)).toHaveText('8');
  await expect(msg(page)).toContainText('F3');
});

test('best seats replaces the former choice', async ({ page }) => {
  await setTaken(page, []);
  await clickSeat(page, 'A1');
  await clickSeat(page, 'A2');
  await best(page, 2);
  expect(await chosenSeats(page)).toEqual(['F6', 'F7']);
  await expect(seat(page, 'A1')).toHaveAttribute('data-state', 'free');
  await expect(ticketOf(page, 'A1')).toHaveCount(0);
  await expect(count(page)).toHaveText('2');
});

test('best seats: equal row distance → the row further back (F full → G)', async ({ page }) => {
  await setTaken(page, range('F', 1, 12));
  await best(page, 2);
  expect(await chosenSeats(page)).toEqual(['G6', 'G7']);
});

test('best seats does not offer a grouping that leaves a lonely seat', async ({ page }) => {
  await setTaken(page, ['F5', 'F9']);
  await best(page, 2);
  // F6+F7 (geometrically best) would strand F8 between F7 and F9 → refused
  expect(await chosenSeats(page)).toEqual(['F3', 'F4']);
  await expect(seat(page, 'F6')).toHaveAttribute('data-state', 'free');
});

test('best seats: none found → message, choice unchanged', async ({ page }) => {
  await page.goto(URL);
  await page.evaluate(() => {
    const l = [];
    for (const r of 'ABCDEFGH') for (let n = 1; n <= 12; n++) {
      const s = r + n;
      if (s !== 'F1' && s !== 'F12') l.push(s);
    }
    window.setTaken(l);
  });
  await clickSeat(page, 'F1');
  await expect(count(page)).toHaveText('1');
  await best(page, 2);
  await expect(msg(page)).toContainText('No');
  await expect(count(page)).toHaveText('1');
  await expect(ticketOf(page, 'F1')).toHaveCount(1);
});

test('best seats: number outside 1–8 is refused', async ({ page }) => {
  await setTaken(page, []);
  await best(page, 9);
  await expect(msg(page)).toContainText('8');
  await expect(count(page)).toHaveText('0');
});

/* ---------- hold clock ---------- */
test('hold clock starts with the first seat, shows m:ss, stops when all released', async ({ page }) => {
  await setTaken(page, []);
  await expect(timeLeft(page)).toHaveText('—');
  await clickSeat(page, 'A1');
  const t = await timeLeft(page).textContent();
  const m = t.match(/^(\d+):(\d{2})$/);
  expect(m).toBeTruthy();
  const secs = +m[1] * 60 + +m[2];
  expect(secs).toBeGreaterThanOrEqual(295);
  expect(secs).toBeLessThanOrEqual(300);
  await clickSeat(page, 'A1');
  await expect(timeLeft(page)).toHaveText('—');
});

test('hold expiry drops the choice with a message', async ({ page }) => {
  await setTaken(page, []);
  await clickSeat(page, 'A1');
  await page.evaluate(() => {
    const k = 'lumikino.choice.v1';
    const o = JSON.parse(localStorage.getItem(k));
    o.deadline = Date.now() + 1200;
    localStorage.setItem(k, JSON.stringify(o));
  });
  await page.reload();
  await expect(msg(page)).toContainText('over', { timeout: 6000 });
  await expect(count(page)).toHaveText('0');
  await expect(timeLeft(page)).toHaveText('—');
  await expect(seat(page, 'A1')).toHaveAttribute('data-state', 'free');
});

/* ---------- persistence ---------- */
test('choice and remaining time survive a reload', async ({ page }) => {
  await setTaken(page, []);
  await clickSeat(page, 'A1');
  await clickSeat(page, 'A2');
  await page.reload();
  await expect(count(page)).toHaveText('2');
  await expect(ticketOf(page, 'A1')).toHaveCount(1);
  await expect(seat(page, 'A2')).toHaveAttribute('data-state', 'chosen');
  await expect(timeLeft(page)).toContainText(/:/);
});

test('book: confirmation with seats, total, number; seats taken; survives reload', async ({ page }) => {
  await setTaken(page, []);
  await clickSeat(page, 'A1');
  await clickSeat(page, 'A2');
  await page.locator('[data-testid="book"]').click();
  const conf = page.locator('[data-testid="confirmation"]');
  await expect(conf).toBeVisible();
  await expect(conf).toContainText('A1, A2');
  await expect(conf).toContainText('18.00 €');
  expect((await page.locator('#confNumber').textContent()).trim().length).toBeGreaterThan(0);
  await expect(seat(page, 'A1')).toHaveAttribute('data-state', 'taken');
  await expect(seat(page, 'A2')).toHaveAttribute('data-state', 'taken');
  await expect(count(page)).toHaveText('0');
  await page.reload();
  await expect(seat(page, 'A1')).toHaveAttribute('data-state', 'taken');
  await expect(seat(page, 'A2')).toHaveAttribute('data-state', 'taken');
});

test('setTaken makes exactly these seats taken and empties the choice', async ({ page }) => {
  await setTaken(page, []);
  await clickSeat(page, 'A1');
  await clickSeat(page, 'C5');
  await setTaken(page, ['B1']);
  await expect(count(page)).toHaveText('0');
  await expect(tickets(page)).toHaveCount(0);
  await expect(seat(page, 'B1')).toHaveAttribute('data-state', 'taken');
  await expect(seat(page, 'A1')).toHaveAttribute('data-state', 'free');
  await expect(seat(page, 'C5')).toHaveAttribute('data-state', 'free');
  await expect(timeLeft(page)).toHaveText('—');
});

/* ---------- keyboard ---------- */
test('keyboard: one tab stop, arrows move, space/enter choose', async ({ page }) => {
  await setTaken(page, []);
  const info = await page.evaluate(() => ({
    planTab: document.getElementById('plan').tabIndex,
    inner: [...document.querySelectorAll('#plan *')]
      .filter(e => e.getAttribute('tabindex') !== null && e.getAttribute('tabindex') !== '-1').length
  }));
  expect(info.planTab).toBe(0);
  expect(info.inner).toBe(0);
  await page.keyboard.press('Tab');
  expect(await page.evaluate(() => document.activeElement.id)).toBe('plan');
  await page.keyboard.press('Space');            // cursor starts on F1 (clean hall)
  await expect(seat(page, 'F1')).toHaveAttribute('data-state', 'chosen');
  await page.keyboard.press('ArrowRight');
  await page.keyboard.press('Enter');            // F2
  await expect(seat(page, 'F2')).toHaveAttribute('data-state', 'chosen');
  await page.keyboard.press('ArrowDown');        // G2
  await page.keyboard.press('ArrowDown');        // H2
  await expect(seat(page, 'H2')).toHaveClass(/kfocus/);
  await page.keyboard.press('Space');
  await expect(seat(page, 'H2')).toHaveAttribute('data-state', 'chosen');
  await expect(count(page)).toHaveText('3');
});

/* ---------- appearance ---------- */
test('states are distinguishable without colour (✓ / ✕ marks)', async ({ page }) => {
  await setTaken(page, ['A1']);
  await clickSeat(page, 'B2');
  const marks = await page.evaluate(() => ({
    taken: getComputedStyle(document.querySelector('[data-seat="A1"]'), '::after').content,
    chosen: getComputedStyle(document.querySelector('[data-seat="B2"]'), '::after').content
  }));
  expect(marks.taken).toContain('✕');
  expect(marks.chosen).toContain('✓');
});

test('375 px: usable, no sideways scrolling', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 800 });
  await page.goto(URL);
  await setTaken(page, []);
  await clickSeat(page, 'A1');
  await clickSeat(page, 'A2');
  await expect(seat(page, 'A2')).toHaveAttribute('data-state', 'chosen');
  const sw = await page.evaluate(() => document.documentElement.scrollWidth);
  expect(sw).toBeLessThanOrEqual(375);
  const w = await seat(page, 'A6').evaluate(e => e.getBoundingClientRect().width);
  expect(w).toBeGreaterThanOrEqual(18);
});
