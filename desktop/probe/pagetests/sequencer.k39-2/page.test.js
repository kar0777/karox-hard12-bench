// ── helpers ─────────────────────────────────────────────────────────────────
const row = (page, r) => page.locator('[data-testid="row"]').nth(r);
const step = (page, r, c) => row(page, r).locator('[data-testid="step"]').nth(c);

async function setRange(page, testid, value) {
  await page.getByTestId(testid).evaluate((el, v) => {
    el.value = v;
    el.dispatchEvent(new Event('input', { bubbles: true }));
  }, String(value));
}
async function setVol(page, r, v) {
  await row(page, r).getByTestId('volume').evaluate((el, val) => {
    el.value = val;
    el.dispatchEvent(new Event('input', { bubbles: true }));
  }, String(v));
}
async function grooveSignature(page) {
  return page.evaluate(() => {
    const out = [];
    document.querySelectorAll('[data-testid="row"]').forEach(r => {
      const s = [];
      r.querySelectorAll('[data-testid="step"]').forEach(st =>
        s.push(st.dataset.on + (st.dataset.accent === 'true' ? '+' : '')));
      out.push(s.join(''));
    });
    return out.join('|');
  });
}
// Follows the visible playhead and returns [{c, t}] for n consecutive column changes.
async function collectColumns(page, n, timeoutMs) {
  return page.evaluate(({ n, timeoutMs }) => new Promise((resolve, reject) => {
    const seq = [];
    const t0 = performance.now();
    const iv = setInterval(() => {
      if (performance.now() - t0 > timeoutMs) { clearInterval(iv); reject(new Error('timeout waiting for playhead')); return; }
      const el = document.querySelector('[data-testid="step"][data-now="true"]');
      if (!el) return;
      const c = +el.dataset.c;
      if (seq.length && seq[seq.length - 1].c === c) return;
      if (seq.length && c !== (seq[seq.length - 1].c + 1) % 16) { clearInterval(iv); reject(new Error('playhead skipped a column')); return; }
      seq.push({ c, t: performance.now() - t0 });
      if (seq.length >= n) { clearInterval(iv); resolve(seq); }
    }, 5);
  }), { n, timeoutMs });
}

// ── tests ───────────────────────────────────────────────────────────────────

test('grid: 8 rows x 16 steps, required instruments, per-row controls, initial pattern states', async ({ page }) => {
  await expect(page.locator('[data-testid="row"]')).toHaveCount(8);
  for (let r = 0; r < 8; r++)
    await expect(row(page, r).locator('[data-testid="step"]')).toHaveCount(16);

  const names = (await Promise.all(
    Array.from({ length: 8 }, (_, r) => row(page, r).textContent())
  )).join(' ').toLowerCase();
  for (const n of ['bass', 'snare', 'closed hat', 'open hat', 'clap'])
    expect(names).toContain(n);

  await expect(page.getByTestId('mute')).toHaveCount(8);
  await expect(page.getByTestId('solo')).toHaveCount(8);
  await expect(page.getByTestId('volume')).toHaveCount(8);
  const vol = row(page, 0).getByTestId('volume');
  await expect(vol).toHaveAttribute('type', 'range');
  await expect(vol).toHaveAttribute('min', '0');
  await expect(vol).toHaveAttribute('max', '100');

  await expect(page.getByTestId('tempo')).toHaveAttribute('min', '60');
  await expect(page.getByTestId('tempo')).toHaveAttribute('max', '200');
  await expect(page.getByTestId('swing')).toHaveAttribute('min', '0');
  await expect(page.getByTestId('swing')).toHaveAttribute('max', '100');

  await expect(page.getByTestId('pattern-a')).toHaveAttribute('data-state', 'shown');
  for (const p of ['b', 'c', 'd'])
    await expect(page.getByTestId('pattern-' + p)).toHaveAttribute('data-state', 'idle');
});

test('click toggles a step; shift+click accents; shift+click again makes it normal; Enter works on a focused step', async ({ page }) => {
  const s = step(page, 0, 1); // an off step in the default groove
  await expect(s).toHaveAttribute('data-on', 'false');
  await expect(s).toHaveAttribute('data-accent', 'false');

  await s.click();
  await expect(s).toHaveAttribute('data-on', 'true');
  await expect(s).toHaveAttribute('data-accent', 'false');
  await s.click();
  await expect(s).toHaveAttribute('data-on', 'false');

  // shift+click on an off step: on and loud; once more: back to normal (still on)
  await s.click({ modifiers: ['Shift'] });
  await expect(s).toHaveAttribute('data-on', 'true');
  await expect(s).toHaveAttribute('data-accent', 'true');
  await s.click({ modifiers: ['Shift'] });
  await expect(s).toHaveAttribute('data-on', 'true');
  await expect(s).toHaveAttribute('data-accent', 'false');
  await s.click();
  await expect(s).toHaveAttribute('data-on', 'false');

  // same on a step that is already on
  const s2 = step(page, 0, 2);
  await s2.click();
  await s2.click({ modifiers: ['Shift'] });
  await expect(s2).toHaveAttribute('data-accent', 'true');
  await s2.click({ modifiers: ['Shift'] });
  await expect(s2).toHaveAttribute('data-accent', 'false');
  await expect(s2).toHaveAttribute('data-on', 'true');

  // keyboard: focus a step and press Enter
  const k = step(page, 0, 5);
  await k.focus();
  await page.keyboard.press('Enter');
  await expect(k).toHaveAttribute('data-on', 'true');
  await page.keyboard.press('Enter');
  await expect(k).toHaveAttribute('data-on', 'false');
});

test('pressing and moving paints a whole stroke to what the first step became; one stroke is one undo step', async ({ page }) => {
  // stroke to "on" over three off steps
  for (const c of [2, 3, 4]) await expect(step(page, 0, c)).toHaveAttribute('data-on', 'false');
  const b2 = await step(page, 0, 2).boundingBox();
  const b3 = await step(page, 0, 3).boundingBox();
  const b4 = await step(page, 0, 4).boundingBox();
  await page.mouse.move(b2.x + b2.width / 2, b2.y + b2.height / 2);
  await page.mouse.down();
  await page.mouse.move(b3.x + b3.width / 2, b3.y + b3.height / 2);
  await page.mouse.move(b4.x + b4.width / 2, b4.y + b4.height / 2);
  await page.mouse.up();
  for (const c of [2, 3, 4]) {
    await expect(step(page, 0, c)).toHaveAttribute('data-on', 'true');
    await expect(step(page, 0, c)).toHaveAttribute('data-accent', 'false');
  }
  await expect(step(page, 0, 6)).toHaveAttribute('data-on', 'true'); // untouched groove step stays on

  await page.getByTestId('undo').click(); // the whole stroke reverts at once
  for (const c of [2, 3, 4]) await expect(step(page, 0, c)).toHaveAttribute('data-on', 'false');
  await page.getByTestId('redo').click();
  for (const c of [2, 3, 4]) await expect(step(page, 0, c)).toHaveAttribute('data-on', 'true');

  // stroke starting on an on step: it turns off and paints the next one off too (no per-step toggling)
  const b14 = await step(page, 0, 14).boundingBox();
  const b13 = await step(page, 0, 13).boundingBox();
  await page.mouse.move(b14.x + b14.width / 2, b14.y + b14.height / 2);
  await page.mouse.down();
  await page.mouse.move(b13.x + b13.width / 2, b13.y + b13.height / 2);
  await page.mouse.up();
  await expect(step(page, 0, 14)).toHaveAttribute('data-on', 'false');
  await expect(step(page, 0, 13)).toHaveAttribute('data-on', 'false');
});

test('play and stop with the button and the space bar; the heard step is marked; tempo changes while playing', async ({ page }) => {
  const play = page.getByTestId('play');
  await expect(play).toHaveAttribute('data-playing', 'false');

  await play.click();
  await expect(play).toHaveAttribute('data-playing', 'true');
  await page.waitForSelector('[data-testid="step"][data-now="true"]', { timeout: 3000 });
  let now = page.locator('[data-testid="step"][data-now="true"]');
  const c1 = await now.first().getAttribute('data-c');
  await page.waitForFunction(prev => {
    const el = document.querySelector('[data-testid="step"][data-now="true"]');
    return el && el.dataset.c !== prev;
  }, c1, { timeout: 3000 });

  await page.keyboard.press('Space'); // stop
  await expect(play).toHaveAttribute('data-playing', 'false');
  await expect(page.locator('[data-testid="step"][data-now="true"]')).toHaveCount(0);

  await page.keyboard.press('Space'); // start again
  await expect(play).toHaveAttribute('data-playing', 'true');

  await setRange(page, 'tempo', 170); // tempo can be changed while it plays
  now = page.locator('[data-testid="step"][data-now="true"]');
  const c2 = await now.first().getAttribute('data-c');
  await page.waitForFunction(prev => {
    const el = document.querySelector('[data-testid="step"][data-now="true"]');
    return el && el.dataset.c !== prev;
  }, c2, { timeout: 3000 });

  await page.keyboard.press('Space');
  await expect(play).toHaveAttribute('data-playing', 'false');
});

test('swing: every second step comes later, at 100% by a third of a step; the bar keeps its length', async ({ page }) => {
  await setRange(page, 'tempo', 60);
  const dur = 250; // one 16th at 60 bpm, in ms

  await page.getByTestId('play').click();
  const seq0 = await collectColumns(page, 9, 8000);
  for (let i = 0; i < 8; i++) {
    const dt = seq0[i + 1].t - seq0[i].t;
    expect(Math.abs(dt - dur)).toBeLessThan(60); // swing 0: even steps
  }

  await setRange(page, 'swing', 100); // changed while it plays
  const seq1 = await collectColumns(page, 17, 12000);
  for (let i = 0; i < 16; i++) {
    const dt = seq1[i + 1].t - seq1[i].t;
    const expected = seq1[i].c % 2 === 0 ? dur * 4 / 3 : dur * 2 / 3;
    expect(Math.abs(dt - expected)).toBeLessThan(70);
  }
  const bar = seq1[16].t - seq1[0].t; // 16 steps later: same column, so the bar length is unchanged
  expect(Math.abs(bar - dur * 16)).toBeLessThan(200);

  await page.keyboard.press('Space');
  await expect(page.getByTestId('play')).toHaveAttribute('data-playing', 'false');
});

test('solo: only solo rows stay audible; a muted row is not heard even on solo; mute alone silences its row', async ({ page }) => {
  for (let r = 0; r < 8; r++) await expect(row(page, r)).toHaveAttribute('data-audible', 'true');

  await row(page, 1).getByTestId('solo').click();
  await expect(row(page, 1).getByTestId('solo')).toHaveAttribute('aria-pressed', 'true');
  await expect(row(page, 1)).toHaveAttribute('data-audible', 'true');
  for (let r = 0; r < 8; r++) if (r !== 1) await expect(row(page, r)).toHaveAttribute('data-audible', 'false');

  await row(page, 1).getByTestId('mute').click(); // muted while soloed
  await expect(row(page, 1).getByTestId('mute')).toHaveAttribute('aria-pressed', 'true');
  await expect(row(page, 1)).toHaveAttribute('data-audible', 'false');

  await row(page, 1).getByTestId('solo').click(); // solo off, still muted
  await expect(row(page, 1)).toHaveAttribute('data-audible', 'false');
  await row(page, 1).getByTestId('mute').click();
  await expect(row(page, 1)).toHaveAttribute('data-audible', 'true');

  await row(page, 3).getByTestId('mute').click(); // plain mute, no solo anywhere
  await expect(row(page, 3)).toHaveAttribute('data-audible', 'false');
  for (let r = 0; r < 8; r++) if (r !== 3) await expect(row(page, r)).toHaveAttribute('data-audible', 'true');
});

test('every row has a volume from 0 to 100 and it takes the value set', async ({ page }) => {
  for (let r = 0; r < 8; r++) {
    const v = row(page, r).getByTestId('volume');
    await expect(v).toHaveAttribute('type', 'range');
    await expect(v).toHaveAttribute('min', '0');
    await expect(v).toHaveAttribute('max', '100');
  }
  await setVol(page, 2, 33);
  await expect(row(page, 2).getByTestId('volume')).toHaveValue('33');
  await setVol(page, 2, 0);
  await expect(row(page, 2).getByTestId('volume')).toHaveValue('0');
  await setVol(page, 2, 100);
  await expect(row(page, 2).getByTestId('volume')).toHaveValue('100');
});

test('four patterns with own steps and accents; copy and clear, both undoable and redoable; mixer settings shared', async ({ page }) => {
  const onCount = () => page.locator('[data-testid="step"][data-on="true"]').count();

  // C and D are empty at first start
  for (const p of ['c', 'd']) {
    await page.getByTestId('pattern-' + p).click();
    await expect(page.getByTestId('pattern-' + p)).toHaveAttribute('data-state', 'shown');
    expect(await onCount()).toBe(0);
  }

  await page.getByTestId('pattern-a').click();
  await step(page, 0, 1).click(); // an extra kick in A
  await page.getByTestId('pattern-b').click();
  await expect(step(page, 0, 1)).toHaveAttribute('data-on', 'false'); // B keeps its own steps

  await page.getByTestId('pattern-a').click();
  await page.getByTestId('copy-to-b').click(); // copies the shown pattern (A)
  await page.getByTestId('pattern-b').click();
  await expect(step(page, 0, 1)).toHaveAttribute('data-on', 'true');
  await expect(step(page, 0, 0)).toHaveAttribute('data-on', 'true');
  await expect(step(page, 0, 0)).toHaveAttribute('data-accent', 'true'); // accents copied too

  await page.keyboard.press('Control+z'); // undo the copy
  await expect(step(page, 0, 1)).toHaveAttribute('data-on', 'false');
  await page.keyboard.press('Control+y'); // redo it
  await expect(step(page, 0, 1)).toHaveAttribute('data-on', 'true');

  await page.getByTestId('clear').click(); // clears the shown pattern
  expect(await onCount()).toBe(0);
  await page.getByTestId('undo').click();
  await expect(step(page, 0, 1)).toHaveAttribute('data-on', 'true');

  // tempo, swing, volumes, mute and solo are for all patterns
  await setRange(page, 'tempo', 140);
  await setRange(page, 'swing', 55);
  await setVol(page, 4, 25);
  await row(page, 6).getByTestId('mute').click();
  await page.getByTestId('pattern-c').click();
  await expect(page.getByTestId('tempo')).toHaveValue('140');
  await expect(page.getByTestId('swing')).toHaveValue('55');
  await expect(row(page, 4).getByTestId('volume')).toHaveValue('25');
  await expect(row(page, 6)).toHaveAttribute('data-audible', 'false');
});

test('changing the pattern while playing waits for the next bar and is shown as waiting', async ({ page }) => {
  await setRange(page, 'tempo', 200); // bar = 16 * 75 ms = 1.2 s
  await page.getByTestId('play').click();
  await page.waitForTimeout(300); // safely inside the first bar

  await page.getByTestId('pattern-d').click();
  await expect(page.getByTestId('pattern-d')).toHaveAttribute('data-state', 'waiting');
  await expect(page.getByTestId('pattern-a')).toHaveAttribute('data-state', 'shown');
  await expect(step(page, 0, 0)).toHaveAttribute('data-on', 'true'); // A still shown and heard

  await page.waitForTimeout(1400); // more than the rest of the bar
  await expect(page.getByTestId('pattern-d')).toHaveAttribute('data-state', 'shown');
  await expect(page.getByTestId('pattern-a')).toHaveAttribute('data-state', 'idle');
  await expect(step(page, 0, 0)).toHaveAttribute('data-on', 'false'); // D is empty

  await page.keyboard.press('Space');
  await expect(page.getByTestId('play')).toHaveAttribute('data-playing', 'false');
});

test('first start: A holds a groove, B a variation of it, C and D are empty, tempo fits 60-200', async ({ page }) => {
  const onCount = () => page.locator('[data-testid="step"][data-on="true"]').count();

  await expect(page.getByTestId('pattern-a')).toHaveAttribute('data-state', 'shown');
  expect(await onCount()).toBeGreaterThan(4);
  await expect(step(page, 0, 0)).toHaveAttribute('data-on', 'true'); // bass drum on the downbeat
  const a = await grooveSignature(page);

  await page.getByTestId('pattern-b').click();
  expect(await onCount()).toBeGreaterThan(4);
  const b = await grooveSignature(page);
  expect(b).not.toBe(a); // a variation, not a copy

  await page.getByTestId('pattern-c').click();
  expect(await onCount()).toBe(0);
  await page.getByTestId('pattern-d').click();
  expect(await onCount()).toBe(0);

  const t = +await page.getByTestId('tempo').inputValue();
  expect(t).toBeGreaterThanOrEqual(60);
  expect(t).toBeLessThanOrEqual(200);
});

test('share link carries everything; without a link the last state is kept in localStorage', async ({ page }) => {
  await step(page, 0, 1).click();                          // kick, on
  await step(page, 0, 2).click({ modifiers: ['Shift'] });  // kick, on + accent
  await setRange(page, 'tempo', 128);
  await setRange(page, 'swing', 40);
  await setVol(page, 3, 33);
  await row(page, 2).getByTestId('mute').click();
  await row(page, 5).getByTestId('solo').click();

  await page.waitForTimeout(500); // let the debounced save land
  await page.reload();            // no link: localStorage keeps the last state
  await expect(page.getByTestId('tempo')).toHaveValue('128');
  await expect(step(page, 0, 2)).toHaveAttribute('data-accent', 'true');
  await expect(row(page, 5)).toHaveAttribute('data-audible', 'true');

  await page.getByTestId('share').click();
  const link = await page.getByTestId('share-link').inputValue();
  expect(link).toContain('#');
  expect(link.substring(link.indexOf('#') + 1).length).toBeGreaterThan(20);

  await page.goto('about:blank'); // force a real load, not a same-document hash change
  await page.goto(link);
  await expect(page.getByTestId('tempo')).toHaveValue('128');
  await expect(page.getByTestId('swing')).toHaveValue('40');
  await expect(step(page, 0, 1)).toHaveAttribute('data-on', 'true');
  await expect(step(page, 0, 1)).toHaveAttribute('data-accent', 'false');
  await expect(step(page, 0, 2)).toHaveAttribute('data-on', 'true');
  await expect(step(page, 0, 2)).toHaveAttribute('data-accent', 'true');
  await expect(row(page, 3).getByTestId('volume')).toHaveValue('33');
  await expect(row(page, 2).getByTestId('mute')).toHaveAttribute('aria-pressed', 'true');
  await expect(row(page, 5).getByTestId('solo')).toHaveAttribute('aria-pressed', 'true');
  await expect(row(page, 5)).toHaveAttribute('data-audible', 'true');
  await expect(row(page, 2)).toHaveAttribute('data-audible', 'false');
  await expect(page.getByTestId('pattern-a')).toHaveAttribute('data-state', 'shown');
});

test('a broken link does no harm: the page starts as usual and says so', async ({ page }) => {
  const base = page.url().split('#')[0];
  await page.goto('about:blank');
  await page.goto(base + '#not-a-real-state');
  await expect(page.getByTestId('message')).not.toHaveText('');

  await expect(page.getByTestId('pattern-a')).toHaveAttribute('data-state', 'shown');
  await expect(step(page, 0, 0)).toHaveAttribute('data-on', 'true'); // the usual start
  await page.getByTestId('play').click();
  await expect(page.getByTestId('play')).toHaveAttribute('data-playing', 'true');
  await page.keyboard.press('Space');
  await expect(page.getByTestId('play')).toHaveAttribute('data-playing', 'false');
});

test('controls reached by keyboard show a visible focus state', async ({ page }) => {
  await page.keyboard.press('Tab'); // first tab stop: the play button
  const style = await page.getByTestId('play').evaluate(el => getComputedStyle(el));
  expect(style.outlineStyle).not.toBe('none');
  expect(parseFloat(style.outlineWidth)).toBeGreaterThan(0);
});

test('at 375 px width nothing scrolls sideways and steps stay tappable', async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 740 });
  await page.waitForTimeout(150);
  const sw = await page.evaluate(() => document.documentElement.scrollWidth);
  expect(sw).toBeLessThanOrEqual(375);

  await step(page, 0, 1).click();
  await expect(step(page, 0, 1)).toHaveAttribute('data-on', 'true');
  const box = await step(page, 0, 1).boundingBox();
  expect(box.width).toBeGreaterThan(15); // big enough for a finger
});
