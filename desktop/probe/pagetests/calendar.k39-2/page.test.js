/* ---------- helpers ---------- */
const pad = n => String(n).padStart(2, '0');
const dkey = d => d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate());
const addDays = (d, n) => { const x = new Date(d.getFullYear(), d.getMonth(), d.getDate()); x.setDate(x.getDate() + n); return x; };
const mondayOf = d => { const x = new Date(d.getFullYear(), d.getMonth(), d.getDate()); x.setDate(x.getDate() - ((x.getDay() + 6) % 7)); return x; };

async function dayLoc(page, dk) { return page.locator(`[data-testid="day"][data-date="${dk}"]`); }
async function pt(page, dk, min) {
  const b = await dayLoc(page, dk).boundingBox();
  return { x: b.x + b.width / 2, y: b.y + b.height * min / 1440 };
}
async function scrollMinuteTo(page, dk, min, viewportY) {
  await page.evaluate(([dk, min, vy]) => {
    const sc = document.getElementById('scroller');
    const day = document.querySelector(`[data-testid="day"][data-date="${dk}"]`);
    const sr = sc.getBoundingClientRect(), dr = day.getBoundingClientRect();
    sc.scrollTop += (dr.top + dr.height * min / 1440) - (sr.top + vy);
  }, [dk, min, viewportY]);
  await page.waitForTimeout(60);
}
async function dragMouse(page, from, to) {
  await page.mouse.move(from.x, from.y);
  await page.mouse.down();
  await page.mouse.move((from.x + to.x) / 2, (from.y + to.y) / 2, { steps: 5 });
  await page.mouse.move(to.x, to.y, { steps: 5 });
  await page.mouse.up();
  await page.waitForTimeout(60);
}
/* grab an event near its top, never on the resize handle at its lower edge */
function grabPoint(box) {
  return { x: box.x + box.width / 2, y: box.y + Math.min(6, box.height * 0.3) };
}

/* ---------- first start / structure ---------- */

test('first start: seven day columns of the current week, scrollable hours, 8 events, two at the same time', async ({ page }) => {
  const mon = mondayOf(new Date());
  for (let i = 0; i < 7; i++) {
    await expect(page.locator(`[data-testid="day"][data-date="${dkey(addDays(mon, i))}"]`)).toHaveCount(1);
  }
  // hours 0 to 24 in a scrollable area
  await expect(page.locator('.hour-label')).toHaveCount(24);
  expect(await page.evaluate(() => {
    const s = document.getElementById('scroller');
    return s.scrollHeight > s.clientHeight;
  })).toBe(true);
  // opened so that the working day is in view
  expect(await page.evaluate(() => document.getElementById('scroller').scrollTop)).toBeGreaterThan(200);

  const evs = page.locator('[data-testid="event"]');
  // 7 standup showings + 7 single events
  await expect(evs).toHaveCount(14);
  expect(await evs.evaluateAll(els => new Set(els.map(e => e.dataset.ev)).size)).toBe(8);
  // two of them at the same time (Friday 09:30)
  const fri = dkey(addDays(mon, 4));
  await expect(page.locator(`[data-title="Deep work"][data-date="${fri}"]`)).toHaveAttribute('data-start', fri + 'T09:30');
  await expect(page.locator(`[data-title="Code review"][data-date="${fri}"]`)).toHaveAttribute('data-start', fri + 'T09:30');
});

test('events carry title, start and end as YYYY-MM-DDTHH:MM', async ({ page }) => {
  const evs = page.locator('[data-testid="event"]');
  const n = await evs.count();
  expect(n).toBe(14);
  for (let i = 0; i < n; i++) {
    const el = evs.nth(i);
    expect(await el.getAttribute('data-start')).toMatch(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/);
    expect(await el.getAttribute('data-end')).toMatch(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/);
    expect((await el.getAttribute('data-title')).length).toBeGreaterThan(0);
  }
});

test('today is marked and the present time is shown', async ({ page }) => {
  const tk = dkey(new Date());
  const line = page.locator(`[data-testid="day"][data-date="${tk}"] .now-line`);
  await expect(line).toHaveCount(1);
  const top = await line.evaluate(el => parseFloat(el.style.top));
  const now = new Date();
  const nowMin = now.getHours() * 60 + now.getMinutes();
  expect(Math.abs(top - nowMin / 60 * 72)).toBeLessThan(72);
});

test('day totals: planned hours per day, overlaps counted once', async ({ page }) => {
  const mon = mondayOf(new Date());
  const total = async (i, v) =>
    await expect(page.locator(`[data-testid="day-total"][data-date="${dkey(addDays(mon, i))}"]`)).toHaveText(v);
  await total(0, '1.75'); // 0:15 + 1:30
  await total(1, '1.5');
  await total(2, '1.5');
  await total(3, '0.75');
  await total(4, '1.5');  // two overlapping 1.5 h events count once
  await total(5, '2.5');
  await total(6, '0.25');
});

/* ---------- navigation ---------- */

test('prev/next/today navigation and the week label above', async ({ page }) => {
  const mon = mondayOf(new Date());
  const label = page.locator('#weekLabel');
  await expect(label).toContainText(String(mon.getDate()));
  await page.getByTestId('prev-week').click();
  await expect(label).toContainText(String(addDays(mon, -7).getDate()));
  await expect(page.locator(`[data-testid="day"][data-date="${dkey(addDays(mon, -7))}"]`)).toHaveCount(1);
  await page.getByTestId('next-week').click();
  await page.getByTestId('next-week').click();
  await expect(page.locator(`[data-testid="day"][data-date="${dkey(addDays(mon, 7))}"]`)).toHaveCount(1);
  await page.getByTestId('today').click();
  await expect(label).toContainText(String(mon.getDate()));
  await expect(page.locator(`[data-testid="day"][data-date="${dkey(mon)}"]`)).toHaveCount(1);
});

/* ---------- creating ---------- */

test('drag over free space creates an event with the dragged times; Escape leaves nothing behind', async ({ page }) => {
  const mon = mondayOf(new Date());
  const wed = dkey(addDays(mon, 2));
  const before = await page.locator('[data-testid="event"]').count();
  const a = await pt(page, wed, 600), b = await pt(page, wed, 750);
  await dragMouse(page, a, b);
  await expect(page.getByTestId('panel')).toBeVisible();
  await expect(page.getByTestId('field-start')).toHaveValue(wed + 'T10:00');
  await expect(page.getByTestId('field-end')).toHaveValue(wed + 'T12:30');
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('panel')).toBeHidden();
  expect(await page.locator('[data-testid="event"]').count()).toBe(before);
  // again, now save it
  await dragMouse(page, a, b);
  await page.getByTestId('field-title').fill('Planning');
  await page.getByTestId('save-event').click();
  await expect(page.locator('[data-testid="event"]')).toHaveCount(before + 1);
  await expect(page.locator('[data-title="Planning"]')).toHaveAttribute('data-start', wed + 'T10:00');
  await expect(page.locator('[data-title="Planning"]')).toHaveAttribute('data-end', wed + 'T12:30');
});

test('the new-event button opens the panel; delete is not offered; until is off for "none"', async ({ page }) => {
  await page.getByTestId('new-event').click();
  await expect(page.getByTestId('panel')).toBeVisible();
  await expect(page.getByTestId('field-title')).toHaveValue('');
  await expect(page.getByTestId('delete-event')).toBeHidden();
  await expect(page.getByTestId('field-until')).toBeDisabled();
  await page.getByTestId('field-title').fill('From button');
  await page.getByTestId('save-event').click();
  await expect(page.locator('[data-title="From button"]')).toHaveCount(1);
});

test('a new daily event appears on several days, last day included', async ({ page }) => {
  const mon = mondayOf(new Date());
  const tue = dkey(addDays(mon, 1)), thu = dkey(addDays(mon, 3));
  const a = await pt(page, tue, 900), b = await pt(page, tue, 945);
  await dragMouse(page, a, b);
  await page.getByTestId('field-title').fill('Evening run');
  await page.getByTestId('field-repeat').selectOption('daily');
  await expect(page.getByTestId('field-until')).toBeEnabled();
  await page.getByTestId('field-until').fill(thu);
  await page.getByTestId('save-event').click();
  await expect(page.locator('[data-title="Evening run"]')).toHaveCount(3); // Tue, Wed, Thu
  await expect(page.locator(`[data-title="Evening run"][data-date="${thu}"]`)).toHaveAttribute('data-end', thu + 'T15:45');
});

/* ---------- editing ---------- */

test('click opens the panel with its fields; changes apply on Save', async ({ page }) => {
  const mon = mondayOf(new Date());
  const tue = dkey(addDays(mon, 1));
  await page.locator('[data-title="Project sync"]').click();
  await expect(page.getByTestId('panel')).toBeVisible();
  await expect(page.getByTestId('field-title')).toHaveValue('Project sync');
  await expect(page.getByTestId('field-start')).toHaveValue(tue + 'T13:00');
  await expect(page.getByTestId('field-end')).toHaveValue(tue + 'T14:30');
  await expect(page.getByTestId('field-repeat')).toHaveValue('none');
  const vals = await page.getByTestId('field-repeat').evaluate(s => [...s.options].map(o => o.value));
  expect(vals).toEqual(['none', 'daily', 'weekly']);
  await page.getByTestId('field-title').fill('Sync 2');
  await page.getByTestId('field-end').fill(tue + 'T15:00');
  await page.getByTestId('save-event').click();
  await expect(page.getByTestId('panel')).toBeHidden();
  await expect(page.locator('[data-title="Sync 2"]')).toHaveAttribute('data-end', tue + 'T15:00');
  await expect(page.locator('[data-title="Project sync"]')).toHaveCount(0);
});

test('Escape closes the panel without changing anything', async ({ page }) => {
  await page.locator('[data-title="Dentist"]').click();
  await page.getByTestId('field-title').fill('Changed');
  await page.keyboard.press('Escape');
  await expect(page.getByTestId('panel')).toBeHidden();
  await expect(page.locator('[data-title="Dentist"]')).toHaveCount(1);
  await expect(page.locator('[data-title="Changed"]')).toHaveCount(0);
});

test('invalid ends are refused with a message that says why', async ({ page }) => {
  const mon = mondayOf(new Date());
  const tue = dkey(addDays(mon, 1)), wed = dkey(addDays(mon, 2));
  await page.locator('[data-title="Project sync"]').click();
  const msg = page.getByTestId('message');
  await page.getByTestId('field-end').fill(tue + 'T12:00');            // before the start
  await page.getByTestId('save-event').click();
  await expect(msg).toBeVisible();
  await expect(msg).toContainText('after the start');
  await page.getByTestId('field-end').fill(wed + 'T14:30');            // another day
  await page.getByTestId('save-event').click();
  await expect(msg).toContainText('same day');
  await page.getByTestId('field-start').fill(tue + 'T23:00');
  await page.getByTestId('field-end').fill(tue + 'T23:50');            // after 23:45
  await page.getByTestId('save-event').click();
  await expect(msg).toContainText('23:45');
  await page.getByTestId('field-start').fill(tue + 'T10:00');
  await page.getByTestId('field-end').fill(tue + 'T10:05');            // under 15 minutes
  await page.getByTestId('save-event').click();
  await expect(msg).toContainText('15 minutes');
  await page.keyboard.press('Escape');
  await expect(page.locator('[data-title="Project sync"]')).toHaveCount(1);
});

test('Delete removes the event', async ({ page }) => {
  await page.locator('[data-title="Dentist"]').click();
  await page.getByTestId('delete-event').click();
  await expect(page.getByTestId('panel')).toBeHidden();
  await expect(page.locator('[data-title="Dentist"]')).toHaveCount(0);
});

test('events are focusable and Enter opens the panel', async ({ page }) => {
  await page.locator('[data-title="Dentist"]').focus();
  await page.keyboard.press('Enter');
  await expect(page.getByTestId('panel')).toBeVisible();
  await expect(page.getByTestId('field-title')).toHaveValue('Dentist');
});

/* ---------- dragging: move ---------- */

test('dragging moves an event, snaps to 15 minutes and keeps the length', async ({ page }) => {
  const mon = mondayOf(new Date());
  const monK = dkey(mon);
  const ev = page.locator('[data-title="Team meeting"]');
  const b = await ev.boundingBox();
  const g = grabPoint(b);
  await dragMouse(page, g, { x: g.x, y: g.y + 30.5 }); // 25.4 min -> snaps to 30
  await expect(ev).toHaveAttribute('data-start', monK + 'T10:30');
  await expect(ev).toHaveAttribute('data-end', monK + 'T12:00');
  const h = (await ev.boundingBox()).height;
  expect(Math.abs(h - (90 / 60 * 72 - 2))).toBeLessThan(3); // length kept
});

test('dragging to another day moves it there at the same time', async ({ page }) => {
  const mon = mondayOf(new Date());
  const tueK = dkey(addDays(mon, 1));
  const ev = page.locator('[data-title="Team meeting"]');
  const b = await ev.boundingBox();
  const tb = await dayLoc(page, tueK).boundingBox();
  await dragMouse(page, grabPoint(b), { x: tb.x + tb.width / 2, y: b.y + 20 });
  await expect(ev).toHaveAttribute('data-date', tueK);
  await expect(ev).toHaveAttribute('data-start', tueK + 'T10:00');
  await expect(ev).toHaveAttribute('data-end', tueK + 'T11:30');
});

test('nothing can be dragged past 23:45', async ({ page }) => {
  const mon = mondayOf(new Date());
  const thu = dkey(addDays(mon, 3));
  await scrollMinuteTo(page, thu, 960, 120);
  const ev = page.locator('[data-title="Dentist"]');
  const b = await ev.boundingBox();
  const g = grabPoint(b);
  await dragMouse(page, g, { x: g.x, y: g.y + 600 });
  await expect(ev).toHaveAttribute('data-start', thu + 'T23:00');
  await expect(ev).toHaveAttribute('data-end', thu + 'T23:45');
});

test('nothing can be dragged above 0:00', async ({ page }) => {
  const mon = mondayOf(new Date());
  const monK = dkey(mon);
  await scrollMinuteTo(page, monK, 540, 640);
  const ev = page.locator(`[data-title="Daily standup"][data-date="${monK}"]`);
  const b = await ev.boundingBox();
  const g = grabPoint(b);
  await dragMouse(page, g, { x: g.x, y: 5 });
  await expect(ev).toHaveAttribute('data-start', monK + 'T00:00');
  await expect(ev).toHaveAttribute('data-end', monK + 'T00:15');
});

/* ---------- dragging: resize ---------- */

test('dragging the lower edge changes the end, snapped, start kept', async ({ page }) => {
  const mon = mondayOf(new Date());
  const fri = dkey(addDays(mon, 4));
  const ev = page.locator('[data-title="Deep work"]');
  const b = await ev.boundingBox();
  await dragMouse(page, { x: b.x + b.width / 2, y: b.y + b.height - 2 }, { x: b.x + b.width / 2, y: b.y + b.height + 70 });
  await expect(ev).toHaveAttribute('data-start', fri + 'T09:30');
  await expect(ev).toHaveAttribute('data-end', fri + 'T12:00');
});

test('an event cannot be made shorter than 15 minutes', async ({ page }) => {
  const mon = mondayOf(new Date());
  const monK = dkey(mon);
  await scrollMinuteTo(page, monK, 540, 300);
  const ev = page.locator(`[data-title="Daily standup"][data-date="${monK}"]`);
  const b = await ev.boundingBox();
  await dragMouse(page, { x: b.x + b.width / 2, y: b.y + b.height - 2 }, { x: b.x + b.width / 2, y: b.y + b.height - 200 });
  await expect(ev).toHaveAttribute('data-start', monK + 'T09:00');
  await expect(ev).toHaveAttribute('data-end', monK + 'T09:15');
});

test('the end cannot be resized past 23:45', async ({ page }) => {
  const mon = mondayOf(new Date());
  const thu = dkey(addDays(mon, 3));
  await scrollMinuteTo(page, thu, 960, 100);
  const ev = page.locator('[data-title="Dentist"]');
  const b = await ev.boundingBox();
  await dragMouse(page, { x: b.x + b.width / 2, y: b.y + b.height - 2 }, { x: b.x + b.width / 2, y: b.y + b.height + 500 });
  await expect(ev).toHaveAttribute('data-start', thu + 'T16:00');
  await expect(ev).toHaveAttribute('data-end', thu + 'T23:45');
});

/* ---------- repetition ---------- */

test('dragging one showing two hours later moves every showing two hours later', async ({ page }) => {
  const mon = mondayOf(new Date());
  const monK = dkey(mon), sunK = dkey(addDays(mon, 6));
  const standups = page.locator('[data-title="Daily standup"]');
  await expect(standups).toHaveCount(7);
  const ev = page.locator(`[data-title="Daily standup"][data-date="${monK}"]`);
  const b = await ev.boundingBox();
  const g = grabPoint(b);
  await dragMouse(page, g, { x: g.x, y: g.y + 144 }); // 2 hours
  await expect(standups).toHaveCount(7);
  for (let i = 0; i < 7; i++) {
    const dk = dkey(addDays(mon, i));
    await expect(page.locator(`[data-title="Daily standup"][data-date="${dk}"]`)).toHaveAttribute('data-start', dk + 'T11:00');
    await expect(page.locator(`[data-title="Daily standup"][data-date="${dk}"]`)).toHaveAttribute('data-end', dk + 'T11:15');
  }
  // overlapping total now counts once: 10:00-11:30 union 11:00-11:15 = 1.5 h
  await expect(page.locator(`[data-testid="day-total"][data-date="${monK}"]`)).toHaveText('1.5');
  // one undo reverts the whole series
  await page.getByTestId('undo').click();
  await expect(page.locator(`[data-title="Daily standup"][data-date="${sunK}"]`)).toHaveAttribute('data-start', sunK + 'T09:00');
  await expect(page.locator(`[data-testid="day-total"][data-date="${monK}"]`)).toHaveText('1.75');
});

test('saving a showing retimes and retitles the whole series', async ({ page }) => {
  const mon = mondayOf(new Date());
  const thuK = dkey(addDays(mon, 3)), sunK = dkey(addDays(mon, 6));
  await page.locator(`[data-title="Daily standup"][data-date="${thuK}"]`).click();
  await page.getByTestId('field-title').fill('Standup!');
  await page.getByTestId('field-end').fill(thuK + 'T09:45'); // +30 min on this showing
  await page.getByTestId('save-event').click();
  const all = page.locator('[data-title="Standup!"]');
  await expect(all).toHaveCount(7);
  await expect(page.locator(`[data-title="Standup!"][data-date="${sunK}"]`)).toHaveAttribute('data-start', sunK + 'T09:00');
  await expect(page.locator(`[data-title="Standup!"][data-date="${sunK}"]`)).toHaveAttribute('data-end', sunK + 'T09:45');
});

test('deleting a showing deletes the whole series; undo restores it', async ({ page }) => {
  await page.locator('[data-title="Daily standup"]').first().click();
  await page.getByTestId('delete-event').click();
  await expect(page.locator('[data-title="Daily standup"]')).toHaveCount(0);
  await page.getByTestId('undo').click();
  await expect(page.locator('[data-title="Daily standup"]')).toHaveCount(7);
});

/* ---------- layout of overlaps and touching events ---------- */

test('overlapping events stand side by side, none covers another', async ({ page }) => {
  const mon = mondayOf(new Date());
  const fri = dkey(addDays(mon, 4));
  const col = (await dayLoc(page, fri).boundingBox()).width;
  const deep = await page.locator('[data-title="Deep work"]').boundingBox();
  const code = await page.locator('[data-title="Code review"]').boundingBox();
  expect(Math.abs(deep.x - code.x)).toBeGreaterThan(8);
  expect(deep.width).toBeLessThan(col * 0.75);
  expect(code.width).toBeLessThan(col * 0.75);
  expect(deep.width).toBeGreaterThan(col * 0.2);
});

test('events that only touch keep the full width and count once in the total', async ({ page }) => {
  const mon = mondayOf(new Date());
  const sat = dkey(addDays(mon, 5));
  await scrollMinuteTo(page, sat, 1080, 200); // 18:00
  const a = await pt(page, sat, 1080), b = await pt(page, sat, 1140);
  await dragMouse(page, a, b);
  await page.getByTestId('field-title').fill('Evening prep');
  await page.getByTestId('save-event').click();
  const col = (await dayLoc(page, sat).boundingBox()).width;
  const prep = await page.locator('[data-title="Evening prep"]').boundingBox();
  const games = await page.locator('[data-title="Board games"]').boundingBox();
  expect(prep.width).toBeGreaterThan(col * 0.8);
  expect(games.width).toBeGreaterThan(col * 0.8);
  // 1 h + 2.5 h, touching: 3.5 planned hours
  await expect(page.locator(`[data-testid="day-total"][data-date="${sat}"]`)).toHaveText('3.5');
});

/* ---------- undo / redo / storage ---------- */

test('undo and redo start disabled', async ({ page }) => {
  await expect(page.getByTestId('undo')).toBeDisabled();
  await expect(page.getByTestId('redo')).toBeDisabled();
});

test('undo/redo with buttons and Ctrl+Z / Ctrl+Y; one drag is one step', async ({ page }) => {
  const mon = mondayOf(new Date());
  const monK = dkey(mon);
  const ev = page.locator('[data-title="Team meeting"]');
  const b = await ev.boundingBox();
  const g = grabPoint(b);
  await dragMouse(page, g, { x: g.x, y: g.y + 72 }); // one drag: +1 h
  await expect(ev).toHaveAttribute('data-start', monK + 'T11:00');
  await page.keyboard.press('Control+z');            // the whole drag reverts in one step
  await expect(ev).toHaveAttribute('data-start', monK + 'T10:00');
  await page.keyboard.press('Control+y');
  await expect(ev).toHaveAttribute('data-start', monK + 'T11:00');
  await page.getByTestId('undo').click();
  await expect(ev).toHaveAttribute('data-start', monK + 'T10:00');
  await page.getByTestId('redo').click();
  await expect(ev).toHaveAttribute('data-start', monK + 'T11:00');
});

test('everything is kept in localStorage and survives a reload', async ({ page }) => {
  const mon = mondayOf(new Date());
  const tue = dkey(addDays(mon, 1));
  const a = await pt(page, tue, 600), b = await pt(page, tue, 660);
  await dragMouse(page, a, b);
  await page.getByTestId('field-title').fill('Persisted');
  await page.getByTestId('save-event').click();
  expect(await page.evaluate(() => !!localStorage.getItem('week-calendar-v1'))).toBe(true);
  await page.reload();
  await expect(page.locator('[data-title="Persisted"]')).toHaveCount(1);
  await expect(page.locator('[data-title="Persisted"]')).toHaveAttribute('data-start', tue + 'T10:00');
  // the undo history survives too
  await page.getByTestId('undo').click();
  await expect(page.locator('[data-title="Persisted"]')).toHaveCount(0);
});

/* ---------- safety ---------- */

test('text typed by the user is never run as HTML', async ({ page }) => {
  const evil = '<img src=x onerror="window.__pwned=1"><b>bold</b>';
  await page.getByTestId('new-event').click();
  await page.getByTestId('field-title').fill(evil);
  await page.getByTestId('save-event').click();
  const t = page.locator('[data-testid="event"]').filter({ hasText: 'bold' }).first();
  const inner = await t.evaluate(el => el.querySelector('.e-title').innerHTML);
  expect(inner).not.toContain('<img');
  expect(inner).not.toContain('<b');
  expect(await page.evaluate(() => window.__pwned)).toBeUndefined();
  expect(await t.getAttribute('data-title')).toBe(evil);
});

/* ---------- small screens ---------- */

test('at 375 px it stays usable and does not scroll sideways', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 700 });
  await page.waitForTimeout(300); // debounced re-render on resize
  await expect(page.locator('[data-testid="event"]').first()).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(375);
  const mon = mondayOf(new Date());
  const tue = dkey(addDays(mon, 1));
  const a = await pt(page, tue, 600), b = await pt(page, tue, 660);
  await dragMouse(page, a, b);
  await expect(page.getByTestId('panel')).toBeVisible();
  await expect(page.getByTestId('field-start')).toHaveValue(tue + 'T10:00');
  await page.getByTestId('field-title').fill('Mobile');
  await page.getByTestId('save-event').click();
  await expect(page.locator('[data-title="Mobile"]')).toHaveCount(1);
});
