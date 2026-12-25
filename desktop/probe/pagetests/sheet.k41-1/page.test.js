const CELL = a => `[data-testid="cell-${a}"]`;
const FB = '[data-testid="formula-bar"]';
const ST = '[data-testid="status"]';

async function setCell(page, addr, text) {
  await page.click(CELL(addr));
  await page.keyboard.type(text);
  await page.keyboard.press('Enter');
}

async function clearSheet(page) {
  await page.click('[data-testid="clear"]');
}

test('first start shows the household budget with formulas computed', async ({ page }) => {
  // 1200+450+180+120+210+150+400+90 = 2800
  await expect(page.locator(CELL('A1'))).toHaveText('Household budget');
  await expect(page.locator(CELL('B13'))).toHaveText('2800');
  // 1200+487.3+165.5+132.75+210+96.4+400+74.2 = 2766.15
  await expect(page.locator(CELL('C13'))).toHaveText('2766.15');
  await expect(page.locator(CELL('D13'))).toHaveText('33.85');
  await expect(page.locator(CELL('B15'))).toHaveText('350');       // 2800/8
  await expect(page.locator(CELL('C16'))).toHaveText('345.76875'); // 2766.15/8
  await expect(page.locator(CELL('C17'))).toHaveText('1200');      // max
  await expect(page.locator(CELL('C18'))).toHaveText('74.2');      // min
  await expect(page.locator(CELL('C19'))).toHaveText('16');        // count of numbers
  await expect(page.locator(CELL('C20'))).toHaveText('33.85');     // IF(2800>=2766.15,...)
  await expect(page.locator(CELL('D5'))).toHaveText('-37.3');      // 450-487.3
  await expect(page.locator(CELL('D7'))).toHaveText('-12.75');     // 120-132.75
  await page.click(CELL('B13'));
  await expect(page.locator(FB)).toHaveValue('=SUM(B4:B11)');
  await expect(page.locator('[data-testid="undo"]')).toBeDisabled();
  await expect(page.locator('[data-testid="redo"]')).toBeDisabled();
});

test('arithmetic: precedence, brackets, unary minus, left association', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'E1', '=2+3*4');
  await expect(page.locator(CELL('E1'))).toHaveText('14');
  await setCell(page, 'E2', '=(2+3)*4');
  await expect(page.locator(CELL('E2'))).toHaveText('20');
  await setCell(page, 'E3', '=-2+5');
  await expect(page.locator(CELL('E3'))).toHaveText('3');
  await setCell(page, 'E4', '=10/4');
  await expect(page.locator(CELL('E4'))).toHaveText('2.5');
  await setCell(page, 'E5', '=2*-3');
  await expect(page.locator(CELL('E5'))).toHaveText('-6');
  await setCell(page, 'E6', '=8-2-3');
  await expect(page.locator(CELL('E6'))).toHaveText('3');
  await setCell(page, 'E7', '=3/2*2');
  await expect(page.locator(CELL('E7'))).toHaveText('3');
  await setCell(page, 'E8', '=((1+2)*(3+4))');
  await expect(page.locator(CELL('E8'))).toHaveText('21');
});

test('cell references recalculate everything that depends on them', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '1');
  await setCell(page, 'A2', '=A1+1');
  await setCell(page, 'A3', '=A2+1');
  await expect(page.locator(CELL('A3'))).toHaveText('3');
  await setCell(page, 'A1', '10');
  await expect(page.locator(CELL('A2'))).toHaveText('11');
  await expect(page.locator(CELL('A3'))).toHaveText('12');
  // capital and small letters are the same
  await setCell(page, 'B1', '=a1+a2');
  await expect(page.locator(CELL('B1'))).toHaveText('21');
});

test('SUM, AVERAGE, MIN, MAX, COUNT over a range count only numbers', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '1');
  await setCell(page, 'A2', 'x');   // text
  await setCell(page, 'A3', '2');
  // A4 stays empty
  await setCell(page, 'B1', '=SUM(A1:A4)');
  await expect(page.locator(CELL('B1'))).toHaveText('3');
  await setCell(page, 'B2', '=COUNT(A1:A4)');
  await expect(page.locator(CELL('B2'))).toHaveText('2');
  await setCell(page, 'B3', '=AVERAGE(A1:A4)');
  await expect(page.locator(CELL('B3'))).toHaveText('1.5');
  await setCell(page, 'B4', '=MIN(A1:A4)');
  await expect(page.locator(CELL('B4'))).toHaveText('1');
  await setCell(page, 'B5', '=MAX(A1:A4)');
  await expect(page.locator(CELL('B5'))).toHaveText('2');
  await setCell(page, 'B6', '=sum(a1:a4)');
  await expect(page.locator(CELL('B6'))).toHaveText('3');
  await setCell(page, 'B7', '=Sum(A1:A4)');
  await expect(page.locator(CELL('B7'))).toHaveText('3');
});

test('IF with < > <= >= = <>', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'C1', '=IF(3>2,10,20)');
  await expect(page.locator(CELL('C1'))).toHaveText('10');
  await setCell(page, 'C2', '=IF(2=2,10,20)');
  await expect(page.locator(CELL('C2'))).toHaveText('10');
  await setCell(page, 'C3', '=IF(1>=2,1,0)');
  await expect(page.locator(CELL('C3'))).toHaveText('0');
  await setCell(page, 'C4', '=IF(2<>3,5,6)');
  await expect(page.locator(CELL('C4'))).toHaveText('5');
  await setCell(page, 'C5', '=IF(2<=2,7,8)');
  await expect(page.locator(CELL('C5'))).toHaveText('7');
  await setCell(page, 'C6', '=IF(3<2,1,0)');
  await expect(page.locator(CELL('C6'))).toHaveText('0');
});

test('errors: #DIV/0!, #CYCLE!, #ERROR!, propagation and recovery', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '=1/0');
  await expect(page.locator(CELL('A1'))).toHaveText('#DIV/0!');
  // the error spreads to the cells that use it
  await setCell(page, 'B1', '=A1+1');
  await expect(page.locator(CELL('B1'))).toHaveText('#DIV/0!');
  // when the cause is gone, the error is gone
  await setCell(page, 'A1', '4');
  await expect(page.locator(CELL('A1'))).toHaveText('4');
  await expect(page.locator(CELL('B1'))).toHaveText('5');
  // self reference
  await setCell(page, 'A3', '=A3');
  await expect(page.locator(CELL('A3'))).toHaveText('#CYCLE!');
  await setCell(page, 'B3', '=A3*2');
  await expect(page.locator(CELL('B3'))).toHaveText('#CYCLE!');
  await setCell(page, 'A3', '7');
  await expect(page.locator(CELL('A3'))).toHaveText('7');
  await expect(page.locator(CELL('B3'))).toHaveText('14');
  // nonsense formula
  await setCell(page, 'D1', '=(1+');
  await expect(page.locator(CELL('D1'))).toHaveText('#ERROR!');
  await setCell(page, 'D2', '=D1+1');
  await expect(page.locator(CELL('D2'))).toHaveText('#ERROR!');
});

test('keyboard: arrows move, shift+arrows select a range, status shows sum/average/count', async ({ page }) => {
  await clearSheet(page);
  await page.click(CELL('E5'));
  await expect(page.locator(ST)).toHaveText('E5');
  await page.keyboard.press('ArrowDown');
  await expect(page.locator(ST)).toHaveText('E6');
  await page.keyboard.press('ArrowRight');
  await expect(page.locator(ST)).toHaveText('F6');
  await page.keyboard.press('Shift+ArrowDown');
  await page.keyboard.press('Shift+ArrowDown');
  await page.keyboard.press('ArrowUp'); // collapses again, one up
  await expect(page.locator(ST)).toHaveText('F7');
  // clamped at the edge
  await page.click(CELL('J30'));
  await page.keyboard.press('ArrowRight');
  await expect(page.locator(ST)).toHaveText('J30');
  await page.keyboard.press('ArrowDown');
  await expect(page.locator(ST)).toHaveText('J30');
});

test('status line shows sum, average and count of the selected range', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '1');
  await setCell(page, 'A2', '2');
  await setCell(page, 'A3', '3');
  await page.click(CELL('A1'));
  await page.keyboard.press('Shift+ArrowDown');
  await page.keyboard.press('Shift+ArrowDown');
  await expect(page.locator(ST)).toContainText('Sum: 6');
  await expect(page.locator(ST)).toContainText('Average: 2');
  await expect(page.locator(ST)).toContainText('Count: 3');
});

test('editing: typing replaces, F2 opens, Enter down, Tab right, Escape cancels, Delete empties', async ({ page }) => {
  await clearSheet(page);
  // typing on a selected cell replaces its content, Enter goes one down
  await setCell(page, 'E1', '5');
  await expect(page.locator(CELL('E1'))).toHaveText('5');
  await expect(page.locator(ST)).toHaveText('E2');
  // F2 opens the cell for editing with its content
  await page.click(CELL('E1'));
  await page.keyboard.press('F2');
  await expect(page.locator(FB)).toHaveValue('5');
  await page.keyboard.type('0');
  await page.keyboard.press('Enter');
  await expect(page.locator(CELL('E1'))).toHaveText('50');
  // Escape cancels
  await page.click(CELL('F2'));
  await page.keyboard.type('9');
  await page.keyboard.press('Escape');
  await expect(page.locator(CELL('F2'))).toHaveText('');
  // Tab confirms and goes one to the right
  await page.click(CELL('E3'));
  await page.keyboard.type('8');
  await page.keyboard.press('Tab');
  await expect(page.locator(CELL('E3'))).toHaveText('8');
  await expect(page.locator(ST)).toHaveText('F3');
  // Delete empties the selected cells
  await setCell(page, 'A1', '1');
  await setCell(page, 'A2', '2');
  await page.click(CELL('A1'));
  await page.keyboard.press('Shift+ArrowDown');
  await page.keyboard.press('Delete');
  await expect(page.locator(CELL('A1'))).toHaveText('');
  await expect(page.locator(CELL('A2'))).toHaveText('');
});

test('formula bar shows the raw content and can edit it', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'E1', '=2*2');
  await expect(page.locator(CELL('E1'))).toHaveText('4');
  await page.click(CELL('E1'));
  await expect(page.locator(FB)).toHaveValue('=2*2');
  await page.click(CELL('E2'));
  await page.fill(FB, '=E1*2');
  await page.keyboard.press('Enter');
  await expect(page.locator(CELL('E2'))).toHaveText('8');
});

test('copy and paste: relative references move, $ parts stay fixed', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '10');
  await setCell(page, 'B1', '=A1*2'); // 20
  await page.click(CELL('B1'));
  await page.keyboard.press('Control+c');
  await page.click(CELL('B3'));
  await page.keyboard.press('Control+v');
  // B3 becomes =B1*2 -> 40
  await expect(page.locator(CELL('B3'))).toHaveText('40');
  await page.click(CELL('B3'));
  await expect(page.locator(FB)).toHaveValue('=B1*2');
  // fully fixed
  await setCell(page, 'C1', '=$A$1*2'); // 20
  await page.click(CELL('C1'));
  await page.keyboard.press('Control+c');
  await page.click(CELL('D4'));
  await page.keyboard.press('Control+v');
  await expect(page.locator(CELL('D4'))).toHaveText('20');
  await page.click(CELL('D4'));
  await expect(page.locator(FB)).toHaveValue('=$A$1*2');
  // mixed: column fixed in one part, row fixed in the other
  // '=A$1+$A1' refers to A1 twice -> 20; shifted by (1,1) it becomes '=B$1+$A2'
  await setCell(page, 'C2', '=A$1+$A1');
  await expect(page.locator(CELL('C2'))).toHaveText('20');
  await page.click(CELL('C2'));
  await page.keyboard.press('Control+c');
  await page.click(CELL('D3'));
  await page.keyboard.press('Control+v');
  await page.click(CELL('D3'));
  await expect(page.locator(FB)).toHaveValue('=B$1+$A2');
  await expect(page.locator(CELL('D3'))).toHaveText('0'); // B1 and A2 are empty
});

test('undo and redo with buttons and Ctrl+Z / Ctrl+Y', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '7');
  await expect(page.locator(CELL('A1'))).toHaveText('7');
  await page.click('[data-testid="undo"]');
  await expect(page.locator(CELL('A1'))).toHaveText('');
  await page.click('[data-testid="redo"]');
  await expect(page.locator(CELL('A1'))).toHaveText('7');
  await page.click(CELL('A1'));
  await page.keyboard.press('Control+z');
  await expect(page.locator(CELL('A1'))).toHaveText('');
  await page.keyboard.press('Control+y');
  await expect(page.locator(CELL('A1'))).toHaveText('7');
  // two changes, undone and redone one by one
  await setCell(page, 'A2', '8');
  await setCell(page, 'A3', '9');
  await page.keyboard.press('Control+z');
  await expect(page.locator(CELL('A3'))).toHaveText('');
  await page.keyboard.press('Control+z');
  await expect(page.locator(CELL('A2'))).toHaveText('');
  await page.keyboard.press('Control+y');
  await page.keyboard.press('Control+y');
  await expect(page.locator(CELL('A2'))).toHaveText('8');
  await expect(page.locator(CELL('A3'))).toHaveText('9');
});

test('clear empties the sheet, undo brings the budget back', async ({ page }) => {
  await expect(page.locator(CELL('A1'))).toHaveText('Household budget');
  await page.click('[data-testid="clear"]');
  await expect(page.locator(CELL('A1'))).toHaveText('');
  await expect(page.locator(CELL('B13'))).toHaveText('');
  await page.click('[data-testid="undo"]');
  await expect(page.locator(CELL('A1'))).toHaveText('Household budget');
});

test('everything is kept in localStorage across a reload', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'E1', '42');
  await setCell(page, 'E2', '=E1+1');
  await page.reload();
  await expect(page.locator(CELL('E1'))).toHaveText('42');
  await expect(page.locator(CELL('E2'))).toHaveText('43');
  await setCell(page, 'E1', '100');
  await expect(page.locator(CELL('E2'))).toHaveText('101');
});

test('typed text is never run as HTML', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', '<b>hi</b>');
  await expect(page.locator(CELL('A1'))).toHaveText('<b>hi</b>');
  const html = await page.locator(CELL('A1')).evaluate(el => el.innerHTML);
  expect(html).not.toContain('<b>');
  await setCell(page, 'A2', '<img src=x onerror="window.__pwn=1">');
  expect(await page.evaluate(() => window.__pwn)).toBeUndefined();
});

test('export downloads the shown values as CSV', async ({ page }) => {
  await clearSheet(page);
  await setCell(page, 'A1', 'a,b'); // needs quoting in CSV
  await setCell(page, 'B1', 'x');
  const [download] = await Promise.all([
    page.waitForEvent('download'),
    page.click('[data-testid="export"]'),
  ]);
  expect(download.suggestedFilename()).toBe('sheet.csv');
  const fs = require('fs');
  const csv = fs.readFileSync(await download.path(), 'utf8');
  // row 1 shows values, quoted where needed, padded to 10 columns
  expect(csv.split('\r\n')[0]).toBe('"a,b",x,,,,,,,,');
});

test('at 375 px the page does not scroll sideways, headers stay in view', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 667 });
  await page.reload();
  const w = await page.evaluate(() => document.documentElement.scrollWidth);
  expect(w).toBeLessThanOrEqual(375);
  expect(await page.evaluate(() => getComputedStyle(document.querySelector('thead th.colh')).position)).toBe('sticky');
  expect(await page.evaluate(() => getComputedStyle(document.querySelector('tbody th')).position)).toBe('sticky');
  // the sheet itself scrolls inside its own area
  const scrolls = await page.evaluate(() => {
    const el = document.getElementById('sheetWrap');
    return el.scrollWidth > el.clientWidth;
  });
  expect(scrolls).toBe(true);
});
