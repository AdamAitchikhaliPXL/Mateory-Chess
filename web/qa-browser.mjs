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
  assert.deepEqual(errors, []);
  console.log('WASM OK');
} finally {
  await browser.close();
  await server.close();
}
