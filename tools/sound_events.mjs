// sound_events.mjs: list the moments a cut's sound effects should land on, read from its screens and timing.
//
// node tools/sound_events.mjs --data /projects/01-metapsi-bia/motion/scenes_lucas.js \
//      --timing projects/01-metapsi-bia/motion/timing_lucas.json --out projects/01-metapsi-bia/audio/sfx_lucas.json
//
// Loads every screen in the kit page (same data the render uses), walks its layers and writes events with absolute
// times: {t, kind, dur?} where kind is land (card), pop (chip), whoosh (title), count (counter, with dur), fill
// (bars, donut, ruler, with dur), mark (scale answer), tap (pen strike), turn (mood low -> bright), cut (shot start).
// Also writes the mood of each shot ({start, end, from, to, at}) so the music can open up in the bright part.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const data = arg('data'), timing = JSON.parse(fs.readFileSync(path.resolve(ROOT, arg('timing')), 'utf8'));

const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json',
  '.png': 'image/png', '.jpg': 'image/jpeg', '.woff2': 'font/woff2' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
const browser = await chromium.launch();
const page = await browser.newPage();
await page.goto(`http://127.0.0.1:${server.address().port}/kit/preview/index.html?theme=grainbook-warm&data=${data}`);
await page.waitForFunction(() => window.__ready || window.__error);
const screens = await page.evaluate(() => JSON.parse(JSON.stringify(window.SCREENS({}))));
await browser.close(); server.close();

const ev = [], moods = [];
const add = (t, kind, extra = {}) => { if (t != null && isFinite(t)) ev.push({ t: +t.toFixed(3), kind, ...extra }); };
for (const sc of screens) {
  const sh = timing.shots.find((s) => s.id === sc.id);
  if (!sh) continue;
  const T0 = sh.start;
  if (T0 > 0) add(T0, 'cut');
  const m = sc.mood || 'low';
  if (Array.isArray(m)) {
    for (let i = 1; i < m.length; i++) if (m[i][1] !== m[i - 1][1]) { add(T0 + m[i - 1][0], 'turn', { dur: m[i][0] - m[i - 1][0] }); moods.push({ start: T0, end: sh.end, from: m[i - 1][1], to: m[i][1], at: T0 + m[i - 1][0], dur: m[i][0] - m[i - 1][0] }); }
  } else moods.push({ start: T0, end: sh.end, from: m, to: m });
  const walk = (L, base) => {
    const at = (x) => T0 + (x ?? 0);
    switch (L.type) {
      case 'card': add(at(L.at), 'land'); break;
      case 'chip': case 'stamp': case 'bubble': add(at(L.at), 'pop'); break;
      case 'chips': (L.items || []).forEach((it, i) => add(at(typeof it === 'object' && it.at != null ? it.at : (L.at || 0) + i * (L.per ?? 0.15)), 'pop')); break;
      case 'stack': (L.items || []).forEach((it, i) => walk({ type: it.type || 'card', ...it, at: it.at ?? (L.at || 0) + i * (L.per ?? 0.3) })); break;
      case 'title': add(at(L.at), 'whoosh'); break;
      case 'counter': add(at(L.at), 'count', { dur: L.dur || 1.4 }); break;
      case 'donut': add(at(L.at), 'fill', { dur: L.dur || 1.5 }); break;
      case 'ruler': add(at((L.at || 0) + 0.35), 'fill', { dur: 1.0 }); break;
      case 'bars': (L.items || []).forEach((it, i) => add(at(it.at ?? (L.at || 0) + i * (L.stagger ?? 0.35)), 'fill', { dur: 0.9 })); break;
      case 'scale': (L.items || []).forEach((it) => it.at != null && add(at(it.at), 'mark')); add(at(L.at), 'land'); break;
      case 'rig': {   // same tap rhythm as kit.js C.rig: groups of three strikes 0.42 s apart, 1.1 s pause
        for (const [a, b] of L.taps || []) for (let g = a + 0.25; g < b; g += 3 * 0.42 + 1.1) for (let i = 0; i < 3; i++) if (g + i * 0.42 < b) add(at(g + i * 0.42), 'tap');
        break;
      }
    }
  };
  for (const L of sc.layers) walk(L);
}
ev.sort((a, b) => a.t - b.t);
const out = path.resolve(ROOT, arg('out'));
fs.writeFileSync(out, JSON.stringify({ duration: timing.shots.at(-1).end, events: ev, moods }, null, 1));
const count = ev.reduce((o, e) => ((o[e.kind] = (o[e.kind] || 0) + 1), o), {});
console.log(`${ev.length} events -> ${path.relative(ROOT, out)}`, count);
