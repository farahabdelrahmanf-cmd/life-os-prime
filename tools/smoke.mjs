// Usage: node tools/smoke.mjs http://localhost:8800/index.html
// Loads the page at phone and desktop sizes, clicks every tab, fails on JS errors or
// CSP violations. Google Fonts failures are ignored (blocked in some sandboxes).
import { createRequire } from 'node:module';
import { mkdirSync } from 'node:fs';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');

const url = process.argv[2] || 'http://localhost:8800/index.html';
mkdirSync(new URL('./out/', import.meta.url), { recursive: true });
const browser = await chromium.launch();
let failed = false;

for (const [name, viewport] of [['mobile', { width: 390, height: 844 }], ['desktop', { width: 1360, height: 900 }]]) {
  const page = await browser.newPage({ viewport });
  const problems = [];
  page.on('pageerror', e => problems.push('pageerror: ' + e.message));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) problems.push('console: ' + m.text()); });
  page.on('requestfailed', r => { if (!/fonts\.(googleapis|gstatic)\.com/.test(r.url())) problems.push('requestfailed: ' + r.url()); });
  await page.goto(url);
  await page.waitForTimeout(1500);
  const tabs = await page.$$eval('.tab-btn', els => els.map(e => e.id));
  for (const id of tabs) { await page.click('#' + id); await page.waitForTimeout(150); }
  if (tabs.length) await page.click('#' + tabs[0]);
  await page.screenshot({ path: new URL(`./out/${name}.png`, import.meta.url).pathname });
  console.log(name, 'tabs:', tabs.length, problems.length ? 'PROBLEMS' : 'ok');
  problems.forEach(p => console.log('  ' + p));
  if (problems.length) failed = true;
  await page.close();
}
await browser.close();
process.exit(failed ? 1 : 0);
