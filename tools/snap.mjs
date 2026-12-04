// snap.mjs: render kit screens to PNG with Playwright (deterministic: window.seek(t), no clock).
//
// node tools/snap.mjs --data /projects/01-metapsi-bia/mock/screens.js --out kit/preview/out \
//      [--themes grainbook-chalk,grainbook-warm] [--screens s01,s03] [--t end|<seconds>|f<fraction of each screen>] [--safe] [--audit] [--mood low|bright]
// --audit also writes <screen>.audit.json and <screen>.notext.png for tools/audit_screens.py
//
// Serves the repo root on a local port (fonts and JSON need http, not file://) and writes
// <out>/<theme>/<screen>.png at 1080 x 1920.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const has = (k) => process.argv.includes('--' + k);

const data = arg('data');
const out = path.resolve(ROOT, arg('out', 'kit/preview/out'));
const themes = (arg('themes') || fs.readdirSync(path.join(ROOT, 'kit/themes')).filter((f) => f.endsWith('.json')).map((f) => f.slice(0, -5)).join(',')).split(',');
const T = arg('t', 'end');

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
const base = `http://127.0.0.1:${server.address().port}`;

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
page.on('pageerror', (e) => console.error('pageerror', e.message));
let n = 0;
for (const theme of themes) {
  // list the screens once per theme from the grid page
  await page.goto(`${base}/kit/preview/index.html?theme=${theme}&data=${data}`);
  await page.waitForFunction(() => window.__ready || window.__error);
  const ids = (await page.evaluate(() => window.SCREENS({}).map((s) => s.id)))
    .filter((id) => !arg('screens') || arg('screens').split(',').includes(id));
  fs.mkdirSync(path.join(out, theme), { recursive: true });
  for (const id of ids) {
    await page.goto(`${base}/kit/preview/index.html?theme=${theme}&data=${data}&screen=${id}&t=${T}${has('safe') ? '&safe=1' : ''}${arg('mood') ? '&mood=' + arg('mood') : ''}`);
    await page.waitForFunction(() => window.__ready || window.__error);
    const err = await page.evaluate(() => window.__error);
    if (err) throw new Error(`${theme}/${id}: ${err}`);
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
    await page.locator('.k-frame').screenshot({ path: path.join(out, theme, `${id}.png`) });
    if (has('audit')) {
      // geometry from the page, plus a screenshot with all text made transparent: the real background behind text
      const geo = await page.evaluate(() => KIT.audit(document.querySelector('.k-frame')));
      await page.addStyleTag({ content: '.k-frame * { color: transparent !important; }' });
      await page.locator('.k-frame').screenshot({ path: path.join(out, theme, `${id}.notext.png`) });
      fs.writeFileSync(path.join(out, theme, `${id}.audit.json`), JSON.stringify(geo));
    }
    n++;
  }
}
await browser.close();
server.close();
console.log(`snapped ${n} screens -> ${path.relative(ROOT, out)}`);
