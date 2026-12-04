// render.mjs: render one kit screen to MP4, frame by frame (window.seek), piped into ffmpeg.
//
// node tools/render.mjs --data /projects/01-metapsi-bia/mock/mood_demo.js --theme grainbook-warm \
//      --screen mood-demo --out out.mp4 [--fps 30] [--gif out.gif]
//
// Output follows the reel-export rules: H.264 High, yuv420p, limited (tv) range, bt709 tags, a silent AAC track
// when there is no audio, faststart. No clock is involved: frame n is seek(n / fps), so renders are repeatable.
// --part: an intermediate for render_cut.sh (no audio, near-lossless, fast preset); the cut is encoded once, at the end.
// Frames are grabbed as JPEG q95 through CDP (optimizeForSpeed): 2.5x faster than PNG screenshots, SSIM 0.993 vs PNG.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { spawn, execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? process.argv[i + 1] : d; };
const data = arg('data'), theme = arg('theme', 'grainbook-warm'), screen = arg('screen'), fps = +arg('fps', 30);
const out = path.resolve(arg('out', 'out.mp4'));
const part = process.argv.includes('--part');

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
await page.goto(`${base}/kit/preview/index.html?theme=${theme}&data=${data}&screen=${screen}&t=0`);
await page.waitForFunction(() => window.__ready || window.__error);
const duration = await page.evaluate(() => window.__duration);
const frames = Math.round(duration * fps);
const clip = { ...(await page.locator('.k-frame').boundingBox()), scale: 1 };
const cdp = await page.context().newCDPSession(page);

const input = ['-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-'];
const colour = ['-vf', 'scale=out_range=tv:out_color_matrix=bt709,format=yuv420p',
  '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709'];
const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', ...input, ...(part
  ? ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '10', ...colour, '-an', out]
  : ['-f', 'lavfi', '-i', 'anullsrc=channel_layout=stereo:sample_rate=48000', '-map', '0:v', '-map', '1:a', '-shortest',
     '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'medium', '-crf', '18', ...colour,
     '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', out])], { stdio: ['pipe', 'inherit', 'inherit'] });

const T0 = Date.now();
for (let n = 0; n < frames; n++) {
  await page.evaluate((t) => window.seek(t), n / fps);
  const { data } = await cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 95, optimizeForSpeed: true, clip });
  if (!ff.stdin.write(Buffer.from(data, 'base64'))) await new Promise((r) => ff.stdin.once('drain', r));
  if (!part && n % fps === 0) process.stdout.write(`\r${n}/${frames} frames`);
}
ff.stdin.end();
await new Promise((ok, err) => ff.on('close', (c) => (c === 0 ? ok() : err(new Error('ffmpeg exit ' + c)))));
await browser.close();
server.close();
console.log(`\r${frames} frames -> ${path.relative(ROOT, out)} in ${((Date.now() - T0) / 1000).toFixed(1)}s`);

const gif = arg('gif');
if (gif) {   // small preview GIF for docs: 270 px wide, 10 fps, palette per clip
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', out, '-vf',
    'fps=10,scale=270:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=64[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',
    path.resolve(gif)]);
  console.log('gif ->', gif);
}
