const { test, expect } = require('@playwright/test');

const tid = (id) => `[data-testid="${id}"]`;
const pad = (n) => String(n).padStart(2, '0');

function todayISO() {
  const d = new Date();
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}
function addDays(iso, n) {
  const [y, m, d] = iso.split('-').map(Number);
  const dt = new Date(y, m - 1, d + n);
  return `${dt.getFullYear()}-${pad(dt.getMonth() + 1)}-${pad(dt.getDate())}`;
}
function deDate(iso) {
  const [y, m, d] = iso.split('-');
  return `${d}.${m}.${y}`;
}
function centsOf(text) {
  const m = String(text).trim().match(/^(-)?([\d.]+),(\d{2})\s*€$/);
  expect(m, `not a German amount: "${text}"`).toBeTruthy();
  const v = parseInt(m[2].replace(/\./g, '') + m[3], 10);
  return m[1] ? -v : v;
}

test('first start: example with 4 lines, all totals, dates and number', async ({ page }) => {
  await expect(page.locator(tid('line'))).toHaveCount(4);
  await expect(page.locator(tid('line-text')).nth(0)).toHaveValue('Keramiktasse „Morgenrot“, 0,3 l');
  await expect(page.locator(tid('line-vat')).nth(0)).toHaveValue('19');

  // 12×18,50 = 222,00 | 6×24,90 = 149,40 | 10×8,95 = 89,50 | 1×-15,00 = -15,00
  const lineTotals = ['222,00 €', '149,40 €', '89,50 €', '-15,00 €'];
  for (let i = 0; i < 4; i++) {
    await expect(page.locator(tid('line-total')).nth(i)).toHaveText(lineTotals[i]);
  }
  // sum of lines 445,90; 2% discount per rate: 356,40→349,27 (−7,13), 89,50→87,71 (−1,79)
  await expect(page.locator(tid('sum-lines'))).toHaveText('445,90 €');
  await expect(page.locator(tid('sum-discount'))).toHaveText('-8,92 €');
  await expect(page.locator(tid('net-19'))).toHaveText('349,27 €');
  await expect(page.locator(tid('vat-19'))).toHaveText('66,36 €');   // 349,27 × 19% = 66,3613
  await expect(page.locator(tid('net-7'))).toHaveText('87,71 €');
  await expect(page.locator(tid('vat-7'))).toHaveText('6,14 €');     // 87,71 × 7% = 6,1397
  await expect(page.locator(tid('net-0'))).toHaveText('0,00 €');
  await expect(page.locator(tid('vat-0'))).toHaveText('0,00 €');
  await expect(page.locator(tid('total'))).toHaveText('509,48 €');
  await expect(page.locator(tid('skonto-amount'))).toHaveText('499,29 €'); // 509,48 − 2% = 499,29

  await expect(page.locator(tid('invoice-number'))).toHaveText(/^\d{4}-0001$/);
  await expect(page.locator(tid('invoice-date'))).toHaveValue(todayISO());
  await expect(page.locator(tid('due-date'))).toHaveAttribute('data-date', addDays(todayISO(), 30));
  await expect(page.locator(tid('skonto-date'))).toHaveAttribute('data-date', addDays(todayISO(), 14));
  await expect(page.locator(tid('due-date'))).toHaveText(deDate(addDays(todayISO(), 30)));

  // the parts always add up to the cent
  const g = async (id) => centsOf(await page.locator(tid(id)).textContent());
  const sumLines = await g('sum-lines'), disc = await g('sum-discount'), total = await g('total');
  const net = (await g('net-19')) + (await g('net-7')) + (await g('net-0'));
  const vat = (await g('vat-19')) + (await g('vat-7')) + (await g('vat-0'));
  expect(net).toBe(sumLines + disc);
  expect(total).toBe(net + vat);
  expect(sumLines).toBe(22200 + 14940 + 8950 - 1500);
});

test('numbers typed the German or the English way all mean the same', async ({ page }) => {
  const qty = page.locator(tid('line-qty')).nth(0);
  const price = page.locator(tid('line-price')).nth(0);
  const total = page.locator(tid('line-total')).nth(0);
  await qty.fill('1');
  for (const v of ['1.234,50', '1234,5', '1234.50', '1,234.50', '1234,50', '1 234,50']) {
    await price.fill(v);
    await expect(total).toHaveText('1.234,50 €');
  }
  await price.fill('1.234');            // lone dot with 3 digits = German thousands
  await expect(total).toHaveText('1.234,00 €');
  await price.fill('-15,00');
  await expect(total).toHaveText('-15,00 €');
  await qty.fill('2,5');
  await price.fill('4');
  await expect(total).toHaveText('10,00 €');
});

test('something that is no number is marked and counts as 0 until fixed', async ({ page }) => {
  const line = page.locator(tid('line')).nth(0);
  const price = line.locator(tid('line-price'));
  await price.fill('keine Zahl');
  await expect(line.locator(tid('line-total'))).toHaveText('0,00 €');
  await expect(price).toHaveClass(/invalid/);
  await expect(line.locator('.f-price .err')).toBeVisible();
  await expect(line.locator('.f-price .err')).not.toHaveText('');
  await expect(page.locator(tid('sum-lines'))).toHaveText('223,90 €'); // 445,90 − 222,00
  const qty = line.locator(tid('line-qty'));
  await qty.fill('xx');
  await expect(qty).toHaveClass(/invalid/);
  await expect(line.locator(tid('line-total'))).toHaveText('0,00 €');
  await price.fill('18,50');
  await expect(line.locator(tid('line-total'))).toHaveText('0,00 €');  // qty still broken
  await qty.fill('12');
  await expect(line.locator(tid('line-total'))).toHaveText('222,00 €');
  await expect(price).not.toHaveClass(/invalid/);
  await expect(page.locator(tid('sum-lines'))).toHaveText('445,90 €');
});

test('line total is qty × price rounded to the cent, half a cent up away from zero', async ({ page }) => {
  const qty = page.locator(tid('line-qty')).nth(0);
  const price = page.locator(tid('line-price')).nth(0);
  const total = page.locator(tid('line-total')).nth(0);
  await qty.fill('1');
  await price.fill('10,005');
  await expect(total).toHaveText('10,01 €');
  await price.fill('10,004');
  await expect(total).toHaveText('10,00 €');
  await price.fill('-10,005');
  await expect(total).toHaveText('-10,01 €');
  await qty.fill('0,125');
  await price.fill('1');
  await expect(total).toHaveText('0,13 €');
  await price.fill('-1');
  await expect(total).toHaveText('-0,13 €');
});

test('discount: each rate\'s discounted net is rounded to the cent, VAT from that net', async ({ page }) => {
  await page.locator(tid('discount')).fill('15');
  await page.locator(tid('line-qty')).nth(0).fill('1');
  await page.locator(tid('line-price')).nth(0).fill('0,10');
  await page.locator(tid('line-vat')).nth(0).selectOption('19');
  for (let i = 0; i < 3; i++) await page.locator(tid('line-remove')).last().click();
  await expect(page.locator(tid('line'))).toHaveCount(1);
  // 0,10 − 15% = 0,085 → discounted net rounded to 0,09; VAT 0,09 × 19% = 0,0171 → 0,02
  await expect(page.locator(tid('sum-lines'))).toHaveText('0,10 €');
  await expect(page.locator(tid('sum-discount'))).toHaveText('-0,01 €');
  await expect(page.locator(tid('net-19'))).toHaveText('0,09 €');
  await expect(page.locator(tid('vat-19'))).toHaveText('0,02 €');
  await expect(page.locator(tid('net-7'))).toHaveText('0,00 €');
  await expect(page.locator(tid('total'))).toHaveText('0,11 €');
});

test('VAT is worked out once per rate, not line by line', async ({ page }) => {
  await page.locator(tid('line-qty')).nth(0).fill('0,125');
  await page.locator(tid('line-price')).nth(0).fill('1');
  await page.locator(tid('line-copy')).nth(0).click();   // second 0,125 € line, 19%
  await page.locator(tid('line-remove')).nth(3).click();
  await page.locator(tid('line-remove')).nth(2).click();
  await expect(page.locator(tid('line'))).toHaveCount(2);
  await expect(page.locator(tid('sum-lines'))).toHaveText('0,26 €');  // 0,13 + 0,13
  await expect(page.locator(tid('net-19'))).toHaveText('0,26 €');
  await expect(page.locator(tid('vat-19'))).toHaveText('0,05 €');     // 0,26×19%=0,0494; per line would be 0,04
  await expect(page.locator(tid('total'))).toHaveText('0,31 €');
});

test('a 0 % VAT line flows into net-0 without VAT', async ({ page }) => {
  await page.locator(tid('line-qty')).nth(0).fill('2');
  await page.locator(tid('line-price')).nth(0).fill('5,00');
  await page.locator(tid('line-vat')).nth(0).selectOption('0');
  await expect(page.locator(tid('line-total')).nth(0)).toHaveText('10,00 €');
  await expect(page.locator(tid('net-0'))).toHaveText('10,00 €');
  await expect(page.locator(tid('vat-0'))).toHaveText('0,00 €');
  await expect(page.locator(tid('sum-lines'))).toHaveText('233,90 €');
});

test('lines can be added, copied and removed', async ({ page }) => {
  await page.locator(tid('add-line')).click();
  await expect(page.locator(tid('line'))).toHaveCount(5);
  await page.locator(tid('line-copy')).nth(0).click();
  await expect(page.locator(tid('line'))).toHaveCount(6);
  await expect(page.locator(tid('line-text')).nth(1)).toHaveValue(/Keramiktasse/);
  await expect(page.locator(tid('line-total')).nth(1)).toHaveText('222,00 €');
  await page.locator(tid('line-remove')).nth(0).click();
  await expect(page.locator(tid('line'))).toHaveCount(5);
  await expect(page.locator(tid('line-text')).nth(0)).toHaveValue(/Keramiktasse/); // the copy remains
});

test('lines can be moved by dragging the handle with the mouse', async ({ page }) => {
  const lines = page.locator(tid('line'));
  await lines.nth(0).locator(tid('line-handle'))
    .dragTo(lines.nth(2), { targetPosition: { x: 300, y: 80 } }); // drop onto lower half of 3rd line
  await expect(page.locator(tid('line-text')).nth(0)).toHaveValue(/Schälchen/);
  await expect(page.locator(tid('line-text')).nth(1)).toHaveValue(/Honigtöpfchen/);
  await expect(page.locator(tid('line-text')).nth(2)).toHaveValue(/Keramiktasse/);
  await expect(page.locator(tid('line-text')).nth(3)).toHaveValue(/Gutschrift/);
  await expect(page.locator(tid('line-total')).nth(2)).toHaveText('222,00 €'); // total moved with the line
  await expect(page.locator(tid('sum-lines'))).toHaveText('445,90 €');
});

test('undo and redo for line edits, removal and discount', async ({ page }) => {
  const undo = page.locator(tid('undo'));
  const redo = page.locator(tid('redo'));
  await expect(undo).toBeDisabled();
  await expect(redo).toBeDisabled();

  await page.locator(tid('line-text')).nth(0).fill('Geänderte Tasse');
  await page.waitForTimeout(600);            // typed text is committed debounced
  await undo.click();
  await expect(page.locator(tid('line-text')).nth(0)).toHaveValue(/Keramiktasse/);
  await redo.click();
  await expect(page.locator(tid('line-text')).nth(0)).toHaveValue('Geänderte Tasse');

  const disc = page.locator(tid('discount'));
  await disc.fill('5');
  await expect(page.locator(tid('sum-discount'))).not.toHaveText('-8,92 €');
  await page.waitForTimeout(600);
  await undo.click();
  await expect(disc).toHaveValue('2');
  await expect(page.locator(tid('sum-discount'))).toHaveText('-8,92 €');
  await redo.click();
  await expect(disc).toHaveValue('5');

  await page.locator(tid('line-remove')).last().click();
  await expect(page.locator(tid('line'))).toHaveCount(3);
  await undo.click();
  await expect(page.locator(tid('line'))).toHaveCount(4);
  await redo.click();
  await expect(page.locator(tid('line'))).toHaveCount(3);
});

test('everything survives a reload (localStorage)', async ({ page }) => {
  await page.locator(tid('line-text')).nth(0).fill('Bestellte Ware bleibt');
  await page.locator(tid('discount')).fill('3');
  await page.locator(tid('term-days')).fill('21');
  await page.locator(tid('skonto-days')).fill('10');
  await page.locator(tid('invoice-date')).fill('2031-03-05');
  await page.waitForTimeout(600);
  await page.reload();
  await expect(page.locator(tid('line-text')).nth(0)).toHaveValue('Bestellte Ware bleibt');
  await expect(page.locator(tid('discount'))).toHaveValue('3');
  await expect(page.locator(tid('term-days'))).toHaveValue('21');
  await expect(page.locator(tid('skonto-days'))).toHaveValue('10');
  await expect(page.locator(tid('invoice-date'))).toHaveValue('2031-03-05');
  await expect(page.locator(tid('due-date'))).toHaveAttribute('data-date', addDays('2031-03-05', 21));
  await expect(page.locator(tid('skonto-date'))).toHaveAttribute('data-date', addDays('2031-03-05', 10));
  await expect(page.locator(tid('invoice-number'))).toHaveText(/^\d{4}-0001$/);
});

test('new invoice: keeps sender and terms, empties the rest, raises the number', async ({ page }) => {
  await page.locator('#f-sender').fill('Atelier Ton & Form\nMusterweg 1');
  await page.locator(tid('term-days')).fill('21');
  await page.locator(tid('skonto-percent')).fill('3');
  await page.locator(tid('skonto-days')).fill('10');
  await page.locator('#f-recipient').fill('Kunde XY');
  await page.locator(tid('new-invoice')).click();
  const y = new Date().getFullYear();
  await expect(page.locator(tid('invoice-number'))).toHaveText(`${y}-0002`);
  await expect(page.locator('#f-sender')).toHaveValue('Atelier Ton & Form\nMusterweg 1');
  await expect(page.locator(tid('term-days'))).toHaveValue('21');
  await expect(page.locator(tid('skonto-percent'))).toHaveValue('3');
  await expect(page.locator(tid('skonto-days'))).toHaveValue('10');
  await expect(page.locator('#f-recipient')).toHaveValue('');
  await expect(page.locator(tid('discount'))).toHaveValue('');
  await expect(page.locator(tid('invoice-date'))).toHaveValue(todayISO());
  await expect(page.locator(tid('line'))).toHaveCount(1);
  await expect(page.locator(tid('line-text')).nth(0)).toHaveValue('');
  await expect(page.locator(tid('line-total')).nth(0)).toHaveText('0,00 €');
  await expect(page.locator(tid('total'))).toHaveText('0,00 €');

  // invoice date in a new year: counting starts again at 0001
  await page.locator(tid('invoice-date')).fill('2031-06-15');
  await page.locator(tid('new-invoice')).click();
  await expect(page.locator(tid('invoice-number'))).toHaveText('2031-0001');
});

test('Skonto and payment term: the invoice date itself is day 0', async ({ page }) => {
  await page.locator(tid('invoice-date')).fill('2031-03-05');
  await page.locator(tid('term-days')).fill('0');
  await page.locator(tid('skonto-days')).fill('0');
  await page.locator(tid('skonto-percent')).fill('0');
  await expect(page.locator(tid('due-date'))).toHaveAttribute('data-date', '2031-03-05');
  await expect(page.locator(tid('skonto-date'))).toHaveAttribute('data-date', '2031-03-05');
  await expect(page.locator(tid('skonto-amount'))).toHaveText('509,48 €'); // 0 % Skonto = full total
  await page.locator(tid('skonto-days')).fill('14');
  await page.locator(tid('term-days')).fill('30');
  await expect(page.locator(tid('due-date'))).toHaveAttribute('data-date', '2031-04-04');
  await expect(page.locator(tid('skonto-date'))).toHaveAttribute('data-date', '2031-03-19');
});

test('typed text is never run as HTML', async ({ page }) => {
  const evil = '<img src=x onerror="window.__pwned=1"><b>bold</b>';
  await page.locator(tid('line-text')).nth(0).fill(evil);
  await page.locator('#f-sender').fill(evil);
  await page.waitForTimeout(150);
  await expect(page.locator('#sheet')).toContainText('<img src=x onerror="window.__pwned=1">');
  await expect(page.locator('#sheet')).toContainText('<b>bold</b>');
  await expect(page.locator('img')).toHaveCount(0);
  expect(await page.evaluate(() => window.__pwned)).toBeUndefined();
});

test('at 375 px the columns stack and the page never scrolls sideways', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 800 });
  const scrollW = await page.evaluate(() => document.documentElement.scrollWidth);
  expect(scrollW).toBeLessThanOrEqual(375);
  const form = await page.locator('.col-form').boundingBox();
  const sheet = await page.locator('#sheet').boundingBox();
  expect(sheet.y).toBeGreaterThanOrEqual(form.y + form.height - 1);
  expect(sheet.x).toBeGreaterThanOrEqual(0);
});

test('printing: only the white sheet, no buttons, no inputs', async ({ page }) => {
  await page.emulateMedia({ media: 'print' });
  await expect(page.locator('.col-form')).toBeHidden();
  await expect(page.locator('.toolbar')).toBeHidden();
  await expect(page.locator('#sheet')).toBeVisible();
  const bg = await page.locator('#sheet').evaluate((n) => getComputedStyle(n).backgroundColor);
  expect(bg).toBe('rgb(255, 255, 255)');
  const anyVisibleControls = await page.evaluate(() =>
    [...document.querySelectorAll('input, textarea, select, button')]
      .some((n) => getComputedStyle(n).display !== 'none'));
  expect(anyVisibleControls).toBe(false);
  await page.emulateMedia({ media: null });
});
