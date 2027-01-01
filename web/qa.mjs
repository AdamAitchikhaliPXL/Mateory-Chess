// Use a clean, dedicated SQLite file. Run from repository root.
import { firefox } from 'playwright';
import assert from 'node:assert/strict';
import fs from 'node:fs';
assert.ok(Number(process.argv[2]) > 0, 'Run python qa.py');
const root = 'http://127.0.0.1:' + Number(process.argv[2]);
const browser = await firefox.launch();
const page = await browser.newPage({ viewport: { width: 1366, height: 768 } });
const errors = [];
page.on('pageerror', (e) => errors.push(String(e)));
page.on('console', (m) => {
  if (m.type() === 'error') errors.push(m.text());
});
page.on('response', (r) => {
  if (r.status() >= 400 && r.status() !== 422) errors.push(r.url() + ' ' + r.status());
});
page.on('requestfailed', (r) => {
  if (!r.failure().errorText.includes('ABORT')) errors.push(r.url() + r.failure().errorText);
});
const click = (label) => page.getByRole('button', { name: label, exact: true }).first().click();
const nav = async (path, selector) => {
  await page.goto(root + '/#/' + path);
  await page.locator(selector).first().waitFor();
};
const shot = async (name) => {
  await page.waitForTimeout(300);
  await page.screenshot({
    path: 'data/qa-screens/' + name + '.png',
    fullPage: page.viewportSize().width > 940,
  });
  const width = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
  assert.ok(width <= 1, name + ' overflow ' + width);
};
page.setDefaultTimeout(9000);
try {
  await nav('', 'h1');
  if (!(await (await page.request.get(root + '/api/games')).json()).length) {
    await shot('empty');
    for (const name of ['repetition', 'timeout']) {
      await nav('import', 'textarea');
      if (name === 'repetition') {
        await page.fill('textarea', 'bad');
        await click('Analyse starten');
        await page.locator('[role=alert]').waitFor();
        await page.setInputFiles('input[type=file]', 'tests/repetition.pgn');
      } else await page.fill('textarea', fs.readFileSync('tests/timeout.pgn', 'utf8'));
      await click('Analyse starten');
      await page.waitForSelector('.moves', { timeout: 120000 });
      console.log('imported', name);
    }
  }
  const games = await (await page.request.get(root + '/api/games')).json();
  const game = games.find((g) => g.headers.Black === 'jack-is-him-at');
  assert.ok(game);
  assert.equal(games.length, 2);
  await nav('import', 'textarea');
  await page.fill('textarea', game.pgn);
  await click('Analyse starten');
  await page.getByText('Opgeslagen analyse').waitFor();
  await nav('import?id=' + game.id, 'textarea');
  await click('Diep');
  await click('Analyse vervangen');
  await click('Annuleren');
  await page.getByText('Analyse geannuleerd.').waitFor();
  const fixtures = games.map((g) => ({
    white: g.headers.White,
    black: g.headers.Black,
    pgn: g.pgn,
    url: 'https://www.chess.com/game/live/' + g.id,
  }));
  await page.route('**/api/chess/**', (route) => route.fulfill({ json: fixtures }));
  await nav('import', 'textarea');
  await click('Chess.com');
  await click('Partijen ophalen');
  await page.getByRole('button', { name: /Partijen in wachtrij/ }).click();
  await page.getByText('0 nieuw · 2 bestaand · 0 mislukt').waitFor();
  await nav('stats', '.profile');
  const download = page.waitForEvent('download');
  await page.getByText('CSV downloaden').click();
  assert.equal((await download).suggestedFilename(), 'mateory.csv');
  await nav('history', '.entry');
  await page.fill('input[placeholder*="Zoek"]', 'Ileryy');
  assert.equal(await page.locator('.entry').count(), 1);
  await nav('settings', 'input[type=checkbox]');
  await page.locator('input[type=checkbox]').first().check();
  await page.reload();
  await page.waitForSelector('html.light');
  await page.locator('input[type=checkbox]').first().uncheck();
  const language = page.locator('select').filter({ has: page.locator('option[value=en]') });
  await language.selectOption('en');
  await page.getByRole('heading', { name: 'Settings', exact: true }).waitFor();
  await shot('settings-en');
  await nav('review/' + game.id + '?ply=89', '.choices');
  await page.getByText('Missed chance', { exact: true }).waitFor();
  await shot('review-en');
  await nav('settings', 'input[type=checkbox]');
  await language.selectOption('nl');
  await nav('review/' + game.id + '?ply=89', '.moves');
  await page.keyboard.press('ArrowRight');
  await page.waitForSelector('.moves button.active:has-text("Kb3")');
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
  await page.getByText('Eigen variant').waitFor();
  await page.locator('.insight strong').filter({ hasText: 'Stockfish' }).waitFor();
  assert.equal(await page.locator('.chess .arrow').count(), 1);
  await click('Terug naar de partij');

  await nav('training?category=Mat%20in%202', '[data-square]');
  await click('Hint');
  await shot('training');
  await click('Oplossing');
  await click('Opnieuw');
  const current = await page.locator('a[href*="ply="]').getAttribute('href');
  const [id, ply] = current.match(/\d+/g).map(Number);
  const pv = games.find((g) => g.id === id).moves[ply - 1].puzzlePv;
  for (const move of pv.filter((_, i) => !(i % 2))) {
    await page.locator('[data-square=' + move.slice(0, 2) + ']').click();
    await page.locator('[data-square=' + move.slice(2, 4) + ']').click();
  }
  await page.getByText('Goed gevonden!').waitFor();
  await page.getByText(/1 geslaagd in 1 poging/).waitFor();
  assert.deepEqual(await (await page.request.get(root + '/api/attempts')).json(), [
    { game: id, ply, correct: true },
  ]);
  for (const [width, height] of [
    [1920, 1080],
    [1366, 768],
    [768, 1024],
    [390, 844],
    [375, 812],
  ]) {
    await page.setViewportSize({ width, height });
    for (const [path, selector, name] of [
      ['', 'h1', 'dashboard'],
      ['review/' + game.id + '?ply=89', '.moves', 'review'],
      ['history', '.entry', 'history'],
      ['import', 'textarea', 'import'],
      ['browser', 'output', 'browser'],
      ['stats', '.trend', 'stats'],
      ['settings', 'input', 'settings'],
      ['training', '[data-square]', 'practice'],
    ]) {
      await nav(path, selector);
      await shot(name + '-' + width);
    }
  }
  await nav('history', '.entry');
  page.once('dialog', (dialog) => dialog.accept());
  await page.locator('[title=Verwijderen]').first().click();
  await page.waitForFunction(() => document.querySelectorAll('.entry').length === 1);
  fixtures.splice(
    0,
    fixtures.length,
    ...['e4 e5', 'd4 d5'].map((moves, i) => ({
      white: 'chikhalii',
      black: 'QA',
      url: 'https://www.chess.com/game/live/90' + i,
      pgn: '[White "chikhalii"]\n[Black "QA"]\n\n1. ' + moves + ' 1-0',
    })),
  );
  await nav('import', 'textarea');
  await click('Chess.com');
  await click('Partijen ophalen');
  await page.getByRole('button', { name: /Partijen in wachtrij/ }).click();
  await click('Annuleren');
  await page.getByRole('button', { name: /Hervatten/ }).click();
  await page.getByText(/nieuw · \d+ bestaand · 0 mislukt/).waitFor({ timeout: 20000 });
  assert.equal((await (await page.request.get(root + '/api/games')).json()).length, 3);
  console.log('errors', errors);
  assert.deepEqual(errors, []);
} finally {
  console.log(page.url(), errors);
  await browser.close();
}
