// ---- helpers computed from the task spec, not from the implementation ----
const pad2 = n => String(n).padStart(2, '0');
const iso = d => d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate());
const TODAY = (() => { const d = new Date(); d.setHours(12, 0, 0, 0); return d; })();
const D = n => { const d = new Date(TODAY); d.setDate(d.getDate() + n); return iso(d); };
// example project (from the task: 7 tasks, linked chain), anchored at today-6
// Planning D(-6)+4 -> D(-3); Design D(-2)+5 -> D(2); Implementation D(3)+8 -> D(10);
// Testing D(11)+4 -> D(14); Documentation D(3)+4 -> D(6); Review D(15)+3 -> D(17); Release D(18)+2 -> D(19)
// summary: start D(-6), end D(19), length 26, progress (4*100+5*60+8*20+4*0+4*10+3*0+2*0)/30 = 30

const bar = (page, name) => page.locator(`[data-testid="task-bar"][data-name="${name}"]`);

async function openPanel(page, name) {
  await bar(page, name).click();
  await expect(page.getByTestId('panel')).toBeVisible();
}

async function dragBar(page, name, dx) {
  const bb = await bar(page, name).boundingBox();
  const cx = bb.x + bb.width / 2, cy = bb.y + bb.height / 2;
  await page.mouse.move(cx, cy);
  await page.mouse.down();
  await page.mouse.move(cx + dx, cy, { steps: 6 });
  await page.mouse.up();
}

async function dragHandle(page, name, dx) {
  const h = bar(page, name).locator('[data-testid="resize-handle"]');
  const bb = await h.boundingBox();
  const cx = bb.x + bb.width / 2, cy = bb.y + bb.height / 2;
  await page.mouse.move(cx, cy);
  await page.mouse.down();
  await page.mouse.move(cx + dx, cy, { steps: 6 });
  await page.mouse.up();
}

test('initial example project: 7 tasks, 3+ links, inclusive end dates', async ({ page }) => {
  await expect(page.locator('[data-testid="task-bar"]')).toHaveCount(7);
  await expect(bar(page, 'Planning')).toHaveAttribute('data-start', D(-6));
  await expect(bar(page, 'Planning')).toHaveAttribute('data-end', D(-3)); // 4 days, end included
  await expect(bar(page, 'Design')).toHaveAttribute('data-start', D(-2));
  await expect(bar(page, 'Release')).toHaveAttribute('data-start', D(18));
  await expect(bar(page, 'Release')).toHaveAttribute('data-end', D(19));
  // links: Design, Implementation, Testing, Documentation, Review(x2), Release = 7 arrows
  await expect(page.locator('svg path.link')).toHaveCount(7);
  // bars are keyboard-reachable
  await expect(bar(page, 'Planning')).toHaveAttribute('tabindex', '0');
});

test('header shows months and days, today is marked', async ({ page }) => {
  await expect(page.locator('.month-cell')).not.toHaveCount(0);
  const monthText = await page.locator('.month-cell').first().textContent();
  expect(monthText).toMatch(/[A-Z][a-z]+ \d{4}/);
  await expect(page.locator('.day-cell')).not.toHaveCount(0);
  await expect(page.locator('.day-cell.is-today')).toHaveCount(1);
  await expect(page.locator('.today-line')).toBeVisible();
});

test('summary: start, end, inclusive length, length-weighted progress', async ({ page }) => {
  await expect(page.getByTestId('project-start')).toHaveText(D(-6));
  await expect(page.getByTestId('project-end')).toHaveText(D(19));
  await expect(page.getByTestId('project-length')).toHaveText('26'); // D(19)-D(-6)+1, both ends included
  await expect(page.getByTestId('project-progress')).toHaveText('30'); // 900/30 weighted, rounded
});

test('a task starting March 3 with 3 days ends March 5', async ({ page }) => {
  await openPanel(page, 'Planning');
  await page.getByTestId('field-start').fill('2025-03-03');
  await page.getByTestId('field-length').fill('3');
  await page.getByTestId('save-task').click();
  await expect(page.getByTestId('panel')).toBeHidden();
  await expect(bar(page, 'Planning')).toHaveAttribute('data-start', '2025-03-03');
  await expect(bar(page, 'Planning')).toHaveAttribute('data-end', '2025-03-05');
});

test('panel shows all fields, Save applies name and progress changes', async ({ page }) => {
  await openPanel(page, 'Design');
  await expect(page.getByTestId('field-name')).toHaveValue('Design');
  await expect(page.getByTestId('field-start')).toHaveValue(D(-2));
  await expect(page.getByTestId('field-length')).toHaveValue('5');
  await expect(page.getByTestId('field-progress')).toHaveValue('60');
  const preds = page.getByTestId('field-predecessors');
  await expect(preds).toHaveAttribute('multiple', /.*/);
  const optTexts = await preds.locator('option').allTextContents();
  expect(optTexts).toEqual(expect.arrayContaining(['Planning', 'Implementation', 'Release']));
  expect(optTexts).not.toContain('Design');
  const selected = await preds.evaluate(s => Array.from(s.selectedOptions).map(o => o.textContent));
  expect(selected).toEqual(['Planning']);
  await page.getByTestId('field-name').fill('Design v2');
  await page.getByTestId('field-progress').fill('80');
  await page.getByTestId('save-task').click();
  await expect(page.getByTestId('panel')).toBeHidden();
  await expect(bar(page, 'Design v2')).toBeVisible();
  // new weighted progress: (400 + 5*80 + 160 + 40) / 30 = 1000/30 -> 33
  await expect(page.getByTestId('project-progress')).toHaveText('33');
});

test('Escape closes the panel without changing anything', async ({ page }) => {
  await openPanel(page, 'Design');
  await page.getByTestId('field-name').fill('Changed but not saved');
  await page.getByTestId('field-length').fill('9');
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('panel')).toBeHidden();
  await expect(bar(page, 'Design')).toBeVisible();
  await expect(bar(page, 'Design')).toHaveAttribute('data-start', D(-2));
  await expect(bar(page, 'Design')).toHaveAttribute('data-end', D(2));
});

test('save refuses to start a task before the day after its predecessor ends', async ({ page }) => {
  await openPanel(page, 'Implementation'); // Design ends D(2), so earliest is D(3)
  await page.getByTestId('field-start').fill(D(0));
  await page.getByTestId('save-task').click();
  await expect(bar(page, 'Implementation')).toHaveAttribute('data-start', D(3));
  await expect(page.getByTestId('panel')).toBeHidden();
});

test('successors move forward when a predecessor moves, and never move back on their own', async ({ page }) => {
  await openPanel(page, 'Planning');
  await page.getByTestId('field-start').fill(D(-1)); // +5 days
  await page.getByTestId('save-task').click();
  // Planning now ends D(2): Design must start D(3), Implementation D(8), ..., Release D(23)
  await expect(bar(page, 'Design')).toHaveAttribute('data-start', D(3));
  await expect(bar(page, 'Implementation')).toHaveAttribute('data-start', D(8));
  await expect(bar(page, 'Testing')).toHaveAttribute('data-start', D(16));
  await expect(bar(page, 'Documentation')).toHaveAttribute('data-start', D(8));
  await expect(bar(page, 'Review')).toHaveAttribute('data-start', D(20));
  await expect(bar(page, 'Release')).toHaveAttribute('data-start', D(23));
  await expect(page.getByTestId('project-end')).toHaveText(D(24));
  await expect(page.getByTestId('project-length')).toHaveText('26');
  // move Planning back: successors stay where they were
  await openPanel(page, 'Planning');
  await page.getByTestId('field-start').fill(D(-6));
  await page.getByTestId('save-task').click();
  await expect(bar(page, 'Planning')).toHaveAttribute('data-start', D(-6));
  await expect(bar(page, 'Design')).toHaveAttribute('data-start', D(3));
  await expect(bar(page, 'Release')).toHaveAttribute('data-start', D(23));
  await expect(page.getByTestId('project-end')).toHaveText(D(24));
});

test('a circular link is refused with a message that says why', async ({ page }) => {
  await openPanel(page, 'Design');
  await page.getByTestId('field-predecessors').selectOption({ label: 'Release' });
  await page.getByTestId('save-task').click();
  await expect(page.getByTestId('panel')).toBeVisible();
  await expect(page.getByTestId('message')).toHaveText(/\S/);
  const msg = await page.getByTestId('message').textContent();
  expect(msg.length).toBeGreaterThan(10);
  // nothing was applied
  await expect(bar(page, 'Design')).toHaveAttribute('data-start', D(-2));
  await page.keyboard.press('Escape');
});

test('dragging a bar moves it in whole days, shows the new dates while dragging, and is one undo step', async ({ page }) => {
  const bb = await bar(page, 'Planning').boundingBox();
  const cx = bb.x + bb.width / 2, cy = bb.y + bb.height / 2;
  await page.mouse.move(cx, cy);
  await page.mouse.down();
  await page.mouse.move(cx + 68, cy, { steps: 8 }); // 2 days
  // while dragging: dates visible at the bar
  await expect(page.locator('.bar.dragging .bar-dates')).toBeVisible();
  await expect(page.locator('.bar.dragging .bar-dates')).toContainText(D(-4));
  await page.mouse.up();
  await expect(bar(page, 'Planning')).toHaveAttribute('data-start', D(-4));
  await expect(bar(page, 'Planning')).toHaveAttribute('data-end', D(-1));
  await expect(bar(page, 'Design')).toHaveAttribute('data-start', D(0)); // followed forward
  await expect(page.getByTestId('panel')).toBeHidden(); // no accidental panel from the drag
  // one drag = one undo step
  await page.keyboard.press('Control+z');
  await expect(bar(page, 'Planning')).toHaveAttribute('data-start', D(-6));
  await expect(bar(page, 'Release')).toHaveAttribute('data-start', D(18));
  await page.keyboard.press('Control+y');
  await expect(bar(page, 'Planning')).toHaveAttribute('data-start', D(-4));
});

test('dragging left past the earliest allowed day snaps to the first allowed day', async ({ page }) => {
  // Testing may not start before the day after Implementation ends: D(3)+8 = D(11)
  await dragBar(page, 'Testing', -240);
  await expect(bar(page, 'Testing')).toHaveAttribute('data-start', D(11));
  await expect(bar(page, 'Testing')).toHaveAttribute('data-end', D(14));
});

test('dragging the right edge changes the length; successors follow', async ({ page }) => {
  await dragHandle(page, 'Planning', 34); // 4 -> 5 days
  await expect(bar(page, 'Planning')).toHaveAttribute('data-end', D(-2));
  await expect(bar(page, 'Planning')).toHaveAttribute('data-start', D(-6));
  // Planning now ends D(-2), so Design must move to D(-1)
  await expect(bar(page, 'Design')).toHaveAttribute('data-start', D(-1));
  await page.keyboard.press('Control+z');
  await expect(bar(page, 'Planning')).toHaveAttribute('data-end', D(-3));
  await expect(bar(page, 'Design')).toHaveAttribute('data-start', D(-2));
});

test('undo and redo buttons', async ({ page }) => {
  await expect(page.getByTestId('undo')).toBeDisabled();
  await expect(page.getByTestId('redo')).toBeDisabled();
  await openPanel(page, 'Design');
  await page.getByTestId('field-name').fill('Design v2');
  await page.getByTestId('save-task').click();
  await expect(page.getByTestId('undo')).toBeEnabled();
  await page.getByTestId('undo').click();
  await expect(bar(page, 'Design')).toBeVisible();
  await expect(page.getByTestId('redo')).toBeEnabled();
  await page.getByTestId('redo').click();
  await expect(bar(page, 'Design v2')).toBeVisible();
});

test('delete removes the task and its links, undo restores it', async ({ page }) => {
  await openPanel(page, 'Documentation');
  await page.getByTestId('delete-task').click();
  await expect(page.getByTestId('panel')).toBeHidden();
  await expect(page.locator('[data-testid="task-bar"]')).toHaveCount(6);
  await expect(page.locator('svg path.link')).toHaveCount(5); // 7 links, 2 involved Documentation
  await page.getByTestId('undo').click();
  await expect(page.locator('[data-testid="task-bar"]')).toHaveCount(7);
  await expect(page.locator('svg path.link')).toHaveCount(7);
});

test('add-task appends a task after the last one', async ({ page }) => {
  await page.getByTestId('add-task').click();
  await expect(page.locator('[data-testid="task-bar"]')).toHaveCount(8);
  await expect(bar(page, 'New task')).toHaveAttribute('data-start', D(20)); // day after Release ends D(19)
  await expect(bar(page, 'New task')).toHaveAttribute('data-end', D(22));
  await page.getByTestId('undo').click();
  await expect(page.locator('[data-testid="task-bar"]')).toHaveCount(7);
});

test('everything survives a reload; undo still works after reload', async ({ page }) => {
  await openPanel(page, 'Design');
  await page.getByTestId('field-name').fill('Design kept');
  await page.getByTestId('save-task').click();
  await page.reload();
  await expect(bar(page, 'Design kept')).toBeVisible();
  await expect(bar(page, 'Design kept')).toHaveAttribute('data-start', D(-2));
  await page.keyboard.press('Control+z');
  await expect(bar(page, 'Design')).toBeVisible();
});

test('task names are never run as HTML', async ({ page }) => {
  await openPanel(page, 'Design');
  await page.getByTestId('field-name').fill('<img src=x onerror="window.__pwned=1">');
  await page.getByTestId('save-task').click();
  expect(await page.locator('img').count()).toBe(0);
  expect(await page.evaluate(() => window.__pwned)).toBeUndefined();
  await expect(bar(page, '<img src=x onerror="window.__pwned=1">')).toBeVisible();
});

test('at 375 px the chart scrolls inside its own area, the page does not scroll sideways', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 700 });
  const doc = await page.evaluate(() => document.documentElement);
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(375);
  const scroll = await page.evaluate(() => {
    const c = document.getElementById('chart');
    return { sw: c.scrollWidth, cw: c.clientWidth };
  });
  expect(scroll.sw).toBeGreaterThan(scroll.cw); // chart has its own horizontal scroll
});
