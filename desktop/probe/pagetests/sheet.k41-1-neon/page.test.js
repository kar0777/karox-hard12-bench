const cell = (page, addr) => page.getByTestId('cell-' + addr);

async function clearSheet(page) {
  await page.getByTestId('clear').click();
}

async function setCell(page, addr, value) {
  await cell(page, addr).click();
  const fb = page.getByTestId('formula-bar');
  await fb.fill(String(value));
  await fb.press('Enter');
}

test('grid has columns A-J, rows 1-30, headers, and required testids', async ({ page }) => {
  for (const id of ['formula-bar', 'status', 'undo', 'redo', 'clear', 'export']) {
    await expect(page.getByTestId(id)).toBeVisible();
  }
  const tag = await page.getByTestId('formula-bar').evaluate(el => el.tagName);
  expect(tag).toBe('INPUT');

  const count = await page.locator('[data-testid^="cell-"]').count();
  expect(count).toBe(300);

  for (const addr of ['A1', 'J1', 'A30', 'J30', 'E15']) {
    await expect(cell(page, addr)).toHaveCount(1);
  }
  for (const out of ['K1', 'A31', 'A0', 'Z1']) {
    await expect(cell(page, out)).toHaveCount(0);
  }

  for (let c = 0; c < 10; c++) {
    const letter = String.fromCharCode(65 + c);
    await expect(page.locator('thead th', { hasText: new RegExp(`^${letter}$`) })).toHaveCount(1);
  }
  for (let r = 1; r <= 30; r++) {
    await expect(page.locator('tbody th', { hasText: new RegExp(`^${r}$`) })).toHaveCount(1);
  }

  await clearSheet(page);
  await setCell(page, 'A1', '10');
  await setCell(page, 'J1', '20');
  await setCell(page, 'A30', '30');
  await setCell(page, 'J30', '=A1+J1+A30');
  await expect(cell(page, 'J30')).toHaveText('60');
});

test('first start shows a household budget with working formulas', async ({ page }) => {
  const nonEmpty = await page.evaluate(() => {
    const out = [];
    for (const el of document.querySelectorAll('[data-testid^="cell-"]')) {
      const txt = el.textContent.trim();
      if (txt !== '') out.push({ addr: el.getAttribute('data-testid').slice(5), txt });
    }
    return out;
  });

  expect(nonEmpty.length).toBeGreaterThan(5);
  expect(nonEmpty.some(x => isNaN(Number(x.txt)))).toBe(true);
  expect(nonEmpty.some(x => !isNaN(Number(x.txt)))).toBe(true);
  for (const item of nonEmpty) {
    expect(item.txt).not.toMatch(/^#(CYCLE|DIV\/0|ERROR)!$/);
  }

  let formulaCell = null;
  const fb = page.getByTestId('formula-bar');
  for (const item of nonEmpty) {
    await cell(page, item.addr).click();
    const raw = await fb.inputValue();
    if (raw.startsWith('=')) {
      formulaCell = { addr: item.addr, raw, shown: item.txt };
      break;
    }
  }
  expect(formulaCell).not.toBeNull();
  expect(formulaCell.shown.startsWith('=')).toBe(false);
  expect(isNaN(Number(formulaCell.shown))).toBe(false);

  const refMatch = formulaCell.raw.match(/\$?([A-Ja-j])\$?(\d+)/);
  expect(refMatch).not.toBeNull();
  const refAddr = refMatch[1].toUpperCase() + refMatch[2];
  await cell(page, refAddr).click();
  const prevRefVal = Number(await cell(page, refAddr).textContent());
  await setCell(page, refAddr, String((isNaN(prevRefVal) ? 0 : prevRefVal) + 10000));
  const updatedShown = await cell(page, formulaCell.addr).textContent();
  expect(updatedShown).not.toBe(formulaCell.shown);
});

test('cell types and alignment: numbers right, text left', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', 'Groceries');
  await setCell(page, 'B1', '42.5');
  await setCell(page, 'C1', '-7');
  await setCell(page, 'D1', '=B1+C1');
  await setCell(page, 'E1', '12px');

  await expect(cell(page, 'A1')).toHaveText('Groceries');
  await expect(cell(page, 'B1')).toHaveText('42.5');
  await expect(cell(page, 'C1')).toHaveText('-7');
  await expect(cell(page, 'D1')).toHaveText('35.5');
  await expect(cell(page, 'E1')).toHaveText('12px');

  const align = addr => cell(page, addr).evaluate(el => getComputedStyle(el).textAlign);
  expect(['left', 'start']).toContain(await align('A1'));
  expect(['left', 'start']).toContain(await align('E1'));
  expect(['right', 'end']).toContain(await align('B1'));
  expect(['right', 'end']).toContain(await align('C1'));
  expect(['right', 'end']).toContain(await align('D1'));
});

test('formulas: arithmetic precedence, brackets, unary minus, and cell references', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '10');
  await setCell(page, 'A2', '4');
  await setCell(page, 'A3', '2');

  await setCell(page, 'B1', '=2+3*4');
  await setCell(page, 'B2', '=(2+3)*4');
  await setCell(page, 'B3', '=10-3-2');
  await setCell(page, 'B4', '=20/4/2');
  await setCell(page, 'B5', '=-5+12');
  await setCell(page, 'B6', '=-(A1+A2)*A3');
  await setCell(page, 'B7', '=-A1');
  await setCell(page, 'B8', '=2*-3');
  await setCell(page, 'B9', '=--5');
  await setCell(page, 'B10', '=A1/A2+A3*(A1-A2)');
  await setCell(page, 'B11', '=C1+5');

  await expect(cell(page, 'B1')).toHaveText('14');
  await expect(cell(page, 'B2')).toHaveText('20');
  await expect(cell(page, 'B3')).toHaveText('5');
  await expect(cell(page, 'B4')).toHaveText('2.5');
  await expect(cell(page, 'B5')).toHaveText('7');
  await expect(cell(page, 'B6')).toHaveText('-28');
  await expect(cell(page, 'B7')).toHaveText('-10');
  await expect(cell(page, 'B8')).toHaveText('-6');
  await expect(cell(page, 'B9')).toHaveText('5');
  await expect(cell(page, 'B10')).toHaveText('14.5');
  await expect(cell(page, 'B11')).toHaveText('5');
});

test('range functions SUM, AVERAGE, MIN, MAX, COUNT count only numbers', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '10');
  await setCell(page, 'A2', 'hello');
  await setCell(page, 'A3', '0');
  await setCell(page, 'B1', '-4');
  await setCell(page, 'B2', '14');
  // B3 left empty

  await setCell(page, 'D1', '=SUM(A1:B3)');
  await setCell(page, 'D2', '=AVERAGE(A1:B3)');
  await setCell(page, 'D3', '=MIN(A1:B3)');
  await setCell(page, 'D4', '=MAX(A1:B3)');
  await setCell(page, 'D5', '=COUNT(A1:B3)');
  await setCell(page, 'D6', '=SUM(B3:A1)');

  await expect(cell(page, 'D1')).toHaveText('20');
  await expect(cell(page, 'D2')).toHaveText('5');
  await expect(cell(page, 'D3')).toHaveText('-4');
  await expect(cell(page, 'D4')).toHaveText('14');
  await expect(cell(page, 'D5')).toHaveText('4');
  await expect(cell(page, 'D6')).toHaveText('20');

  // Positive-only range with empty/text cells: MIN must not be 0
  await setCell(page, 'F1', '5');
  await setCell(page, 'F2', 'note');
  await setCell(page, 'F4', '12');
  await setCell(page, 'G1', '=MIN(F1:F4)');
  await expect(cell(page, 'G1')).toHaveText('5');

  // Negative-only range with empty/text cells: MAX must not be 0
  await setCell(page, 'F6', '-10');
  await setCell(page, 'F7', 'text');
  await setCell(page, 'F8', '-3');
  await setCell(page, 'G2', '=MAX(F6:F9)');
  await expect(cell(page, 'G2')).toHaveText('-3');

  // Range with no numbers
  await setCell(page, 'H1', 'abc');
  await setCell(page, 'I1', '=COUNT(H1:H3)');
  await setCell(page, 'I2', '=SUM(H1:H3)');
  await setCell(page, 'I3', '=AVERAGE(H1:H3)');
  await expect(cell(page, 'I1')).toHaveText('0');
  await expect(cell(page, 'I2')).toHaveText('0');
  await expect(cell(page, 'I3')).toHaveText('#DIV/0!');
});

test('IF supports all comparison operators, nesting, and expressions', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '10');
  await setCell(page, 'A2', '10');
  await setCell(page, 'A3', '20');
  await setCell(page, 'A4', 'Pass');
  await setCell(page, 'A5', 'Fail');

  await setCell(page, 'B1', '=IF(A1<A3, 1, 0)');
  await setCell(page, 'B2', '=IF(A3<A1, 1, 0)');
  await setCell(page, 'B3', '=IF(A3>A1, 1, 0)');
  await setCell(page, 'B4', '=IF(A1>A3, 1, 0)');
  await setCell(page, 'B5', '=IF(A1<=A2, 1, 0)');
  await setCell(page, 'B6', '=IF(A3<=A1, 1, 0)');
  await setCell(page, 'B7', '=IF(A1>=A2, 1, 0)');
  await setCell(page, 'B8', '=IF(A1>=A3, 1, 0)');
  await setCell(page, 'B9', '=IF(A1=A2, 1, 0)');
  await setCell(page, 'B10', '=IF(A1=A3, 1, 0)');
  await setCell(page, 'B11', '=IF(A1<>A3, 1, 0)');
  await setCell(page, 'B12', '=IF(A1<>A2, 1, 0)');
  await setCell(page, 'B13', '=IF(A3>15, A4, A5)');
  await setCell(page, 'B14', '=IF(A1>15, 100, IF(A1>=10, 50, 0))');
  await setCell(page, 'B15', '=10+IF(A1=A2, A3/2, 0)');

  await expect(cell(page, 'B1')).toHaveText('1');
  await expect(cell(page, 'B2')).toHaveText('0');
  await expect(cell(page, 'B3')).toHaveText('1');
  await expect(cell(page, 'B4')).toHaveText('0');
  await expect(cell(page, 'B5')).toHaveText('1');
  await expect(cell(page, 'B6')).toHaveText('0');
  await expect(cell(page, 'B7')).toHaveText('1');
  await expect(cell(page, 'B8')).toHaveText('0');
  await expect(cell(page, 'B9')).toHaveText('1');
  await expect(cell(page, 'B10')).toHaveText('0');
  await expect(cell(page, 'B11')).toHaveText('1');
  await expect(cell(page, 'B12')).toHaveText('0');
  await expect(cell(page, 'B13')).toHaveText('Pass');
  await expect(cell(page, 'B14')).toHaveText('50');
  await expect(cell(page, 'B15')).toHaveText('20');
});

test('formulas are case-insensitive for functions and cell references', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '5');
  await setCell(page, 'A2', '15');
  await setCell(page, 'B1', '10');
  await setCell(page, 'B2', '20');

  await setCell(page, 'C1', '=a1+B2');
  await setCell(page, 'C2', '=sum(a1:b2)');
  await setCell(page, 'C3', '=Average(A1:b2)');
  await setCell(page, 'C4', '=min(a1:B2)');
  await setCell(page, 'C5', '=mAx(A1:b2)');
  await setCell(page, 'C6', '=count(a1:b2)');
  await setCell(page, 'C7', '=if(a1<b1, sum(a1:a2), max(b1:b2))');

  await expect(cell(page, 'C1')).toHaveText('25');
  await expect(cell(page, 'C2')).toHaveText('50');
  await expect(cell(page, 'C3')).toHaveText('12.5');
  await expect(cell(page, 'C4')).toHaveText('5');
  await expect(cell(page, 'C5')).toHaveText('20');
  await expect(cell(page, 'C6')).toHaveText('4');
  await expect(cell(page, 'C7')).toHaveText('20');
});

test('dependent cells recalculate immediately through multi-step chains', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '2');
  await setCell(page, 'B1', '=A1*3');
  await setCell(page, 'C1', '=B1+4');
  await setCell(page, 'D1', '=SUM(A1:C1)');
  await setCell(page, 'E1', '=IF(D1>15, D1*2, 0)');

  await expect(cell(page, 'B1')).toHaveText('6');
  await expect(cell(page, 'C1')).toHaveText('10');
  await expect(cell(page, 'D1')).toHaveText('18');
  await expect(cell(page, 'E1')).toHaveText('36');

  await setCell(page, 'A1', '1');
  await expect(cell(page, 'B1')).toHaveText('3');
  await expect(cell(page, 'C1')).toHaveText('7');
  await expect(cell(page, 'D1')).toHaveText('11');
  await expect(cell(page, 'E1')).toHaveText('0');
});

test('errors (#CYCLE!, #DIV/0!, #ERROR!) show, propagate, and clear when fixed', async ({ page }) => {
  await clearSheet(page);

  // Direct and indirect cycles + propagation + recovery
  await setCell(page, 'A1', '=A1+1');
  await expect(cell(page, 'A1')).toHaveText('#CYCLE!');
  await setCell(page, 'A1', '5');
  await expect(cell(page, 'A1')).toHaveText('5');

  await setCell(page, 'A2', '=B2');
  await setCell(page, 'B2', '=C2');
  await setCell(page, 'C2', '=A2');
  await setCell(page, 'D2', '=A2+10');
  await expect(cell(page, 'A2')).toHaveText('#CYCLE!');
  await expect(cell(page, 'B2')).toHaveText('#CYCLE!');
  await expect(cell(page, 'C2')).toHaveText('#CYCLE!');
  await expect(cell(page, 'D2')).toHaveText('#CYCLE!');

  await setCell(page, 'C2', '7');
  await expect(cell(page, 'A2')).toHaveText('7');
  await expect(cell(page, 'B2')).toHaveText('7');
  await expect(cell(page, 'C2')).toHaveText('7');
  await expect(cell(page, 'D2')).toHaveText('17');

  // Self-cycle through a range
  await setCell(page, 'A4', '3');
  await setCell(page, 'A5', '=SUM(A4:A6)');
  await setCell(page, 'A6', '4');
  await expect(cell(page, 'A5')).toHaveText('#CYCLE!');
  await setCell(page, 'A5', '=A4+A6');
  await expect(cell(page, 'A5')).toHaveText('7');

  // Division by zero + propagation + recovery
  await setCell(page, 'A8', '10');
  await setCell(page, 'B8', '0');
  await setCell(page, 'C8', '=A8/B8');
  await setCell(page, 'D8', '=C8+1');
  await setCell(page, 'E8', '=SUM(A8:C8)');
  await expect(cell(page, 'C8')).toHaveText('#DIV/0!');
  await expect(cell(page, 'D8')).toHaveText('#DIV/0!');
  await expect(cell(page, 'E8')).toHaveText('#DIV/0!');

  await setCell(page, 'B8', '2');
  await expect(cell(page, 'C8')).toHaveText('5');
  await expect(cell(page, 'D8')).toHaveText('6');
  await expect(cell(page, 'E8')).toHaveText('17');

  await setCell(page, 'F8', '=1/(3-3)');
  await expect(cell(page, 'F8')).toHaveText('#DIV/0!');

  // Nonsense formulas (#ERROR!) + propagation + recovery
  for (const bad of ['=1+', '=(1+2', '=FOO(1)', '=K1', '=A31', '=1+@2', '=']) {
    await setCell(page, 'A10', bad);
    await expect(cell(page, 'A10')).toHaveText('#ERROR!');
  }
  await setCell(page, 'B10', '=A10*2');
  await expect(cell(page, 'B10')).toHaveText('#ERROR!');
  await setCell(page, 'A10', '=2+3');
  await expect(cell(page, 'A10')).toHaveText('5');
  await expect(cell(page, 'B10')).toHaveText('10');

  // Arithmetic on a text cell produces #ERROR! and recovers when changed to number
  await setCell(page, 'A12', 'text');
  await setCell(page, 'B12', '=A12+1');
  await expect(cell(page, 'B12')).toHaveText('#ERROR!');
  await setCell(page, 'A12', '9');
  await expect(cell(page, 'B12')).toHaveText('10');
});

test('keyboard navigation, editing (type, Enter, F2, Tab, Escape), and Delete', async ({ page }) => {
  await clearSheet(page);
  await cell(page, 'A1').click();

  // Arrow keys & boundary clamping at A1
  await page.keyboard.press('ArrowUp');
  await page.keyboard.press('ArrowLeft');
  await page.keyboard.type('Old');
  await page.keyboard.press('Enter');
  await expect(cell(page, 'A1')).toHaveText('Old');

  // Enter moved selection down to A2
  await page.keyboard.type('Row2');
  await page.keyboard.press('Tab');
  await expect(cell(page, 'A2')).toHaveText('Row2');

  // Tab moved selection right to B2
  await page.keyboard.type('ColB');
  await page.keyboard.press('Enter');
  await expect(cell(page, 'B2')).toHaveText('ColB');

  // Typing on selected cell replaces content
  await cell(page, 'A1').click();
  await page.keyboard.type('New');
  await page.keyboard.press('Enter');
  await expect(cell(page, 'A1')).toHaveText('New');

  // Enter opens cell for editing without wiping existing text
  await cell(page, 'A1').click();
  await page.keyboard.press('Enter');
  await page.keyboard.type('1');
  await page.keyboard.press('Enter');
  await expect(cell(page, 'A1')).toHaveText('New1');

  // F2 opens cell for editing without wiping existing text
  await cell(page, 'A1').click();
  await page.keyboard.press('F2');
  await page.keyboard.type('2');
  await page.keyboard.press('Tab');
  await expect(cell(page, 'A1')).toHaveText('New12');

  // Escape cancels both typing-replace and Enter-edit
  await cell(page, 'A1').click();
  await page.keyboard.type('Discard');
  await page.keyboard.press('Escape');
  await expect(cell(page, 'A1')).toHaveText('New12');

  await page.keyboard.press('Enter');
  await page.keyboard.type('More');
  await page.keyboard.press('Escape');
  await expect(cell(page, 'A1')).toHaveText('New12');

  // Arrow movement back and forth
  await cell(page, 'B2').click();
  await page.keyboard.press('ArrowRight');
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('ArrowLeft');
  await page.keyboard.press('ArrowUp');
  await expect(page.getByTestId('formula-bar')).toHaveValue('ColB');

  // Boundary clamping at J30
  await cell(page, 'J30').click();
  await page.keyboard.press('ArrowRight');
  await page.keyboard.press('ArrowDown');
  await page.keyboard.type('Corner');
  await page.keyboard.press('Enter');
  await expect(cell(page, 'J30')).toHaveText('Corner');

  // Shift+Arrows selects a range and Delete empties all selected cells
  await setCell(page, 'A1', '1');
  await setCell(page, 'B1', '2');
  await setCell(page, 'A2', '3');
  await setCell(page, 'B2', '4');
  await setCell(page, 'C1', 'Keep');

  await cell(page, 'A1').click();
  await page.keyboard.press('Shift+ArrowRight');
  await page.keyboard.press('Shift+ArrowDown');
  await page.keyboard.press('Delete');

  await expect(cell(page, 'A1')).toHaveText('');
  await expect(cell(page, 'B1')).toHaveText('');
  await expect(cell(page, 'A2')).toHaveText('');
  await expect(cell(page, 'B2')).toHaveText('');
  await expect(cell(page, 'C1')).toHaveText('Keep');
});

test('formula bar displays typed input and edits or cancels cleanly', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '15');
  await setCell(page, 'B1', '=A1*2');

  await cell(page, 'B1').click();
  await expect(cell(page, 'B1')).toHaveText('30');
  const fb = page.getByTestId('formula-bar');
  await expect(fb).toHaveValue('=A1*2');

  await fb.fill('=A1*3');
  await fb.press('Enter');
  await expect(cell(page, 'B1')).toHaveText('45');

  await cell(page, 'B1').click();
  await expect(fb).toHaveValue('=A1*3');
  await fb.fill('=A1*99');
  await fb.press('Escape');
  await expect(cell(page, 'B1')).toHaveText('45');
  await expect(fb).toHaveValue('=A1*3');
});

test('Ctrl+C and Ctrl+V shift relative references and keep $ fixed parts', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '1');
  await setCell(page, 'B1', '2');
  await setCell(page, 'A2', '3');
  await setCell(page, 'B2', '4');
  await setCell(page, 'C1', '5');
  await setCell(page, 'B3', '10');
  await setCell(page, 'C3', '20');
  await setCell(page, 'D3', '30');
  await setCell(page, 'C4', '40');
  await setCell(page, 'D4', '50');

  await setCell(page, 'D1', '=A1+$B1+A$1+$B$1+SUM(A1:B2)');
  // D1 = 1 + 2 + 1 + 2 + (1+2+3+4) = 16
  await expect(cell(page, 'D1')).toHaveText('16');

  // Copy D1 -> F3 (dr=+2, dc=+2): =C3+$B3+C$1+$B$1+SUM(C3:D4)
  await cell(page, 'D1').click();
  await page.keyboard.press('Control+c');
  await cell(page, 'F3').click();
  await page.keyboard.press('Control+v');

  await cell(page, 'F3').click();
  await expect(page.getByTestId('formula-bar')).toHaveValue(/^=C3\+\$B3\+C\$1\+\$B\$1\+SUM\(C3:D4\)$/i);
  // 20 + 10 + 5 + 2 + (20+30+40+50) = 177
  await expect(cell(page, 'F3')).toHaveText('177');

  // Copy up-left: G5 (=C3+$A$1) -> E3 (dr=-2, dc=-2) => =A1+$A$1 = 2
  await setCell(page, 'G5', '=C3+$A$1');
  await cell(page, 'G5').click();
  await page.keyboard.press('Control+c');
  await cell(page, 'E3').click();
  await page.keyboard.press('Control+v');
  await cell(page, 'E3').click();
  await expect(page.getByTestId('formula-bar')).toHaveValue(/^=A1\+\$A\$1$/i);
  await expect(cell(page, 'E3')).toHaveText('2');

  // Multi-cell range copy/paste
  await setCell(page, 'A10', '7');
  await setCell(page, 'B10', '=A10*2');
  await setCell(page, 'A11', '9');
  await setCell(page, 'B11', '=A11*2');

  await cell(page, 'A10').click();
  await page.keyboard.press('Shift+ArrowRight');
  await page.keyboard.press('Shift+ArrowDown');
  await page.keyboard.press('Control+c');
  await cell(page, 'D15').click();
  await page.keyboard.press('Control+v');

  await expect(cell(page, 'D15')).toHaveText('7');
  await expect(cell(page, 'E15')).toHaveText('14');
  await expect(cell(page, 'D16')).toHaveText('9');
  await expect(cell(page, 'E16')).toHaveText('18');
  await cell(page, 'E15').click();
  await expect(page.getByTestId('formula-bar')).toHaveValue(/^=D15\*2$/i);
});

test('undo and redo work for every change via buttons and Ctrl+Z / Ctrl+Y', async ({ page }) => {
  const undoBtn = page.getByTestId('undo');
  const redoBtn = page.getByTestId('redo');

  await expect(undoBtn).toBeDisabled();
  await expect(redoBtn).toBeDisabled();

  // Clear sheet -> Undo restores -> Redo clears
  const initialA1 = await cell(page, 'A1').textContent();
  await clearSheet(page);
  await expect(cell(page, 'A1')).toHaveText('');
  await expect(undoBtn).toBeEnabled();

  await undoBtn.click();
  await expect(cell(page, 'A1')).toHaveText(initialA1);
  await expect(redoBtn).toBeEnabled();

  await redoBtn.click();
  await expect(cell(page, 'A1')).toHaveText('');

  // Cell edit, dependent formula, paste, delete
  await setCell(page, 'A1', '10');
  await setCell(page, 'B1', '=A1*3');
  await expect(cell(page, 'B1')).toHaveText('30');

  await cell(page, 'A1').click();
  await page.keyboard.press('Control+c');
  await cell(page, 'A2').click();
  await page.keyboard.press('Control+v');
  await expect(cell(page, 'A2')).toHaveText('10');

  // Delete range A1:B1
  await cell(page, 'A1').click();
  await page.keyboard.press('Shift+ArrowRight');
  await page.keyboard.press('Delete');
  await expect(cell(page, 'A1')).toHaveText('');
  await expect(cell(page, 'B1')).toHaveText('');

  // Ctrl+Z undoes range delete
  await page.keyboard.press('Control+z');
  await expect(cell(page, 'A1')).toHaveText('10');
  await expect(cell(page, 'B1')).toHaveText('30');

  // Ctrl+Z undoes paste
  await page.keyboard.press('Control+z');
  await expect(cell(page, 'A2')).toHaveText('');

  // Ctrl+Y redoes paste
  await page.keyboard.press('Control+y');
  await expect(cell(page, 'A2')).toHaveText('10');

  // New edit after undo clears redo stack
  await page.keyboard.press('Control+z');
  await expect(redoBtn).toBeEnabled();
  await setCell(page, 'C1', '99');
  await expect(redoBtn).toBeDisabled();
  await page.keyboard.press('Control+y');
  await expect(cell(page, 'A2')).toHaveText('');
  await expect(cell(page, 'C1')).toHaveText('99');
});

test('status line shows sum, average, and count for multi-cell selections', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '10');
  await setCell(page, 'B1', 'text');
  await setCell(page, 'A2', '20');
  await setCell(page, 'B2', '=A1+A2'); // 30
  await setCell(page, 'A3', '-12');
  // B3 empty

  // Select A1:B3 with Shift+Arrows -> numbers: 10, 20, 30, -12 => sum 48, avg 12, count 4
  await cell(page, 'A1').click();
  await page.keyboard.press('Shift+ArrowRight');
  await page.keyboard.press('Shift+ArrowDown');
  await page.keyboard.press('Shift+ArrowDown');

  const status = page.getByTestId('status');
  await expect(status).toContainText(/sum[^0-9.-]*48\b/i);
  await expect(status).toContainText(/average[^0-9.-]*12\b/i);
  await expect(status).toContainText(/count[^0-9.-]*4\b/i);

  // Select via mouse drag (A1 to A2 -> 10, 20 => sum 30, avg 15, count 2)
  const b1 = await cell(page, 'A1').boundingBox();
  const b2 = await cell(page, 'A2').boundingBox();
  await page.mouse.move(b1.x + b1.width / 2, b1.y + b1.height / 2);
  await page.mouse.down();
  await page.mouse.move(b2.x + b2.width / 2, b2.y + b2.height / 2, { steps: 5 });
  await page.mouse.up();

  await expect(status).toContainText(/sum[^0-9.-]*30\b/i);
  await expect(status).toContainText(/average[^0-9.-]*15\b/i);
  await expect(status).toContainText(/count[^0-9.-]*2\b/i);

  // Deleting selection updates status immediately
  await page.keyboard.press('Delete');
  await expect(status).toContainText(/count[^0-9.-]*0\b/i);
  await page.keyboard.press('Control+z');
  await expect(status).toContainText(/sum[^0-9.-]*30\b/i);
  await expect(status).toContainText(/count[^0-9.-]*2\b/i);
});

test('localStorage persists edits, formulas, undo, and cleared sheet across reload', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', 'Budget');
  await setCell(page, 'B1', '125');
  await setCell(page, 'C1', '=B1*2');
  await setCell(page, 'D1', 'temporary');
  await page.getByTestId('undo').click();

  await page.reload();

  await expect(cell(page, 'A1')).toHaveText('Budget');
  await expect(cell(page, 'B1')).toHaveText('125');
  await expect(cell(page, 'C1')).toHaveText('250');
  await expect(cell(page, 'D1')).toHaveText('');
  await cell(page, 'C1').click();
  await expect(page.getByTestId('formula-bar')).toHaveValue('=B1*2');

  // Formulas remain reactive after reload
  await setCell(page, 'B1', '200');
  await expect(cell(page, 'C1')).toHaveText('400');

  // Clear sheet persists as empty (does not revert to default budget)
  await clearSheet(page);
  await page.reload();
  const nonEmptyCount = await page.evaluate(() => {
    let n = 0;
    for (const el of document.querySelectorAll('[data-testid^="cell-"]')) {
      if (el.textContent.trim() !== '') n++;
    }
    return n;
  });
  expect(nonEmptyCount).toBe(0);
});

test('export downloads shown values as CSV with proper quoting', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '=10+20');
  await setCell(page, 'B1', 'alpha, beta');
  await setCell(page, 'C1', 'say "hi"');
  await setCell(page, 'A2', '42');

  await page.evaluate(() => {
    const blobs = new Map();
    const origCreate = URL.createObjectURL.bind(URL);
    URL.createObjectURL = blob => {
      const u = origCreate(blob);
      blobs.set(u, blob);
      return u;
    };
    window.__csvDownload = new Promise(resolve => {
      const origClick = HTMLAnchorElement.prototype.click;
      HTMLAnchorElement.prototype.click = function () {
        if (this.download || this.hasAttribute('download')) {
          const blob = blobs.get(this.href);
          if (blob) {
            blob.text().then(text => resolve({ filename: this.download, text }));
          } else if (this.href.startsWith('data:')) {
            const body = this.href.slice(this.href.indexOf(',') + 1);
            resolve({ filename: this.download, text: decodeURIComponent(body) });
          }
        }
        return origClick.apply(this, arguments);
      };
    });
  });

  await page.getByTestId('export').click();
  const exported = await page.evaluate(() => window.__csvDownload);

  expect(exported.filename.toLowerCase()).toMatch(/\.csv$/);
  const lines = exported.text.split(/\r?\n/);
  expect(lines[0]).toMatch(/^30,"alpha, beta","say ""hi"""(,|$)/);
  expect(lines[1]).toMatch(/^42(,|$)/);
  expect(exported.text).not.toContain('=10+20');
});

test('user-typed HTML and script payloads never execute and stay plain text', async ({ page }) => {
  await clearSheet(page);
  const payload1 = '<img src=x onerror="window.__xss=1">';
  const payload2 = '<script>window.__xss=2</script>';
  const payload3 = '<b>bold</b>';

  await setCell(page, 'A1', payload1);
  await setCell(page, 'A2', payload2);
  await setCell(page, 'A3', payload3);

  await expect(cell(page, 'A1')).toHaveText(payload1);
  await expect(cell(page, 'A2')).toHaveText(payload2);
  await expect(cell(page, 'A3')).toHaveText(payload3);

  const checkDom = () => page.evaluate(() => ({
    xss: window.__xss,
    imgs: document.querySelectorAll('[data-testid="cell-A1"] img').length,
    scripts: document.querySelectorAll('[data-testid="cell-A2"] script').length,
    bolds: document.querySelectorAll('[data-testid="cell-A3"] b').length,
  }));

  expect(await checkDom()).toEqual({ xss: undefined, imgs: 0, scripts: 0, bolds: 0 });

  await page.reload();
  await expect(cell(page, 'A1')).toHaveText(payload1);
  expect(await checkDom()).toEqual({ xss: undefined, imgs: 0, scripts: 0, bolds: 0 });
});

test('375px mobile width scrolls sheet internally without page horizontal scroll and keeps headers sticky', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 667 });

  const initial = await page.evaluate(() => {
    const td = document.querySelector('[data-testid="cell-A1"]');
    let scroller = td.parentElement;
    while (scroller && scroller !== document.documentElement) {
      const s = getComputedStyle(scroller);
      if (/(auto|scroll)/.test(s.overflowX) || /(auto|scroll)/.test(s.overflowY)) break;
      scroller = scroller.parentElement;
    }
    return {
      docOverflow: document.documentElement.scrollWidth - window.innerWidth,
      bodyOverflow: document.body.scrollWidth - window.innerWidth,
      canScrollX: scroller.scrollWidth > scroller.clientWidth,
      canScrollY: scroller.scrollHeight > scroller.clientHeight,
    };
  });

  expect(initial.docOverflow).toBeLessThanOrEqual(0);
  expect(initial.bodyOverflow).toBeLessThanOrEqual(0);
  expect(initial.canScrollX).toBe(true);
  expect(initial.canScrollY).toBe(true);

  const stickyCheck = await page.evaluate(() => {
    const td = document.querySelector('[data-testid="cell-A1"]');
    let scroller = td.parentElement;
    while (scroller && scroller !== document.documentElement) {
      const s = getComputedStyle(scroller);
      if (/(auto|scroll)/.test(s.overflowX) || /(auto|scroll)/.test(s.overflowY)) break;
      scroller = scroller.parentElement;
    }
    const sRect = scroller.getBoundingClientRect();
    const colA = [...document.querySelectorAll('thead th')].find(el => el.textContent.trim() === 'A');
    const row1 = [...document.querySelectorAll('tbody th')].find(el => el.textContent.trim() === '1');

    // Scroll down: column header stays in view at top of scroller
    scroller.scrollTop = 250;
    scroller.scrollLeft = 0;
    const colTopAfterV = colA.getBoundingClientRect().top;
    const scrollTopAfter = scroller.scrollTop;

    // Scroll right: row header stays in view at left of scroller
    scroller.scrollTop = 0;
    scroller.scrollLeft = 250;
    const rowLeftAfterH = row1.getBoundingClientRect().left;
    const scrollLeftAfter = scroller.scrollLeft;

    return {
      scrollTopAfter,
      scrollLeftAfter,
      pageScrollX: window.scrollX,
      colTopDelta: Math.abs(colTopAfterV - sRect.top),
      rowLeftDelta: Math.abs(rowLeftAfterH - sRect.left),
    };
  });

  expect(stickyCheck.scrollTopAfter).toBeGreaterThan(100);
  expect(stickyCheck.scrollLeftAfter).toBeGreaterThan(100);
  expect(stickyCheck.pageScrollX).toBe(0);
  expect(stickyCheck.colTopDelta).toBeLessThanOrEqual(2);
  expect(stickyCheck.rowLeftDelta).toBeLessThanOrEqual(2);
});

test('selection styling is visible and contrast passes WCAG AA in light and dark modes', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', 'Text');
  await setCell(page, 'B1', '=1/0');
  await setCell(page, 'A2', '42');

  // Select A1:B2 so selected cell, range cell, and error-in-range cell are all present
  await cell(page, 'A1').click();
  await page.keyboard.press('Shift+ArrowRight');
  await page.keyboard.press('Shift+ArrowDown');

  const themes = {};
  for (const scheme of ['light', 'dark']) {
    await page.emulateMedia({ colorScheme: scheme });
    themes[scheme] = await page.evaluate(() => {
      const parseColor = str => {
        const m = str.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/);
        if (!m) return [0, 0, 0, 0];
        return [+m[1], +m[2], +m[3], m[4] === undefined ? 1 : +m[4]];
      };
      const blend = (fg, bg) => {
        const a = fg[3];
        return [
          fg[0] * a + bg[0] * (1 - a),
          fg[1] * a + bg[1] * (1 - a),
          fg[2] * a + bg[2] * (1 - a),
          1,
        ];
      };
      const effectiveBg = el => {
        const chain = [];
        for (let cur = el; cur; cur = cur.parentElement) {
          const c = parseColor(getComputedStyle(cur).backgroundColor);
          if (c[3] > 0) chain.push(c);
          if (c[3] === 1) break;
        }
        let bg = [255, 255, 255, 1];
        for (let i = chain.length - 1; i >= 0; i--) bg = blend(chain[i], bg);
        return bg;
      };
      const lum = ([r, g, b]) => {
        const lin = v => {
          const s = v / 255;
          return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
        };
        return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
      };
      const ratio = el => {
        const bg = effectiveBg(el);
        const fg = blend(parseColor(getComputedStyle(el).color), bg);
        const l1 = lum(fg), l2 = lum(bg);
        return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
      };

      const selCell = document.querySelector('[data-testid="cell-B2"]');
      const rangeCell = document.querySelector('[data-testid="cell-A1"]');
      const errCell = document.querySelector('[data-testid="cell-B1"]');
      const plainCell = document.querySelector('[data-testid="cell-C3"]');
      const colHead = document.querySelector('thead th:nth-child(2)');
      const rowHead = document.querySelector('tbody th');
      const status = document.querySelector('[data-testid="status"]');
      const formulaBar = document.querySelector('[data-testid="formula-bar"]');
      const clearBtn = document.querySelector('[data-testid="clear"]');

      const selStyle = getComputedStyle(selCell);
      const plainStyle = getComputedStyle(plainCell);
      const selectionDistinct =
        selStyle.boxShadow !== plainStyle.boxShadow ||
        selStyle.outline !== plainStyle.outline ||
        selStyle.borderColor !== plainStyle.borderColor ||
        selStyle.backgroundColor !== plainStyle.backgroundColor;

      return {
        panelLum: lum(effectiveBg(plainCell)),
        selectionDistinct,
        ratios: {
          plainCell: ratio(plainCell),
          rangeCell: ratio(rangeCell),
          errCell: ratio(errCell),
          colHead: ratio(colHead),
          rowHead: ratio(rowHead),
          status: ratio(status),
          formulaBar: ratio(formulaBar),
          clearBtn: ratio(clearBtn),
        },
      };
    });

    expect(themes[scheme].selectionDistinct).toBe(true);
    for (const [name, value] of Object.entries(themes[scheme].ratios)) {
      expect.soft(value, `${scheme} contrast for ${name}`).toBeGreaterThanOrEqual(4.5);
    }
  }

  expect(themes.light.panelLum).toBeGreaterThan(0.7);
  expect(themes.dark.panelLum).toBeLessThan(0.2);
});

test('combined workflow: copy with $, error propagation, undo, status, reload, and CSV', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '100'); // tax divisor
  await setCell(page, 'A2', '200');
  await setCell(page, 'A3', '300');
  await setCell(page, 'B2', '=A2/$A$1');
  await expect(cell(page, 'B2')).toHaveText('2');

  // Copy B2 to B3 -> =A3/$A$1 = 3
  await cell(page, 'B2').click();
  await page.keyboard.press('Control+c');
  await cell(page, 'B3').click();
  await page.keyboard.press('Control+v');
  await expect(cell(page, 'B3')).toHaveText('3');

  await setCell(page, 'B4', '=SUM(B2:B3)');
  await expect(cell(page, 'B4')).toHaveText('5');

  // Introduce #DIV/0! in A1 and verify propagation to B2, B3, B4
  await setCell(page, 'A1', '0');
  await expect(cell(page, 'B2')).toHaveText('#DIV/0!');
  await expect(cell(page, 'B3')).toHaveText('#DIV/0!');
  await expect(cell(page, 'B4')).toHaveText('#DIV/0!');

  // Undo fixes A1 and restores all dependents
  await page.keyboard.press('Control+z');
  await expect(cell(page, 'A1')).toHaveText('100');
  await expect(cell(page, 'B2')).toHaveText('2');
  await expect(cell(page, 'B3')).toHaveText('3');
  await expect(cell(page, 'B4')).toHaveText('5');

  // Reload preserves everything and status works over B2:B4 (2, 3, 5 -> sum 10, count 3)
  await page.reload();
  await expect(cell(page, 'B4')).toHaveText('5');
  await cell(page, 'B2').click();
  await page.keyboard.press('Shift+ArrowDown');
  await page.keyboard.press('Shift+ArrowDown');
  const status = page.getByTestId('status');
  await expect(status).toContainText(/sum[^0-9.-]*10\b/i);
  await expect(status).toContainText(/count[^0-9.-]*3\b/i);
  const avgMatch = (await status.textContent()).match(/average[^0-9.-]*([0-9.-]+)/i);
  expect(avgMatch).not.toBeNull();
  expect(Number(avgMatch[1])).toBeCloseTo(10 / 3, 4);
});
