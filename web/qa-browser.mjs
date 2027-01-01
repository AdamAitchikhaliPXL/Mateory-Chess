import fs from 'node:fs';
import { Chess } from 'chess.js';
import { preview } from 'vite';
import { firefox } from 'playwright';
import assert from 'node:assert/strict';
const server = await preview({
  configFile: false,
  root: 'web',
  build: { outDir: 'dist-browser' },
  preview: { host: '127.0.0.1', port: 0 },
});
const browser = await firefox.launch();
try {
  const page = await browser.newPage({ viewport: { width: 375, height: 812 } });
  const errors = [];
  page.on('pageerror', (e) => errors.push(String(e)));
  page.on('request', (r) => {
    if (r.url().includes('/api/')) errors.push(r.url());
  });
  await page.goto(server.resolvedUrls.local[0]);
  const output = page.locator('output');
  await page.waitForFunction(
    () => document.querySelector('output')?.textContent.includes('·'),
    null,
    { timeout: 35000 },
  );
  console.log(await output.innerText());
  await page.fill('textarea', '1. f3 e5 2. g4 Qh4# 0-1');
  await page.getByText('PGN laden').click();
  await page.getByText('Schaakmat', { exact: true }).waitFor();
  await page.getByLabel('Vorige zet').click();
  await page.getByText(/#-1 · Qh4#/).waitFor({ timeout: 10000 });
  await page.getByText('English', { exact: true }).click();
  await page.getByLabel('Next move').click();
  await page.getByText('Checkmate', { exact: true }).waitFor();
  const click = (name) => page.getByRole('button', { name, exact: true }).first().click();
  const home = async () => {
    await page.goto(server.resolvedUrls.local[0] + '#/');
    await page.waitForSelector('textarea');
  };
  const saved = () =>
    page.evaluate(async () => {
      const db = await new Promise((resolve) => {
        const r = indexedDB.open('mateory');
        r.onsuccess = () => resolve(r.result);
      });
      const data = await new Promise((resolve) => {
        const r = db.transaction('games').objectStore('games').getAll();
        r.onsuccess = () => resolve(r.result);
      });
      db.close();
      return data;
    });
  const start = async () => {
    await click('Analyse starten');
    await page.waitForSelector('.moves, [role=alert]', { timeout: 100000 });
    if (await page.locator('[role=alert]').count())
      throw Error(await page.locator('[role=alert]').first().innerText());
  };
  await page.reload();
  await click('Nederlands');
  const fits = async () =>
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));
  await fits();
  await page.goto(server.resolvedUrls.local[0] + '#/settings');
  await page.locator('input[type=checkbox]').first().check();
  await page.waitForSelector('html.light');
  await page.reload();
  await page.waitForSelector('html.light');
  await page.locator('input[type=checkbox]').first().uncheck();
  await home();
  await page.locator('fieldset select').selectOption('white');
  await click('Snel');
  await page.fill('textarea', 'ongeldig');
  await click('Analyse starten');
  await page.locator('[role=alert]').waitFor();
  await page.fill('textarea', '1. f3 e5 2. g4 Qh4# 0-1');
  await start();
  const first = (await saved())[0];
  assert.equal(first.moves.length, 4);
  assert.equal(first.moves[3].after.winner, 'black');
  assert.equal(first.moves[3].after.mate, 0);
  assert.equal(first.moves[2].allowedMate, true);
  await page.reload();
  await page.waitForSelector('.moves');
  await fits();
  await click('Overzicht');
  await page.locator('.summary').waitFor();
  await home();
  assert.equal(await page.locator('fieldset select').inputValue(), 'white');
  await page.locator('.saved button').first().click();
  await start();
  assert.equal((await saved()).length, 1);
  await home();
  await page.setInputFiles('input[type=file]', 'tests/repetition.pgn');
  await click('Analyse starten');
  await page.waitForFunction(() => document.querySelector('progress')?.value > 0);
  await click('Annuleren');
  await page.getByText('Analyse geannuleerd.').waitFor();
  assert.equal((await saved()).length, 1);
  await page.fill(
    'textarea',
    '[SetUp "1"]\n[FEN "5r1k/6pp/7N/3Q4/8/8/8/K7 w - - 0 1"]\n\n1. Qg8+ Rxg8 2. Nf7# 1-0',
  );
  await page.locator('fieldset select').selectOption('black');
  await start();
  const sacrifice = (await saved()).at(-1);
  assert.equal(sacrifice.white, false);
  assert.equal(sacrifice.moves[0].before.mate, 2);
  assert.equal(sacrifice.moves[0].offer, 9);
  assert.equal(sacrifice.moves[2].after.winner, 'white');
  assert.equal(await page.locator('[data-square]').first().getAttribute('data-square'), 'h1');
  await home();
  await page.locator('fieldset select').selectOption('white');
  await page.setViewportSize({ width: 1366, height: 768 });
  const reference = fs.existsSync('data/browser-reference.json')
    ? JSON.parse(fs.readFileSync('data/browser-reference.json', 'utf8'))
    : null;
  for (const name of ['repetition', 'timeout']) {
    await home();
    await page.setInputFiles('input[type=file]', 'tests/' + name + '.pgn');
    await start();
    const game = (await saved()).at(-1);
    const board = new Chess(game.initial);
    assert.equal(game.ms, 50);
    assert.equal(game.moves.length, name === 'repetition' ? 101 : 63);
    for (const move of game.moves) {
      for (const line of move.lines) {
        const copy = new Chess(board.fen());
        for (const uci of line.pv) copy.move(uci);
      }
      board.move(move.uci);
      assert.equal(board.fen(), move.fen);
      assert.ok(move.accuracy >= 0 && move.accuracy <= 100);
    }
    if (reference) {
      const py = reference[name];
      assert.deepEqual(
        game.moves.map((m) => m.fen),
        py.map((m) => m.fen),
      );
      const matches = (key) => game.moves.filter((m, i) => m[key] === py[i][key]).length;
      const mate = game.moves.filter((m, i) => m.after.mate !== null || py[i].after.mate !== null);
      const sameMate = game.moves.filter(
        (m, i) =>
          m.after.mate !== null &&
          m.after.mate === py[i].after.mate &&
          m.after.winner === py[i].after.winner,
      );
      console.log(
        name,
        game.moves.length,
        'best',
        matches('best'),
        'label',
        matches('label'),
        'mate',
        sameMate.length,
        '/',
        mate.length,
      );
    }
    if (name === 'repetition') {
      assert.equal(game.moves.at(-1).after.cp, 0);
      await page.goto(server.resolvedUrls.local[0] + '#/review/' + game.id + '?ply=89');
      await page.locator('.moves button.active:has-text("Nc4")').waitFor();
      await page.keyboard.press('ArrowRight');
      await page.locator('.moves button.active:has-text("Kb3")').waitFor();
      await click('Vorige zet');
      await click('Bord draaien');
      assert.equal(await page.locator('[data-square]').first().getAttribute('data-square'), 'h1');
      await click('Bord draaien');
      assert.equal(await page.locator('.choices button').count(), 3);
      await page.locator('.choices button').nth(1).click();
      await click('Terug naar de partij');
      await page.locator('.engine button').click();
      await page.locator('[data-square=c8]').click();
      await page.locator('[data-square=c2]').click();
      await page.locator('.insight strong').filter({ hasText: 'Stockfish' }).waitFor();
      await click('Terug naar de partij');
    }
  }
  await home();
  page.once('dialog', (dialog) => dialog.accept());
  await click('Verwijderen');
  await page.waitForFunction(() => document.querySelectorAll('.saved').length === 3);
  assert.equal((await saved()).length, 3);
  assert.deepEqual(errors, []);
  console.log('WASM OK');
} finally {
  await browser.close();
  await server.close();
}
