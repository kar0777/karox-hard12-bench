function parseDE(text) {
  const s = (text || '').trim();
  const m = /^([-−])?(\d{1,3}(?:\.\d{3})*),(\d{2})[\s\u00a0\u202f]€$/.exec(s);
  if (!m) throw new Error(`Expected German euro amount (e.g. "1.234,50 €"), got: "${s}"`);
  const cents = Number(m[2].replace(/\./g, '') + m[3]);
  return m[1] ? -cents : cents;
}

async function readVisibleCents(locator) {
  if ((await locator.count()) === 0) return 0;
  if (!(await locator.first().isVisible())) return 0;
  return parseDE(await locator.first().textContent());
}

async function clearLines(page) {
  const lines = page.locator('[data-testid="line"]');
  while ((await lines.count()) > 0) {
    await lines.first().locator('[data-testid="line-remove"]').click();
  }
  await page.locator('[data-testid="discount"]').fill('0');
}

async function setLines(page, items, discount = '0') {
  await clearLines(page);
  await page.locator('[data-testid="discount"]').fill(String(discount));
  const lines = page.locator('[data-testid="line"]');
  for (let i = 0; i < items.length; i++) {
    await page.locator('[data-testid="add-line"]').click();
    const row = lines.nth(i);
    if (items[i].text !== undefined) {
      await row.locator('[data-testid="line-text"]').fill(String(items[i].text));
    }
    if (items[i].qty !== undefined) {
      await row.locator('[data-testid="line-qty"]').fill(String(items[i].qty));
    }
    if (items[i].price !== undefined) {
      await row.locator('[data-testid="line-price"]').fill(String(items[i].price));
    }
    if (items[i].vat !== undefined) {
      await row.locator('[data-testid="line-vat"]').selectOption(String(items[i].vat));
    }
  }
}

async function checkPartsAddUp(page) {
  const lines = page.locator('[data-testid="line"]');
  const count = await lines.count();
  let sumOfLines = 0;
  for (let i = 0; i < count; i++) {
    sumOfLines += parseDE(await lines.nth(i).locator('[data-testid="line-total"]').textContent());
  }
  const sumLines = parseDE(await page.locator('[data-testid="sum-lines"]').textContent());
  expect(sumLines).toBe(sumOfLines);

  const sumDiscount = await readVisibleCents(page.locator('[data-testid="sum-discount"]'));
  const net19 = await readVisibleCents(page.locator('[data-testid="net-19"]'));
  const vat19 = await readVisibleCents(page.locator('[data-testid="vat-19"]'));
  const net7 = await readVisibleCents(page.locator('[data-testid="net-7"]'));
  const vat7 = await readVisibleCents(page.locator('[data-testid="vat-7"]'));
  const net0 = await readVisibleCents(page.locator('[data-testid="net-0"]'));
  const total = parseDE(await page.locator('[data-testid="total"]').textContent());

  const netSum = net19 + net7 + net0;
  expect([sumLines - Math.abs(sumDiscount), sumLines + Math.abs(sumDiscount)]).toContain(netSum);
  expect(netSum + vat19 + vat7).toBe(total);
}

async function dragLineByHandle(page, fromIndex, toIndex) {
  const lines = page.locator('[data-testid="line"]');
  await lines.nth(fromIndex).scrollIntoViewIfNeeded();
  await lines.nth(toIndex).scrollIntoViewIfNeeded();
  const handleBox = await lines.nth(fromIndex).locator('[data-testid="line-handle"]').boundingBox();
  const targetBox = await lines.nth(toIndex).boundingBox();
  expect(handleBox).not.toBeNull();
  expect(targetBox).not.toBeNull();
  const sx = handleBox.x + handleBox.width / 2;
  const sy = handleBox.y + handleBox.height / 2;
  const tx = targetBox.x + targetBox.width / 2;
  const ty = fromIndex < toIndex
    ? targetBox.y + targetBox.height * 0.8
    : targetBox.y + targetBox.height * 0.2;
  await page.mouse.move(sx, sy);
  await page.mouse.down();
  await page.mouse.move(sx, sy + (fromIndex < toIndex ? 6 : -6), { steps: 3 });
  await page.mouse.move(tx, ty, { steps: 15 });
  await page.mouse.up();
}

async function getLineTexts(page) {
  const lines = page.locator('[data-testid="line"]');
  const n = await lines.count();
  const out = [];
  for (let i = 0; i < n; i++) {
    out.push(await lines.nth(i).locator('[data-testid="line-text"]').inputValue());
  }
  return out;
}

async function checkContrastAA(page) {
  return page.evaluate(() => {
    const parseColor = (str) => {
      const m = /rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)(?:\s*,\s*([\d.]+))?\s*\)/.exec(str || '');
      if (!m) return null;
      return [Number(m[1]), Number(m[2]), Number(m[3]), m[4] === undefined ? 1 : Number(m[4])];
    };
    const composite = (fg, bg) => {
      const a = fg[3];
      return [
        fg[0] * a + bg[0] * (1 - a),
        fg[1] * a + bg[1] * (1 - a),
        fg[2] * a + bg[2] * (1 - a),
        1
      ];
    };
    const lin = (c) => {
      const s = c / 255;
      return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
    };
    const lum = ([r, g, b]) => 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
    const contrast = (c1, c2) => {
      const l1 = lum(c1), l2 = lum(c2);
      return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
    };
    const getBg = (el) => {
      const layers = [];
      let cur = el;
      while (cur && cur.nodeType === 1) {
        const c = parseColor(getComputedStyle(cur).backgroundColor);
        if (c && c[3] > 0) layers.push(c);
        cur = cur.parentElement;
      }
      let bg = [255, 255, 255, 1];
      for (let i = layers.length - 1; i >= 0; i--) {
        bg = composite(layers[i], bg);
      }
      return bg;
    };

    const failures = [];
    const skipTags = new Set(['SCRIPT', 'STYLE', 'OPTION', 'SVG', 'PATH', 'CIRCLE', 'RECT', 'BR', 'HR', 'META', 'LINK', 'TITLE']);
    for (const el of document.querySelectorAll('*')) {
      if (skipTags.has(el.tagName) || el.closest('svg')) continue;
      if (el.matches(':disabled')) continue;
      const st = getComputedStyle(el);
      if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) === 0) continue;
      const rect = el.getBoundingClientRect();
      if (rect.width === 0 || rect.height === 0) continue;

      const isControl = el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.tagName === 'SELECT';
      const hasDirectText = Array.from(el.childNodes).some(
        (n) => n.nodeType === 3 && n.nodeValue.trim().length > 0
      );
      if (!isControl && !hasDirectText) continue;
      if (isControl && !el.value) continue;

      const bg = getBg(el);
      const fgRaw = parseColor(st.color);
      if (!fgRaw) continue;
      const fg = fgRaw[3] < 1 ? composite(fgRaw, bg) : fgRaw;
      const size = parseFloat(st.fontSize) || 16;
      const weight = parseInt(st.fontWeight, 10) || 400;
      const minRatio = (size >= 24 || (size >= 18.66 && weight >= 700)) ? 3.0 : 4.5;
      const ratio = contrast(fg, bg);
      if (ratio < minRatio) {
        failures.push({
          tag: el.tagName,
          testid: el.getAttribute('data-testid') || '',
          text: (isControl ? el.value : el.textContent).trim().slice(0, 40),
          ratio: Number(ratio.toFixed(2)),
          minRatio,
          fg: st.color,
          bg: `rgb(${bg.slice(0, 3).map(Math.round).join(', ')})`
        });
      }
    }
    return failures;
  });
}

test('first start shows 4-line example with valid German amounts, VAT select, dates and no errors', async ({ page }) => {
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));

  const lines = page.locator('[data-testid="line"]');
  await expect(lines).toHaveCount(4);

  for (let i = 0; i < 4; i++) {
    const row = lines.nth(i);
    const text = (await row.locator('[data-testid="line-text"]').inputValue()).trim();
    expect(text.length).toBeGreaterThan(0);
    const vatSelect = row.locator('[data-testid="line-vat"]');
    const options = await vatSelect.locator('option').evaluateAll((opts) => opts.map((o) => o.value));
    expect(options.sort()).toEqual(['0', '19', '7']);
    expect(['19', '7', '0']).toContain(await vatSelect.inputValue());
    parseDE(await row.locator('[data-testid="line-total"]').textContent());
  }

  const invDate = await page.locator('[data-testid="invoice-date"]').inputValue();
  expect(invDate).toMatch(/^\d{4}-\d{2}-\d{2}$/);
  const invNum = (await page.locator('[data-testid="invoice-number"]').textContent()).trim();
  expect(invNum).toBe(`${invDate.slice(0, 4)}-0001`);

  await expect(page.locator('[data-testid="due-date"]')).toHaveAttribute('data-date', /^\d{4}-\d{2}-\d{2}$/);
  await expect(page.locator('[data-testid="skonto-date"]')).toHaveAttribute('data-date', /^\d{4}-\d{2}-\d{2}$/);
  parseDE(await page.locator('[data-testid="skonto-amount"]').textContent());

  await checkPartsAddUp(page);
  expect(errors).toEqual([]);
});

test('add, copy, and remove lines update rows and totals accurately', async ({ page }) => {
  await setLines(page, [
    { text: 'Arbeit', qty: '2', price: '50,00', vat: '19' },
    { text: 'Material', qty: '1', price: '30,00', vat: '7' }
  ]);
  const lines = page.locator('[data-testid="line"]');
  await expect(lines).toHaveCount(2);
  expect(parseDE(await page.locator('[data-testid="sum-lines"]').textContent())).toBe(13000);

  // Add a line
  await page.locator('[data-testid="add-line"]').click();
  await expect(lines).toHaveCount(3);
  await lines.nth(2).locator('[data-testid="line-text"]').fill('Anfahrt');
  await lines.nth(2).locator('[data-testid="line-qty"]').fill('1');
  await lines.nth(2).locator('[data-testid="line-price"]').fill('20,00');
  await lines.nth(2).locator('[data-testid="line-vat"]').selectOption('0');
  expect(parseDE(await lines.nth(2).locator('[data-testid="line-total"]').textContent())).toBe(2000);
  expect(parseDE(await page.locator('[data-testid="sum-lines"]').textContent())).toBe(15000);

  // Copy line 0 and verify independence from original
  await lines.nth(0).locator('[data-testid="line-copy"]').click();
  await expect(lines).toHaveCount(4);
  expect(await lines.nth(1).locator('[data-testid="line-text"]').inputValue()).toBe('Arbeit');
  expect(await lines.nth(1).locator('[data-testid="line-vat"]').inputValue()).toBe('19');
  expect(parseDE(await lines.nth(1).locator('[data-testid="line-total"]').textContent())).toBe(10000);
  expect(parseDE(await page.locator('[data-testid="sum-lines"]').textContent())).toBe(25000);

  await lines.nth(1).locator('[data-testid="line-text"]').fill('Arbeit Kopie');
  expect(await lines.nth(0).locator('[data-testid="line-text"]').inputValue()).toBe('Arbeit');

  // Remove line 1 (the copy)
  await lines.nth(1).locator('[data-testid="line-remove"]').click();
  await expect(lines).toHaveCount(3);
  expect(await getLineTexts(page)).toEqual(['Arbeit', 'Material', 'Anfahrt']);
  expect(parseDE(await page.locator('[data-testid="sum-lines"]').textContent())).toBe(15000);

  // Removing all lines yields 0,00 € without crashing
  await clearLines(page);
  await expect(lines).toHaveCount(0);
  expect(parseDE(await page.locator('[data-testid="sum-lines"]').textContent())).toBe(0);
  expect(parseDE(await page.locator('[data-testid="total"]').textContent())).toBe(0);
});

test('reorder lines by dragging line-handle with mouse and persist order on reload', async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 1200 });
  await setLines(page, [
    { text: 'Pos A', qty: '1', price: '10,00', vat: '19' },
    { text: 'Pos B', qty: '1', price: '20,00', vat: '19' },
    { text: 'Pos C', qty: '1', price: '30,00', vat: '7' },
    { text: 'Pos D', qty: '1', price: '40,00', vat: '0' }
  ]);
  const initialTotal = parseDE(await page.locator('[data-testid="total"]').textContent());

  // Drag first line to last position
  await dragLineByHandle(page, 0, 3);
  expect(await getLineTexts(page)).toEqual(['Pos B', 'Pos C', 'Pos D', 'Pos A']);
  expect(parseDE(await page.locator('[data-testid="total"]').textContent())).toBe(initialTotal);

  // Drag last line back to first position
  await dragLineByHandle(page, 3, 0);
  expect(await getLineTexts(page)).toEqual(['Pos A', 'Pos B', 'Pos C', 'Pos D']);

  // Drag middle line and verify reload persistence
  await dragLineByHandle(page, 2, 0);
  expect(await getLineTexts(page)).toEqual(['Pos C', 'Pos A', 'Pos B', 'Pos D']);
  await page.reload();
  expect(await getLineTexts(page)).toEqual(['Pos C', 'Pos A', 'Pos B', 'Pos D']);
  expect(parseDE(await page.locator('[data-testid="total"]').textContent())).toBe(initialTotal);
});

test('number parsing supports German and English formats and quantities up to 3 decimals', async ({ page }) => {
  await setLines(page, [
    { text: 'DE full', qty: '1', price: '1.234,50', vat: '0' },
    { text: 'DE short', qty: '1', price: '1234,5', vat: '0' },
    { text: 'EN plain', qty: '1', price: '1234.50', vat: '0' },
    { text: 'EN grouped', qty: '1', price: '1,234.50', vat: '0' },
    { text: 'Qty 3 dec DE', qty: '0,125', price: '8,00', vat: '0' },
    { text: 'Qty 3 dec EN', qty: '0.125', price: '8.00', vat: '0' },
    { text: 'Qty 3 dec mixed', qty: '1,375', price: '10,00', vat: '0' },
    { text: 'Large qty x price', qty: '2,5', price: '1.234,50', vat: '0' }
  ]);

  const lines = page.locator('[data-testid="line"]');
  for (let i = 0; i < 4; i++) {
    expect(parseDE(await lines.nth(i).locator('[data-testid="line-total"]').textContent())).toBe(123450);
  }
  expect(parseDE(await lines.nth(4).locator('[data-testid="line-total"]').textContent())).toBe(100);
  expect(parseDE(await lines.nth(5).locator('[data-testid="line-total"]').textContent())).toBe(100);
  expect(parseDE(await lines.nth(6).locator('[data-testid="line-total"]').textContent())).toBe(1375);
  expect(parseDE(await lines.nth(7).locator('[data-testid="line-total"]').textContent())).toBe(308625);

  // Fractional discount and skonto in both German and English format
  await setLines(page, [{ text: 'Base', qty: '1', price: '100,00', vat: '0' }], '2,5');
  expect(parseDE(await page.locator('[data-testid="net-0"]').textContent())).toBe(9750);
  await page.locator('[data-testid="discount"]').fill('2.5');
  expect(parseDE(await page.locator('[data-testid="net-0"]').textContent())).toBe(9750);

  await page.locator('[data-testid="skonto-percent"]').fill('2,5');
  await page.locator('[data-testid="skonto-days"]').fill('10');
  expect(parseDE(await page.locator('[data-testid="skonto-amount"]').textContent())).toBe(9506);
  await page.locator('[data-testid="skonto-percent"]').fill('2.5');
  expect(parseDE(await page.locator('[data-testid="skonto-amount"]').textContent())).toBe(9506);
});

test('non-numbers are marked in plain words at the field and count as 0 until fixed', async ({ page }) => {
  await setLines(page, [
    { text: 'Gültig', qty: '2', price: '50,00', vat: '19' },
    { text: 'Testzeile', qty: '3', price: '10,00', vat: '19' }
  ]);
  const line = page.locator('[data-testid="line"]').nth(1);
  const validLineText = await line.innerText();

  for (const bad of ['abc', '12,34x', '1..2', '--5']) {
    await line.locator('[data-testid="line-qty"]').fill(bad);
    expect(parseDE(await line.locator('[data-testid="line-total"]').textContent())).toBe(0);
    expect(parseDE(await page.locator('[data-testid="sum-lines"]').textContent())).toBe(10000);
    expect(parseDE(await page.locator('[data-testid="net-19"]').textContent())).toBe(10000);
    const badText = await line.innerText();
    expect(badText).not.toBe(validLineText);
    const addedText = badText.replace(validLineText, '').trim();
    expect(addedText).toMatch(/[A-Za-zÄÖÜäöüß]{3,}/);
  }

  // Fixing qty clears error and restores totals
  await line.locator('[data-testid="line-qty"]').fill('3');
  expect(parseDE(await line.locator('[data-testid="line-total"]').textContent())).toBe(3000);
  expect(parseDE(await page.locator('[data-testid="sum-lines"]').textContent())).toBe(13000);
  expect(await line.innerText()).toBe(validLineText);

  // Invalid price marks error and line counts as 0
  await line.locator('[data-testid="line-price"]').fill('kein preis');
  expect(parseDE(await line.locator('[data-testid="line-total"]').textContent())).toBe(0);
  expect(parseDE(await page.locator('[data-testid="sum-lines"]').textContent())).toBe(10000);
  expect(await line.innerText()).not.toBe(validLineText);

  // Fix price
  await line.locator('[data-testid="line-price"]').fill('10,00');
  expect(parseDE(await line.locator('[data-testid="line-total"]').textContent())).toBe(3000);
  expect(await line.innerText()).toBe(validLineText);

  // Invalid discount marks error in plain words and counts as 0%
  const discField = page.locator('[data-testid="discount"]').locator('..');
  const validDiscText = await discField.innerText();
  await page.locator('[data-testid="discount"]').fill('xyz');
  expect(parseDE(await page.locator('[data-testid="net-19"]').textContent())).toBe(13000);
  expect(await discField.innerText()).not.toBe(validDiscText);
  await page.locator('[data-testid="discount"]').fill('0');
  expect(await discField.innerText()).toBe(validDiscText);
});

test('line totals round half a cent up (away from zero) for positive, negative and float edge cases', async ({ page }) => {
  await setLines(page, [
    { text: '+0.005', qty: '1', price: '0,005', vat: '0' },
    { text: '+0.015', qty: '1', price: '0,015', vat: '0' },
    { text: '+0.025', qty: '1', price: '0,025', vat: '0' },
    { text: '0.5 x 0.05', qty: '0,5', price: '0,05', vat: '0' },
    { text: '+1.005 float trap', qty: '1', price: '1,005', vat: '0' },
    { text: '1.15 x 100 float trap', qty: '1,15', price: '100', vat: '0' },
    { text: '-0.005', qty: '1', price: '-0,005', vat: '0' },
    { text: '-0.025', qty: '0,5', price: '-0,05', vat: '0' },
    { text: '-0.015', qty: '0,125', price: '-0,12', vat: '0' }
  ]);

  const expected = [1, 2, 3, 3, 101, 11500, -1, -3, -2];
  const lines = page.locator('[data-testid="line"]');
  for (let i = 0; i < expected.length; i++) {
    expect(parseDE(await lines.nth(i).locator('[data-testid="line-total"]').textContent())).toBe(expected[i]);
  }
  expect(parseDE(await page.locator('[data-testid="sum-lines"]').textContent())).toBe(11604);
  expect(parseDE(await page.locator('[data-testid="total"]').textContent())).toBe(11604);
});

test('VAT is calculated per rate (not line by line), credits lower their own rate, unused rates are omitted', async ({ page }) => {
  // 3 x 1,02 € at 19% -> line-by-line VAT would be 3*0,19 = 0,57 €; per-rate is round(3,06*0.19) = 0,58 €
  // 3 x 1,06 € at 7%  -> line-by-line VAT would be 3*0,07 = 0,21 €; per-rate is round(3,18*0.07) = 0,22 €
  await setLines(page, [
    { text: 'A1', qty: '1', price: '1,02', vat: '19' },
    { text: 'A2', qty: '1', price: '1,02', vat: '19' },
    { text: 'A3', qty: '1', price: '1,02', vat: '19' },
    { text: 'B1', qty: '1', price: '1,06', vat: '7' },
    { text: 'B2', qty: '1', price: '1,06', vat: '7' },
    { text: 'B3', qty: '1', price: '1,06', vat: '7' }
  ]);
  expect(parseDE(await page.locator('[data-testid="sum-lines"]').textContent())).toBe(624);
  expect(parseDE(await page.locator('[data-testid="net-19"]').textContent())).toBe(306);
  expect(parseDE(await page.locator('[data-testid="vat-19"]').textContent())).toBe(58);
  expect(parseDE(await page.locator('[data-testid="net-7"]').textContent())).toBe(318);
  expect(parseDE(await page.locator('[data-testid="vat-7"]').textContent())).toBe(22);
  await expect(page.locator('[data-testid="net-0"]')).toBeHidden();
  expect(parseDE(await page.locator('[data-testid="total"]').textContent())).toBe(704);

  // Credit lowers only its own rate; unused rates hidden
  await setLines(page, [
    { text: 'Leistung', qty: '1', price: '100,00', vat: '19' },
    { text: 'Gutschrift', qty: '1', price: '-25,00', vat: '19' }
  ]);
  expect(parseDE(await page.locator('[data-testid="net-19"]').textContent())).toBe(7500);
  expect(parseDE(await page.locator('[data-testid="vat-19"]').textContent())).toBe(1425);
  await expect(page.locator('[data-testid="net-7"]')).toBeHidden();
  await expect(page.locator('[data-testid="vat-7"]')).toBeHidden();
  await expect(page.locator('[data-testid="net-0"]')).toBeHidden();
  expect(parseDE(await page.locator('[data-testid="total"]').textContent())).toBe(8925);

  // VAT half-cent rounding away from zero (positive and negative net)
  await setLines(page, [{ text: 'Half VAT +', qty: '1', price: '1,50', vat: '19' }]);
  expect(parseDE(await page.locator('[data-testid="vat-19"]').textContent())).toBe(29);
  expect(parseDE(await page.locator('[data-testid="total"]').textContent())).toBe(179);

  await setLines(page, [{ text: 'Half VAT -', qty: '1', price: '-1,50', vat: '19' }]);
  expect(parseDE(await page.locator('[data-testid="net-19"]').textContent())).toBe(-150);
  expect(parseDE(await page.locator('[data-testid="vat-19"]').textContent())).toBe(-29);
  expect(parseDE(await page.locator('[data-testid="total"]').textContent())).toBe(-179);
});

test('whole-invoice discount lowers each VAT rate net, rounds per rate, and parts always add up to the cent', async ({ page }) => {
  // 19%: 25,00 - 5,00 = 20,00 -> -10% => 18,00 (disc 2,00), VAT 19% = 3,42
  // 7%:  14,34 -> -10% => 12,906 -> 12,91 (disc 1,43), VAT 7% = 0,9037 -> 0,90
  // 0%:  10,34 -> -10% => 9,306 -> 9,31 (disc 1,03)
  // Sum lines = 44,68; total discount = 4,46 (not round(44,68*10%)=4,47!); total = 44,54
  await setLines(page, [
    { text: 'Hauptleistung', qty: '2,5', price: '10,00', vat: '19' },
    { text: 'Gutschrift', qty: '1', price: '-5,00', vat: '19' },
    { text: 'Ermäßigt', qty: '3', price: '4,78', vat: '7' },
    { text: 'Steuerfrei', qty: '1', price: '10,34', vat: '0' }
  ], '10');

  expect(parseDE(await page.locator('[data-testid="sum-lines"]').textContent())).toBe(4468);
  expect(Math.abs(parseDE(await page.locator('[data-testid="sum-discount"]').textContent()))).toBe(446);
  expect(parseDE(await page.locator('[data-testid="net-19"]').textContent())).toBe(1800);
  expect(parseDE(await page.locator('[data-testid="vat-19"]').textContent())).toBe(342);
  expect(parseDE(await page.locator('[data-testid="net-7"]').textContent())).toBe(1291);
  expect(parseDE(await page.locator('[data-testid="vat-7"]').textContent())).toBe(90);
  expect(parseDE(await page.locator('[data-testid="net-0"]').textContent())).toBe(931);
  expect(parseDE(await page.locator('[data-testid="total"]').textContent())).toBe(4454);
  await checkPartsAddUp(page);

  // Stress-test fractional discount across all 3 rates so parts still add up to the cent
  await setLines(page, [
    { text: 'R19', qty: '1', price: '11,11', vat: '19' },
    { text: 'R7', qty: '1', price: '22,22', vat: '7' },
    { text: 'R0', qty: '1', price: '33,33', vat: '0' }
  ], '7,3');
  await checkPartsAddUp(page);
});

test('due date, Skonto date (invoice date is day 0), and Skonto amount including leap year, year-end and DST', async ({ page }) => {
  await setLines(page, [{ text: 'Werk', qty: '1', price: '100,00', vat: '19' }], '0');
  await page.locator('[data-testid="invoice-date"]').fill('2026-03-01');
  await page.locator('[data-testid="term-days"]').fill('30');
  await page.locator('[data-testid="skonto-percent"]').fill('2');
  await page.locator('[data-testid="skonto-days"]').fill('14');

  await expect(page.locator('[data-testid="due-date"]')).toHaveAttribute('data-date', '2026-03-31');
  await expect(page.locator('[data-testid="skonto-date"]')).toHaveAttribute('data-date', '2026-03-15');
  expect(parseDE(await page.locator('[data-testid="skonto-amount"]').textContent())).toBe(11662);

  // Day 0 = invoice date itself
  await page.locator('[data-testid="term-days"]').fill('0');
  await page.locator('[data-testid="skonto-days"]').fill('0');
  await expect(page.locator('[data-testid="due-date"]')).toHaveAttribute('data-date', '2026-03-01');
  await expect(page.locator('[data-testid="skonto-date"]')).toHaveAttribute('data-date', '2026-03-01');

  // Year boundary
  await page.locator('[data-testid="invoice-date"]').fill('2026-12-20');
  await page.locator('[data-testid="term-days"]').fill('30');
  await page.locator('[data-testid="skonto-days"]').fill('14');
  await expect(page.locator('[data-testid="due-date"]')).toHaveAttribute('data-date', '2027-01-19');
  await expect(page.locator('[data-testid="skonto-date"]')).toHaveAttribute('data-date', '2027-01-03');

  // Leap year (2028) vs non-leap year (2026)
  await page.locator('[data-testid="invoice-date"]').fill('2028-02-20');
  await expect(page.locator('[data-testid="skonto-date"]')).toHaveAttribute('data-date', '2028-03-05');
  await page.locator('[data-testid="invoice-date"]').fill('2026-02-20');
  await expect(page.locator('[data-testid="skonto-date"]')).toHaveAttribute('data-date', '2026-03-06');

  // DST transition crossing (Europe/Berlin switches late March)
  await page.locator('[data-testid="invoice-date"]').fill('2026-03-20');
  await expect(page.locator('[data-testid="skonto-date"]')).toHaveAttribute('data-date', '2026-04-03');
});

test('new invoice keeps sender and terms, empties rest, raises number, and resets at new year', async ({ page }) => {
  const sender = page.getByLabel(/absender|sender/i);
  const recipient = page.getByLabel(/empf[äa]nger|recipient/i);

  const startDate = await page.locator('[data-testid="invoice-date"]').inputValue();
  const startYear = Number(startDate.slice(0, 4));
  await expect(page.locator('[data-testid="invoice-number"]')).toHaveText(`${startYear}-0001`);

  await sender.fill('Schreinerei Eiche\nHolzweg 7');
  await recipient.fill('Kunde Alt\nMarkt 1');
  await page.locator('[data-testid="term-days"]').fill('45');
  await page.locator('[data-testid="skonto-percent"]').fill('3');
  await page.locator('[data-testid="skonto-days"]').fill('10');
  await page.locator('[data-testid="discount"]').fill('5');
  await page.locator('[data-testid="line"]').first().locator('[data-testid="line-text"]').fill('Alter Posten');

  // Same year -> increments to -0002
  await page.locator('[data-testid="new-invoice"]').click();
  await expect(page.locator('[data-testid="invoice-number"]')).toHaveText(`${startYear}-0002`);
  await expect(sender).toHaveValue('Schreinerei Eiche\nHolzweg 7');
  await expect(page.locator('[data-testid="term-days"]')).toHaveValue('45');
  await expect(page.locator('[data-testid="skonto-percent"]')).toHaveValue('3');
  await expect(page.locator('[data-testid="skonto-days"]')).toHaveValue('10');
  await expect(recipient).toHaveValue('');
  expect(parseDE(await page.locator('[data-testid="sum-lines"]').textContent())).toBe(0);
  expect(parseDE(await page.locator('[data-testid="total"]').textContent())).toBe(0);
  expect((await getLineTexts(page)).join('')).not.toContain('Alter Posten');

  // Same year again -> -0003
  await page.locator('[data-testid="new-invoice"]').click();
  await expect(page.locator('[data-testid="invoice-number"]')).toHaveText(`${startYear}-0003`);

  // New year by invoice date -> resets to nextYear-0001
  const nextYear = startYear + 1;
  await page.locator('[data-testid="invoice-date"]').fill(`${nextYear}-01-15`);
  await page.locator('[data-testid="new-invoice"]').click();
  await expect(page.locator('[data-testid="invoice-number"]')).toHaveText(`${nextYear}-0001`);

  // Subsequent invoice in that new year -> nextYear-0002
  await page.locator('[data-testid="invoice-date"]').fill(`${nextYear}-02-01`);
  await page.locator('[data-testid="new-invoice"]').click();
  await expect(page.locator('[data-testid="invoice-number"]')).toHaveText(`${nextYear}-0002`);

  // Persists across reload
  await page.reload();
  await expect(page.locator('[data-testid="invoice-number"]')).toHaveText(`${nextYear}-0002`);
  await expect(sender).toHaveValue('Schreinerei Eiche\nHolzweg 7');
  await expect(page.locator('[data-testid="term-days"]')).toHaveValue('45');
});

test('undo and redo cover every change of lines and discount including immediate undo after typing', async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 1200 });
  const undoBtn = page.locator('[data-testid="undo"]');
  const redoBtn = page.locator('[data-testid="redo"]');
  const lines = page.locator('[data-testid="line"]');

  await expect(undoBtn).toBeDisabled();
  await expect(redoBtn).toBeDisabled();

  // 1. Add line -> undo -> redo
  await page.locator('[data-testid="add-line"]').click();
  await expect(lines).toHaveCount(5);
  await expect(undoBtn).toBeEnabled();
  await undoBtn.click();
  await expect(lines).toHaveCount(4);
  await expect(redoBtn).toBeEnabled();
  await redoBtn.click();
  await expect(lines).toHaveCount(5);

  // 2. Immediate discount edit right after add-line -> undo must undo ONLY discount, not add-line
  const prevDiscount = await page.locator('[data-testid="discount"]').inputValue();
  await page.locator('[data-testid="discount"]').fill('15');
  await undoBtn.click();
  await expect(page.locator('[data-testid="discount"]')).toHaveValue(prevDiscount);
  await expect(lines).toHaveCount(5);
  await redoBtn.click();
  await expect(page.locator('[data-testid="discount"]')).toHaveValue('15');

  // 3. Edit text, qty, price, VAT -> each undoable and redoable immediately
  const row = lines.nth(4);
  await row.locator('[data-testid="line-text"]').fill('Schrank');
  await undoBtn.click();
  await expect(row.locator('[data-testid="line-text"]')).toHaveValue('');
  await redoBtn.click();
  await expect(row.locator('[data-testid="line-text"]')).toHaveValue('Schrank');

  await row.locator('[data-testid="line-qty"]').fill('4');
  await undoBtn.click();
  await expect(row.locator('[data-testid="line-qty"]')).toHaveValue('');
  await redoBtn.click();
  await expect(row.locator('[data-testid="line-qty"]')).toHaveValue('4');

  await row.locator('[data-testid="line-price"]').fill('25,00');
  expect(parseDE(await row.locator('[data-testid="line-total"]').textContent())).toBe(10000);
  await undoBtn.click();
  expect(parseDE(await row.locator('[data-testid="line-total"]').textContent())).toBe(0);
  await redoBtn.click();
  expect(parseDE(await row.locator('[data-testid="line-total"]').textContent())).toBe(10000);

  await row.locator('[data-testid="line-vat"]').selectOption('7');
  await undoBtn.click();
  await expect(row.locator('[data-testid="line-vat"]')).toHaveValue('19');
  await redoBtn.click();
  await expect(row.locator('[data-testid="line-vat"]')).toHaveValue('7');

  // 4. Copy and remove line -> undo/redo
  await row.locator('[data-testid="line-copy"]').click();
  await expect(lines).toHaveCount(6);
  await undoBtn.click();
  await expect(lines).toHaveCount(5);
  await redoBtn.click();
  await expect(lines).toHaveCount(6);

  await lines.nth(5).locator('[data-testid="line-remove"]').click();
  await expect(lines).toHaveCount(5);
  await undoBtn.click();
  await expect(lines).toHaveCount(6);
  await redoBtn.click();
  await expect(lines).toHaveCount(5);

  // 5. Drag reorder -> undo/redo
  const beforeDrag = await getLineTexts(page);
  await dragLineByHandle(page, 4, 0);
  const afterDrag = await getLineTexts(page);
  expect(afterDrag[0]).toBe('Schrank');
  await undoBtn.click();
  expect(await getLineTexts(page)).toEqual(beforeDrag);
  await redoBtn.click();
  expect(await getLineTexts(page)).toEqual(afterDrag);

  // 6. Undo clears invalid discount error state; new edit clears redo stack
  const discField = page.locator('[data-testid="discount"]').locator('..');
  const validDiscText = await discField.innerText();
  await page.locator('[data-testid="discount"]').fill('ungültig');
  expect(await discField.innerText()).not.toBe(validDiscText);
  await undoBtn.click();
  await expect(page.locator('[data-testid="discount"]')).toHaveValue('15');
  expect(await discField.innerText()).toBe(validDiscText);

  await page.locator('[data-testid="discount"]').fill('8');
  await expect(redoBtn).toBeDisabled();
});

test('localStorage keeps all invoice fields and calculations across reload', async ({ page }) => {
  const sender = page.getByLabel(/absender|sender/i);
  const recipient = page.getByLabel(/empf[äa]nger|recipient/i);

  await sender.fill('Metallbau Kraft\nIndustriestr. 9');
  await recipient.fill('Werkstatt Nord\nHafenweg 3');
  await page.locator('[data-testid="invoice-date"]').fill('2026-08-10');
  await page.locator('[data-testid="term-days"]').fill('21');
  await page.locator('[data-testid="skonto-percent"]').fill('2,5');
  await page.locator('[data-testid="skonto-days"]').fill('7');
  await setLines(page, [
    { text: 'Geländer', qty: '2,25', price: '120,00', vat: '19' },
    { text: 'Montage', qty: '1', price: '80,00', vat: '7' },
    { text: 'Auslage', qty: '1', price: '15,00', vat: '0' },
    { text: 'Nachlass', qty: '1', price: '-20,00', vat: '19' }
  ], '5');

  const before = {
    invNum: await page.locator('[data-testid="invoice-number"]').textContent(),
    sumLines: await page.locator('[data-testid="sum-lines"]').textContent(),
    sumDisc: await page.locator('[data-testid="sum-discount"]').textContent(),
    net19: await page.locator('[data-testid="net-19"]').textContent(),
    vat19: await page.locator('[data-testid="vat-19"]').textContent(),
    net7: await page.locator('[data-testid="net-7"]').textContent(),
    vat7: await page.locator('[data-testid="vat-7"]').textContent(),
    net0: await page.locator('[data-testid="net-0"]').textContent(),
    total: await page.locator('[data-testid="total"]').textContent(),
    due: await page.locator('[data-testid="due-date"]').getAttribute('data-date'),
    skDate: await page.locator('[data-testid="skonto-date"]').getAttribute('data-date'),
    skAmt: await page.locator('[data-testid="skonto-amount"]').textContent()
  };

  expect(await page.evaluate(() => localStorage.length)).toBeGreaterThan(0);
  await page.reload();

  await expect(sender).toHaveValue('Metallbau Kraft\nIndustriestr. 9');
  await expect(recipient).toHaveValue('Werkstatt Nord\nHafenweg 3');
  await expect(page.locator('[data-testid="invoice-date"]')).toHaveValue('2026-08-10');
  await expect(page.locator('[data-testid="term-days"]')).toHaveValue('21');
  await expect(page.locator('[data-testid="skonto-percent"]')).toHaveValue('2,5');
  await expect(page.locator('[data-testid="skonto-days"]')).toHaveValue('7');
  await expect(page.locator('[data-testid="discount"]')).toHaveValue('5');
  expect(await getLineTexts(page)).toEqual(['Geländer', 'Montage', 'Auslage', 'Nachlass']);

  await expect(page.locator('[data-testid="invoice-number"]')).toHaveText(before.invNum);
  await expect(page.locator('[data-testid="sum-lines"]')).toHaveText(before.sumLines);
  await expect(page.locator('[data-testid="sum-discount"]')).toHaveText(before.sumDisc);
  await expect(page.locator('[data-testid="net-19"]')).toHaveText(before.net19);
  await expect(page.locator('[data-testid="vat-19"]')).toHaveText(before.vat19);
  await expect(page.locator('[data-testid="net-7"]')).toHaveText(before.net7);
  await expect(page.locator('[data-testid="vat-7"]')).toHaveText(before.vat7);
  await expect(page.locator('[data-testid="net-0"]')).toHaveText(before.net0);
  await expect(page.locator('[data-testid="total"]')).toHaveText(before.total);
  await expect(page.locator('[data-testid="due-date"]')).toHaveAttribute('data-date', before.due);
  await expect(page.locator('[data-testid="skonto-date"]')).toHaveAttribute('data-date', before.skDate);
  await expect(page.locator('[data-testid="skonto-amount"]')).toHaveText(before.skAmt);
});

test('user input is never executed or interpreted as HTML (including after reload)', async ({ page }) => {
  const payload1 = '<img src=x onerror="window.__xss=1">';
  const payload2 = '<script>window.__xss=2</script><b>fett</b>';
  const sender = page.getByLabel(/absender|sender/i);
  const recipient = page.getByLabel(/empf[äa]nger|recipient/i);

  await sender.fill(payload1);
  await recipient.fill(payload2);
  await setLines(page, [
    { text: payload1 + ' & ' + payload2, qty: '<img src=x onerror="window.__xss=3">', price: '10,00', vat: '19' }
  ]);

  const checkSafe = async () => {
    const res = await page.evaluate(() => ({
      xss: window.__xss,
      imgs: document.querySelectorAll('img').length,
      bolds: document.querySelectorAll('b').length,
      bodyText: document.body.innerText
    }));
    expect(res.xss).toBeUndefined();
    expect(res.imgs).toBe(0);
    expect(res.bolds).toBe(0);
    expect(res.bodyText).toContain(payload1);
    expect(res.bodyText).toContain(payload2);
  };

  await checkSafe();
  await page.reload();
  await checkSafe();
});

test('responsive layout: desktop side-by-side, 375px stacked without horizontal scroll, amounts aligned at comma', async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 900 });
  await setLines(page, [
    { text: 'Großposten', qty: '1', price: '1.000,11', vat: '19' },
    { text: 'Kleinposten', qty: '1', price: '8,88', vat: '7' }
  ], '0');

  // Desktop: form left, invoice preview right, no horizontal scroll
  const desktop = await page.evaluate(() => {
    const disc = document.querySelector('[data-testid="discount"]');
    const tot = document.querySelector('[data-testid="total"]');
    let sheet = tot;
    while (sheet.parentElement && !sheet.parentElement.contains(disc)) {
      sheet = sheet.parentElement;
    }
    return {
      overflow: document.documentElement.scrollWidth > window.innerWidth,
      discRect: disc.getBoundingClientRect(),
      sheetRect: sheet.getBoundingClientRect()
    };
  });
  expect(desktop.overflow).toBe(false);
  expect(desktop.discRect.right).toBeLessThanOrEqual(desktop.sheetRect.left + 2);

  // Amounts aligned at the decimal comma (even with narrow "1" vs wide "8" after the comma)
  const commaXs = await page.evaluate(() => {
    const ids = ['sum-lines', 'net-19', 'vat-19', 'net-7', 'vat-7', 'total'];
    return ids.map((id) => {
      const el = document.querySelector(`[data-testid="${id}"]`);
      const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      let node;
      while ((node = walker.nextNode())) {
        const idx = node.nodeValue.indexOf(',');
        if (idx !== -1) {
          const r = document.createRange();
          r.setStart(node, idx);
          r.setEnd(node, idx + 1);
          return r.getBoundingClientRect().left;
        }
      }
      return null;
    });
  });
  for (const x of commaXs) expect(x).not.toBeNull();
  expect(Math.max(...commaXs) - Math.min(...commaXs)).toBeLessThanOrEqual(1.5);

  // Mobile 375px: stacked vertically, zero sideways scrolling
  await page.setViewportSize({ width: 375, height: 812 });
  const mobile = await page.evaluate(() => {
    const addBtn = document.querySelector('[data-testid="add-line"]');
    const tot = document.querySelector('[data-testid="total"]');
    let sheet = tot;
    while (sheet.parentElement && !sheet.parentElement.contains(addBtn)) {
      sheet = sheet.parentElement;
    }
    return {
      scrollWidth: document.documentElement.scrollWidth,
      innerWidth: window.innerWidth,
      addBottom: addBtn.getBoundingClientRect().bottom,
      sheetTop: sheet.getBoundingClientRect().top
    };
  });
  expect(mobile.scrollWidth).toBeLessThanOrEqual(mobile.innerWidth);
  expect(mobile.addBottom).toBeLessThanOrEqual(mobile.sheetTop + 2);
});

test('light and dark modes pass WCAG AA, paper stays white in dark mode, and print produces clean A4', async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 900 });

  // Trigger an error message too so error contrast is verified in both themes
  await page.locator('[data-testid="line"]').first().locator('[data-testid="line-qty"]').fill('abc');

  const measureTheme = () => page.evaluate(() => {
    const parse = (s) => {
      const m = /rgba?\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)(?:\s*,\s*([\d.]+))?\s*\)/.exec(s || '');
      return m ? [Number(m[1]), Number(m[2]), Number(m[3]), m[4] === undefined ? 1 : Number(m[4])] : null;
    };
    const lum = ([r, g, b]) => {
      const f = (c) => { const s = c / 255; return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4); };
      return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
    };
    const bodyBg = parse(getComputedStyle(document.body).backgroundColor) || [255, 255, 255, 1];
    let cur = document.querySelector('[data-testid="total"]');
    let paperBg = [255, 255, 255, 1];
    while (cur && cur.nodeType === 1) {
      const c = parse(getComputedStyle(cur).backgroundColor);
      if (c && c[3] > 0.9) { paperBg = c; break; }
      cur = cur.parentElement;
    }
    const totalFg = parse(getComputedStyle(document.querySelector('[data-testid="total"]')).color);
    return { bodyLum: lum(bodyBg), paperBg, paperLum: lum(paperBg), totalFgLum: lum(totalFg) };
  });

  // Light mode
  await page.emulateMedia({ colorScheme: 'light' });
  const light = await measureTheme();
  expect(light.bodyLum).toBeGreaterThan(0.5);
  expect(light.paperLum).toBeGreaterThan(0.9);
  expect(await checkContrastAA(page)).toEqual([]);

  // Dark mode: outer UI is dark, paper stays white with dark ink, all contrast passes WCAG AA
  await page.emulateMedia({ colorScheme: 'dark' });
  const dark = await measureTheme();
  expect(dark.bodyLum).toBeLessThan(0.2);
  expect(dark.paperBg[0]).toBeGreaterThanOrEqual(245);
  expect(dark.paperBg[1]).toBeGreaterThanOrEqual(245);
  expect(dark.paperBg[2]).toBeGreaterThanOrEqual(245);
  expect(dark.totalFgLum).toBeLessThan(0.2);
  expect(await checkContrastAA(page)).toEqual([]);

  // Print mode: clean A4 without buttons or input frames, invoice stays visible on white
  await page.locator('[data-testid="line"]').first().locator('[data-testid="line-qty"]').fill('2');
  await page.emulateMedia({ media: 'print', colorScheme: 'dark' });

  const printCheck = await page.evaluate(() => {
    const isVisible = (el) => {
      const st = getComputedStyle(el);
      if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) === 0) return false;
      const r = el.getBoundingClientRect();
      return r.width > 0 && r.height > 0;
    };
    const visibleButtons = Array.from(document.querySelectorAll('button')).filter(isVisible).length;
    const framedInputs = Array.from(document.querySelectorAll('input, select, textarea')).filter((el) => {
      if (!isVisible(el)) return false;
      const st = getComputedStyle(el);
      const bw = parseFloat(st.borderTopWidth) + parseFloat(st.borderBottomWidth) +
                 parseFloat(st.borderLeftWidth) + parseFloat(st.borderRightWidth);
      return bw > 0 && st.borderTopColor !== 'rgba(0, 0, 0, 0)';
    }).length;
    const hasA4PageRule = (() => {
      const scan = (rules) => {
        for (const r of rules) {
          if (r.type === CSSRule.PAGE_RULE && /a4/i.test(r.cssText)) return true;
          if (r.cssRules && scan(r.cssRules)) return true;
        }
        return false;
      };
      for (const ss of document.styleSheets) {
        try { if (scan(ss.cssRules)) return true; } catch (e) {}
      }
      return false;
    })();
    return {
      visibleButtons,
      framedInputs,
      hasA4PageRule,
      totalVisible: isVisible(document.querySelector('[data-testid="total"]')),
      sumVisible: isVisible(document.querySelector('[data-testid="sum-lines"]')),
      dueVisible: isVisible(document.querySelector('[data-testid="due-date"]'))
    };
  });

  expect(printCheck.visibleButtons).toBe(0);
  expect(printCheck.framedInputs).toBe(0);
  expect(printCheck.hasA4PageRule).toBe(true);
  expect(printCheck.totalVisible).toBe(true);
  expect(printCheck.sumVisible).toBe(true);
  expect(printCheck.dueVisible).toBe(true);
});
