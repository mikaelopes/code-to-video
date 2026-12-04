/* kit.js: reusable, deterministic screen components for code-made videos.
 *
 * A screen is data: { id, duration, mood, layers: [{ type, ...props }] }. Every component is a pure
 * function of time: build(props, ctx) -> { el, update(t) }. No Date, no Math.random, no CSS transitions,
 * so any frame can be rendered by calling window.seek(t), in any order (Playwright, HyperFrames adapter).
 *
 * Theme (kit/themes/<id>.json) drives colours, fonts, painted masks, motion feel and "moods":
 *   moods.low / moods.bright override colours and background; a screen's `mood` is either a name or
 *   keyframes [[t, 'low'], [t, 'bright']] and is interpolated, so a video can brighten as the story improves.
 *
 * Numbers: values are passed as the exact on-screen strings from facts.md ("−0,72", "428"). Counters
 * animate through intermediate values and always land on the exact string.
 */
(function () {
  'use strict';
  const K = {};
  const W = 1080, H = 1920;
  /** Where things can go in a 9:16 Reel, measured on Instagram and TikTok screenshots (docs/journal.md, 2026-12-03).
   *  safe: text must stay inside it. Instagram crops about 98 px from each side on tall phones; its top bar ends
   *  near y 230 and the profile and description start near y 1435. The right-hand buttons (x > 880, y 860..1670)
   *  only cover the opened Reel, not the feed, so they are not a hard limit: just keep animations out of them.
   *  zone / zoneRig: the vertical band a centred screen is centred in (zoneRig: above the character's face).
   *  caption: captions sit on this line (bottom edge), just above the description. source: the source line, at the top. */
  K.reel = { safe: { x0: 110, x1: 970, y0: 250, y1: 1420 }, zone: [320, 1260], zoneRig: [300, 930],
    caption: { bottom: 1405, left: 120, right: 200 }, source: { top: 262 } };

  // ---------------------------------------------------------------- math and time
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const lerp = (a, b, t) => a + (b - a) * t;
  const prog = (t, at, dur) => clamp((t - at) / Math.max(dur, 1e-6));
  const ease = {
    linear: (x) => x,
    cubic: (x) => 1 - Math.pow(1 - x, 3),
    inOut: (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
    back: (x) => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); },
  };
  function hash(n) { let x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  K.util = { clamp, lerp, prog, ease, hash };

  // ---------------------------------------------------------------- colours
  function hex(c) { const h = c.replace('#', ''); return [0, 2, 4].map((i) => parseInt(h.slice(i, i + 2), 16)); }
  function relLum(c) {
    return hex(c).map((v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); })
      .reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
  }
  function contrast(a, b) { const A = relLum(a), B = relLum(b); return (Math.max(A, B) + 0.05) / (Math.min(A, B) + 0.05); }
  /** keep the hue but push it towards `ink` until it reaches `min`:1 against `bg` */
  /** keep the hue but push it towards `ink` until it reaches `min`:1 against every colour in `bgs` */
  function readable(c, bgs, ink, min) {
    const worst = (x) => Math.min(...bgs.map((b) => contrast(x, b)));
    for (let k = 0; k <= 10; k++) { const m = mixHex(c, ink, k / 10); if (worst(m) >= min) return m; }
    return ink;
  }
  K.contrast = contrast;
  function mixHex(a, b, t) {
    const A = hex(a), B = hex(b);
    return '#' + A.map((v, i) => Math.round(lerp(v, B[i], t)).toString(16).padStart(2, '0')).join('');
  }

  // ---------------------------------------------------------------- numbers (pt-BR, exact)
  function parseNum(s) {
    const str = String(s).trim();
    const m = str.replace('−', '-').match(/^([+-]?)(\d+)(?:,(\d+))?/);
    if (!m) return null;
    const dec = m[3] ? m[3].length : 0;
    return { v: parseFloat(m[1] + m[2] + '.' + (m[3] || '0')), dec, sign: m[1], rest: str.slice(m[0].length + (str.startsWith('−') ? 0 : 0)) };
  }
  function fmtNum(v, dec, plus) {
    const neg = v < 0; let s = Math.abs(v).toFixed(dec).replace('.', ',');
    return (neg ? '−' : plus ? '+' : '') + s;
  }
  /** text shown at progress p for an exact target string: counts up, lands exactly on `target` */
  function countText(target, p, from = 0) {
    if (p >= 1) return target;
    const n = parseNum(target);
    if (!n) return target;
    const suffix = String(target).replace(/^[+−-]?\d+(?:,\d+)?/, '');
    return fmtNum(lerp(from, n.v, p), n.dec, n.sign === '+') + suffix;
  }
  K.num = { parseNum, countText };

  // ---------------------------------------------------------------- DOM helpers
  function el(tag, cls, parent, css) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (css) Object.assign(e.style, css);
    if (parent) parent.appendChild(e);
    return e;
  }
  function box(e, b) { if (!b) return; const [x, y, w, h] = b; Object.assign(e.style, { left: x + 'px', top: y + 'px', width: w != null ? w + 'px' : '', height: h != null ? h + 'px' : '' }); }
  function paint(parent, mask, colour, css) {
    const p = el('div', 'k-paint k-m-' + mask, parent, css);
    if (colour) p.style.setProperty('--c', colour);
    return p;
  }
  const kebab = (k) => k.replace(/[A-Z]/g, (m) => '-' + m.toLowerCase());
  /** a theme colour as a FILL */
  const col = (ctx, c) => (c && c.startsWith('#') ? c : `var(--${kebab(c || 'surface')})`);
  /** a theme colour used as TEXT on the page background: nudged towards the ink until it is readable */
  const txt = (ctx, c) => (c && c.startsWith('#') ? c : `var(--text-${kebab(c || 'onBg')})`);
  /** ...as text on a surface (card) */
  const stxt = (ctx, c) => (c && c.startsWith('#') ? c : `var(--stext-${kebab(c || 'onSurface')})`);
  /** the ink to write ON a fill of this colour (whichever theme ink has the higher contrast) */
  const inkOn = (ctx, c) => `var(--ink-${kebab(c || 'surface')})`;
  /** entrance: p in 0..1 -> opacity + transform */
  function enter(e, p, kind = 'up', ctx) {
    const k = ctx.theme.motion.ease === 'back' ? ease.back(p) : ease.cubic(p);
    const o = clamp(p * 2.2);
    let tf = '';
    if (kind === 'up') tf = `translateY(${lerp(60, 0, k)}px)`;
    else if (kind === 'pop') tf = `scale(${lerp(0.82, 1, k)})`;
    else if (kind === 'left') tf = `translateX(${lerp(-80, 0, k)}px)`;
    else if (kind === 'drop') tf = `translateY(${lerp(-50, 0, k)}px) rotate(${lerp(-6, 0, k)}deg)`;
    e.style.opacity = kind === 'none' ? 1 : o;
    e.style.transform = tf + (e.dataset.tilt ? ` rotate(${e.dataset.tilt}deg)` : '');
  }
  function words(parent, text, cls) {
    return text.split(/(\s+)/).filter((w) => w.trim()).map((w) => {
      const s = el('span', 'k-word ' + (cls || ''), parent);
      el('span', 'k-txt', s).textContent = w;
      parent.appendChild(document.createTextNode(' '));
      return s;
    });
  }
  const clean = (w) => w.toLowerCase().replace(/[.,!?;:"“”()]/g, '');

  // ---------------------------------------------------------------- components
  const C = {};
  K.components = C;

  /** painted background; crossfades low/bright by the frame's mood weight.
   *  props: photo (art url), photoBright (the same art in the bright mood, crossfaded by the mood),
   *  photoOut (time the art fades out, revealing the painted page). The low mood may grade the art
   *  (theme.moods.low.photoGrade: {saturate, brightness}). */
  C.background = (p, ctx) => {
    const root = el('div', 'k-fill');
    const low = el('div', 'k-fill', root, { background: `center/cover url(${ctx.asset('bg.jpg')})` });
    const brightBg = ctx.theme.moods && ctx.theme.moods.bright ? ctx.theme.moods.bright.bg : null;
    const hi = brightBg ? el('div', 'k-fill', root, { background: `center/cover url(${ctx.asset(brightBg)})`, opacity: 0 }) : null;
    let photo = null, photoHi = null;
    if (p.photo) {
      photo = el('div', 'k-fill', root);
      el('div', 'k-fill', photo, { background: `center/cover url(${p.photo})` });
      if (p.photoBright) photoHi = el('div', 'k-fill', photo, { background: `center/cover url(${p.photoBright})`, opacity: 0 });
    }
    const grade = (ctx.theme.moods && ctx.theme.moods.low && ctx.theme.moods.low.photoGrade) || { saturate: 1, brightness: 1 };
    return { el: root, update(t) {
      const w = ctx.moodWeight(t);
      if (hi) hi.style.opacity = w;
      if (photo) {
        photo.style.opacity = 1 - prog(t, p.photoOut ?? 1e9, 0.6);
        photo.style.transform = `scale(${lerp(1.0, 1.04, clamp(t / ctx.duration))})`;   // slow push-in
        photo.style.filter = `saturate(${lerp(grade.saturate, 1, w)}) brightness(${lerp(grade.brightness, 1, w)})`;
        if (photoHi) photoHi.style.opacity = w;
      }
    } };
  };

  /** image layer (character art, crops). props: src, box, at, kind, breathe */
  C.image = (p, ctx) => {
    const e = el('div', 'k-layer'); box(e, p.box);
    Object.assign(e.style, { background: `${p.fit || 'center/contain'} no-repeat url(${p.src})` });
    return { el: e, update(t) {
      enter(e, prog(t, p.at || 0, 0.5), p.kind || 'up', ctx);
      if (p.breathe) e.style.transform += ` translateY(${Math.sin(t * 2.2) * 3}px)`;
    } };
  };

  /** animated character rig exported by a project's make_rig.py (rig.json + layers, full-frame 1080 x 1920).
   *  props: src (url of the folder holding rig.json and its layers), rig (optional: rig.json already parsed),
   *    expr   [[t, 'tired'], [t, 'smile']]   expression keyframes, 0.3 s crossfade
   *    blinks [t, ...]                        0.14 s blinks; the closed face of the current expression is used
   *    taps   [[from, to], ...]               windows of bored pen tapping (groups of three, then a pause)
   *    push   [from, to] scale                slow push-in over the screen, centred on the face
   *    origin [x, y]                          optional centre of the push (e.g. [540, 0] to lower the art for a cover)
   *  The base art crossfades low -> bright by the frame's mood; the low grade of the theme applies as for photos. */
  C.rig = (p, ctx) => {
    let R = p.rig;
    if (!R) {   // screens are built synchronously, so the rig description is read synchronously (local server)
      const x = new XMLHttpRequest(); x.open('GET', `${p.src}/rig.json`, false); x.send();
      R = JSON.parse(x.responseText);
    }
    const u = (f) => `${p.src}/${f}`;
    const root = el('div', 'k-fill'), cam = el('div', 'k-fill', root);
    const img = (f, parent, css) => { const e = el('img', '', parent, { position: 'absolute', ...css }); e.src = u(f); return e; };
    img(R.base_low, cam, { left: 0, top: 0, width: '100%', height: '100%' });
    const hi = img(R.base_bright, cam, { left: 0, top: 0, width: '100%', height: '100%', opacity: 0 });
    const [fx, fy, fw, fh] = R.face.box;
    const faces = {};
    for (const [k, f] of Object.entries(R.face.src)) faces[k] = img(f, cam, { left: fx + 'px', top: fy + 'px', width: fw + 'px', height: fh + 'px', opacity: 0 });
    // the face is a no-text zone: an invisible guard the audit treats as a solid (text over her face is flagged)
    const hy0 = fy - 60, hy1 = fy + fh + 30;   // forehead and hair fringe above the face crop, chin below
    el('div', 'k-guard', cam, { position: 'absolute', left: (fx - 30) + 'px', top: hy0 + 'px', width: (fw + 60) + 'px', height: (hy1 - hy0) + 'px' });
    const [px, py, pw, ph] = R.pen.box, [gx, gy] = R.pen.pivot;
    const pen = img(R.pen.src, cam, { left: px + 'px', top: py + 'px', width: pw + 'px', height: ph + 'px',
      transformOrigin: `${gx - px}px ${gy - py}px` });
    cam.style.transformOrigin = p.origin ? `${p.origin[0]}px ${p.origin[1]}px` : `${fx + fw / 2}px ${fy + fh / 2}px`;
    const grade = (ctx.theme.moods && ctx.theme.moods.low && ctx.theme.moods.low.photoGrade) || { saturate: 1, brightness: 1 };

    // tap times: groups of three strikes 0.42 s apart, 1.1 s pause, inside each window
    const strikes = [];
    for (const [a, b] of p.taps || []) {
      for (let g = a + 0.25; g < b; g += 3 * 0.42 + 1.1) for (let i = 0; i < 3; i++) if (g + i * 0.42 < b) strikes.push(g + i * 0.42);
    }
    const LIFT = 22;      // degrees; positive rotation lifts the tip off the desk
    const penAngle = (t) => {
      let a = 0;
      for (const s of strikes) {
        const d = t - s;
        if (d > -0.24 && d < 0) a = Math.max(a, LIFT * ease.cubic(clamp((d + 0.24) / 0.18)) * (d > -0.06 ? (-d / 0.06) ** 2 : 1));
        else if (d >= 0 && d < 0.14) a = Math.max(a, LIFT * 0.16 * Math.sin(Math.PI * d / 0.14));   // small bounce off the desk
      }
      return a;
    };
    const exprAt = (t) => {   // weights of the open expressions at t
      const ks = p.expr || [[0, 'tired']];
      let w = { [ks[0][1]]: 1 };
      for (let i = 1; i < ks.length; i++) {
        const k = prog(t, ks[i][0], 0.3);
        if (k <= 0) break;
        const prev = w; w = {};
        for (const [n, v] of Object.entries(prev)) w[n] = v * (1 - k);
        w[ks[i][1]] = (w[ks[i][1]] || 0) + k;
      }
      return w;
    };
    return { el: root, update(t) {
      const m = ctx.moodWeight(t);
      hi.style.opacity = m;
      cam.style.filter = `saturate(${lerp(grade.saturate, 1, m)}) brightness(${lerp(grade.brightness, 1, m)})`;
      const [s0, s1] = p.push || [1, 1.04];
      cam.style.transform = `scale(${lerp(s0, s1, clamp(t / ctx.duration))})`;
      const blink = (p.blinks || []).some((b) => t >= b && t < b + 0.14);
      const w = exprAt(t);
      for (const k of Object.keys(faces)) faces[k].style.opacity = 0;
      for (const [n, v] of Object.entries(w)) {
        const f = faces[blink && faces['blink-' + n] ? 'blink-' + n : n];
        if (f) f.style.opacity = +f.style.opacity + v;
      }
      pen.style.transform = `rotate(${penAngle(t).toFixed(2)}deg)`;
    } };
  };

  /** chip / kicker label. props: text, box [x,y], at, color, ink, mask ('card'|'swipe'|'blob') */
  C.chip = (p, ctx) => {
    const e = el('div', 'k-layer k-chip k-body'); box(e, p.box);
    paint(e, p.mask || 'swipe', col(ctx, p.color || 'accent'));
    el('span', '', e).textContent = p.text;
    e.style.setProperty('--chip-ink', p.ink ? col(ctx, p.ink) : inkOn(ctx, p.color || 'accent'));
    if (p.size) e.style.fontSize = p.size + 'px';
    if (p.tilt) e.dataset.tilt = p.tilt;
    return { el: e, update(t) { enter(e, prog(t, p.at || 0, 0.45), p.kind || 'pop', ctx); } };
  };

  /** a wrapping row of chips that pop in one by one. props: items [text | {text,color,ink,at}], box [x,y,w], at, per,
   *  color, ink, mask, size */
  C.chips = (p, ctx) => {
    const e = el('div', 'k-layer k-chips'); box(e, p.box);
    if (p.gap != null) e.style.rowGap = p.gap + 'px';   // space between wrapped rows (default 22)
    const cs = p.items.map((it) => {
      const o = typeof it === 'string' ? { text: it } : it;
      const c = el('div', 'k-chip k-body', e);
      paint(c, o.mask || p.mask || 'card', col(ctx, o.color || p.color || 'accent'));
      el('span', '', c).textContent = o.text;
      const fill = o.color || p.color || 'accent';
      c.style.setProperty('--chip-ink', o.ink || p.ink ? col(ctx, o.ink || p.ink) : inkOn(ctx, fill));
      if (p.size) c.style.fontSize = p.size + 'px';
      return c;
    });
    // an item may carry its own time (o.at), to land on the word the voice says
    const ats = p.items.map((it, i) => (typeof it === 'object' && it.at != null ? it.at : (p.at || 0) + i * (p.per ?? 0.15)));
    return { el: e, update(t) { cs.forEach((c, i) => enter(c, prog(t, ats[i], 0.4), 'pop', ctx)); } };
  };

  /** kinetic title: words pop in one by one; words listed in `mark` get a painted swipe behind them.
   *  props: text (use \n for lines), box [x,y,w], size, at, per (s per word), mark [], color, align */
  C.title = (p, ctx) => {
    const e = el('div', 'k-layer k-display'); box(e, p.box);
    Object.assign(e.style, { fontSize: (p.size || 92) + 'px', color: txt(ctx, p.color || 'onBg'), textAlign: p.align || 'left' });
    const marks = (p.mark || []).map(clean);
    const ws = [];
    p.text.split('\n').forEach((line, i) => {
      const L = el('div', '', e);
      words(L, line).forEach((w) => {
        if (marks.includes(clean(w.textContent))) {
          const s = paint(w, 'swipe', col(ctx, p.markColor || 'swipe'));
          s.classList.add('k-swipe'); w._swipe = s; w.style.color = inkOn(ctx, p.markColor || 'swipe');
        }
        ws.push(w);
      });
    });
    const per = p.per ?? 0.12, at = p.at || 0;
    return { el: e, update(t) {
      e.style.opacity = 1;
      ws.forEach((w, i) => {
        const q = prog(t, at + i * per, 0.35);
        enter(w, q, p.kind || 'up', ctx);
        if (w._swipe) {
          const s = ease.inOut(prog(t, at + ws.length * per + 0.1, 0.45));
          w._swipe.style.clipPath = `inset(0 ${100 - s * 100}% 0 0)`;
        }
      });
    } };
  };

  /** plain text block. props: text, box, size, at, color, font ('body'|'display'|'hand'), align */
  C.text = (p, ctx) => {
    const e = el('div', 'k-layer k-' + (p.font || 'body')); box(e, p.box);
    Object.assign(e.style, { fontSize: (p.size || 40) + 'px', lineHeight: 1.22, color: txt(ctx, p.color || 'onBg'), textAlign: p.align || 'left' });
    e.innerHTML = p.html || '';
    if (!p.html) e.textContent = p.text;
    if (p.tilt) e.dataset.tilt = p.tilt;
    return { el: e, update(t) { enter(e, prog(t, p.at || 0, 0.45), p.kind || 'up', ctx); } };
  };

  /** painted card. props: box [x,y,w,h?], title, body, meta, n (number badge), at, color, ink, kind */
  C.card = (p, ctx) => {
    const e = el('div', 'k-layer k-card'); box(e, p.box);
    // alpha: a lighter, see-through card. Keep it >= 0.9 over a busy background: the texture shows through and
    // hurts reading even when the contrast ratio passes (backdrop blur does not work here: layers use will-change)
    paint(e, 'card', col(ctx, p.color || 'surface'), p.alpha != null ? { opacity: p.alpha } : null);
    if (p.ink) e.style.color = col(ctx, p.ink);
    const tilt = p.tilt ?? ctx.theme.shape.cardTilt; if (tilt) e.dataset.tilt = tilt;
    const inn = el('div', 'k-card-in', e);
    // text ink follows the card's own fill (a teal or vermilion card gets light text), like chips do
    if (p.ink || (p.color && p.color !== 'surface')) inn.style.color = p.ink ? col(ctx, p.ink) : inkOn(ctx, p.color);
    if (p.n != null) inn.style.paddingLeft = '84px';                 // keep text clear of the number badge
    if (p.n != null) { const n = el('div', 'k-num', e); paint(n, 'dot', col(ctx, p.nColor || 'accent')); el('span', '', n, { color: inkOn(ctx, p.nColor || 'accent') }).textContent = p.n; }
    let tws = null;   // per: the title comes in word by word (an opening title card), like C.title
    if (p.title) { const h = el('h3', '', inn); if (p.per != null) { p.title.split('\n').forEach((line, i) => { if (i) el('br', '', h); tws = (tws || []).concat(words(h, line)); }); } else h.textContent = p.title; if (p.titleSize) h.style.fontSize = p.titleSize + 'px'; }
    if (p.body) { const q = el('p', '', inn); q.textContent = p.body; if (p.bodySize) q.style.fontSize = p.bodySize + 'px'; if (p.bodyWeight) q.style.fontWeight = p.bodyWeight; }
    let bq = null;
    if (p.meta) { const m = el('div', 'k-meta', inn); m.textContent = p.meta;
      if (p.ink || (p.color && p.color !== 'surface')) m.style.color = 'inherit'; }   // on a coloured card the meta takes the card's ink
    if (tws && p.body) bq = inn.querySelector('p');
    return { el: e, update(t) {
      enter(e, prog(t, p.at || 0, 0.5), p.kind || 'up', ctx);
      if (tws) {
        const t0 = (p.at || 0) + 0.1;   // the first word lands with the card: no empty card on screen
        tws.forEach((w, i) => enter(w, prog(t, t0 + i * p.per, 0.35), 'up', ctx));
        if (bq) enter(bq, prog(t, p.bodyAt ?? t0 + tws.length * p.per + 0.1, 0.45), 'up', ctx);
      }
    } };
  };

  /** vertical stack (flow layout): items are cards (or any component) laid out top to bottom with a gap,
   *  so longer text pushes the next item down instead of colliding. props: box [x,y,w], gap, at, per, items */
  C.stack = (p, ctx) => {
    const e = el('div', 'k-layer k-stack'); box(e, p.box);
    e.style.gap = (p.gap ?? 56) + 'px';
    const kids = p.items.map((it, i) => {
      const c = C[it.type || 'card']({ ...it, box: null, at: it.at ?? (p.at || 0) + i * (p.per ?? 0.3) }, ctx);
      c.el.dataset.layer = 'k' + ctx.uid(); c.el.dataset.type = it.type || 'card';   // own audit layer
      e.appendChild(c.el);
      return c;
    });
    return { el: e, update(t) { kids.forEach((k) => k.update(t)); } };
  };

  /** big number counting to an exact value. props: value ("428"), label, box [x,y,w], size, at, dur, color */
  C.counter = (p, ctx) => {
    const e = el('div', 'k-layer'); box(e, p.box);
    e.style.textAlign = p.align || 'center';
    const v = el('div', 'k-display', e, { fontSize: (p.size || 260) + 'px', lineHeight: 0.95, color: txt(ctx, p.color || 'accent') });
    const u = el('div', 'k-body', e, { fontSize: (p.labelSize || 54) + 'px', color: txt(ctx, p.labelColor || 'onBg'), marginTop: '6px' });
    u.textContent = p.label || '';
    const under = paint(e, 'underline', col(ctx, p.lineColor || 'onBg'), { left: '28%', width: '44%', height: '24px', position: 'relative', marginTop: '-4px' });
    return { el: e, update(t) {
      const at = p.at || 0, dur = p.dur || 1.4;
      e.style.opacity = clamp(prog(t, at, 0.2) * 2);
      v.textContent = countText(p.value, ease.cubic(prog(t, at, dur)));
      enter(u, prog(t, at + dur * 0.6, 0.4), 'up', ctx);
      under.style.clipPath = `inset(0 ${100 - 100 * ease.inOut(prog(t, at + dur, 0.4))}% 0 0)`;
    } };
  };

  /** horizontal bars with exact value labels and an optional reference line.
   *  props: box [x,y,w], items [{label, value, color?}], max (number), ref {value, label}, at, stagger */
  C.bars = (p, ctx) => {
    const e = el('div', 'k-layer'); box(e, p.box);
    const w = p.box[2], labelW = p.labelW ?? 0, rowH = p.rowH || 150, barH = p.barH || 70;
    const track = w - labelW - 170;
    const rows = p.items.map((it, i) => {
      const r = el('div', '', e, { position: 'absolute', left: 0, top: i * rowH + 'px', width: w + 'px', height: rowH + 'px' });
      const lab = el('div', 'k-row-label k-body', r, { position: 'absolute', left: 0, top: 0, color: col(ctx, 'on-bg') });
      lab.textContent = it.label;
      const v = Math.abs(parseNum(it.value).v);   // length = size of the value; the label keeps its sign
      const bw = track * v / p.max;
      const bar = paint(r, 'stroke', col(ctx, it.color || (parseNum(it.value).v < 0 ? 'negative' : 'positive')), { left: labelW + 'px', top: '46px', width: bw + 'px', height: barH + 'px' });
      const val = el('div', 'k-val', r, { position: 'absolute', top: '40px', left: labelW + bw + 18 + 'px', color: col(ctx, 'on-bg') });
      return { r, bar, val, it, lab };
    });
    let ref = null;
    if (p.ref) {
      const x = labelW + track * parseNum(p.ref.value).v / p.max;
      const h = rows.length * rowH;
      ref = el('div', '', e, { position: 'absolute', left: x + 'px', top: '30px', height: h - 10 + 'px', width: 0, borderLeft: `5px dashed ${col(ctx, 'line')}` });
      const lab = el('div', 'k-ref-label', ref, { left: '-6px', top: h - 6 + 'px', color: col(ctx, 'on-bg') });
      lab.textContent = `${p.ref.label}: ${p.ref.value}`;
    }
    return { el: e, update(t) {
      const at = p.at || 0, st = p.stagger ?? 0.35;
      rows.forEach((o, i) => {
        const a = o.it.at ?? at + i * st;        // a row can have its own time (anchored to the voice)
        const q = ease.cubic(prog(t, a, 0.9));
        o.lab.style.opacity = clamp(prog(t, (o.it.labelAt ?? a - 0.2), 0.3));
        o.bar.style.clipPath = `inset(0 ${100 - q * 100}% 0 0)`;
        o.val.textContent = countText(o.it.value, q);
        o.val.style.opacity = clamp(q * 3);
      });
      if (ref) ref.style.opacity = clamp(prog(t, at + rows.length * st + 0.6, 0.4));
    } };
  };

  /** diverging bars around zero (e.g. correlations -1..1). props: box [x,y,w], items [{label, value}], at */
  C.diverging = (p, ctx) => {
    const e = el('div', 'k-layer'); box(e, p.box);
    const w = p.box[2], rowH = p.rowH || 190, room = p.labelRoom ?? 190, half = w / 2 - room, cx = w / 2;
    const n = p.items.length;
    for (let i = 0; i < n; i++) el('div', 'k-axis', e, { left: cx - 2 + 'px', top: i * rowH + 52 + 'px', width: '5px', height: rowH - 52 + 'px' });
    const ticks = el('div', 'k-hand', e, { position: 'absolute', top: n * rowH + 6 + 'px', left: 0, width: w + 'px', fontSize: '40px', color: txt(ctx, 'muted') });
    [['−1', cx - half], ['0', cx], ['+1', cx + half]].forEach(([s, x]) => el('span', '', ticks, { position: 'absolute', left: x + 'px', transform: 'translateX(-50%)' }).textContent = s);
    const rows = p.items.map((it, i) => {
      const v = parseNum(it.value).v;
      const neg = v < 0, len = Math.abs(v) * half;
      const top = i * rowH;
      const lab = el('div', 'k-row-label k-body', e, { position: 'absolute', top: top + 'px', width: w + 'px', textAlign: 'center', color: col(ctx, 'on-bg') });
      lab.textContent = it.label;
      const bar = paint(e, 'stroke', col(ctx, it.color || (neg ? 'negative' : 'positive')), {
        top: top + 60 + 'px', height: '76px', width: len + 'px', left: (neg ? cx - len : cx) + 'px' });
      const val = el('div', 'k-val', e, { position: 'absolute', top: top + 58 + 'px', color: col(ctx, 'on-bg'),
        left: (neg ? cx - len - 20 : cx + len + 20) + 'px', transform: neg ? 'translateX(-100%)' : '' });
      return { lab, bar, val, it, neg };
    });
    return { el: e, update(t) {
      const at = p.at || 0, st = p.stagger ?? 0.5;
      e.style.opacity = clamp(prog(t, at - 0.3, 0.3));
      rows.forEach((o, i) => {
        const q = ease.cubic(prog(t, at + i * st, 0.9));
        o.lab.style.opacity = clamp(prog(t, at + i * st - 0.25, 0.3));
        o.bar.style.clipPath = o.neg ? `inset(0 0 0 ${100 - q * 100}%)` : `inset(0 ${100 - q * 100}% 0 0)`;
        o.val.textContent = countText(o.it.value, q);
        o.val.style.opacity = clamp(q * 3);
      });
    } };
  };

  /** donut / pie: a painted ring revealed by a conic mask. props: box [x,y,size], fraction (number 0..1),
   *  value (exact string in the middle), label, at, dur, color, track */
  C.donut = (p, ctx) => {
    const e = el('div', 'k-layer'); box(e, [p.box[0], p.box[1], p.box[2], p.box[2]]);
    const trk = paint(e, 'ring', col(ctx, p.track || 'neutral'), { inset: 0, opacity: p.trackAlpha ?? 0.55 });   // trackAlpha 1: the rest is a part too, not an empty track
    const arc = paint(e, 'ring', col(ctx, p.color || 'accent'), { inset: 0 });
    arc.style.maskComposite = 'intersect'; arc.style.webkitMaskComposite = 'source-in';
    const mid = el('div', '', e, { position: 'absolute', inset: 0, display: 'grid', placeItems: 'center', textAlign: 'center' });
    const inner = el('div', '', mid);
    const v = el('div', 'k-display', inner, { fontSize: (p.size || 150) + 'px', lineHeight: 1, color: col(ctx, 'on-bg') });
    return { el: e, update(t) {
      const at = p.at || 0, dur = p.dur || 1.5;
      const q = ease.inOut(prog(t, at, dur));
      e.style.opacity = clamp(prog(t, at - 0.4, 0.4));
      const deg = 360 * p.fraction * q;
      const mask = `${ctx.maskUrl('ring')}, conic-gradient(#000 ${deg}deg, transparent ${deg}deg)`;
      arc.style.maskImage = mask; arc.style.webkitMaskImage = mask;
      arc.style.maskSize = '100% 100%, 100% 100%'; arc.style.webkitMaskSize = '100% 100%, 100% 100%';
      v.textContent = countText(p.value, q);
    } };
  };

  /** path / mediation diagram: nodes (painted cards) and arrows that draw in, with coefficient labels.
   *  props: box [x,y,w,h], nodes {id: {x,y,w,h,text,color?}}, edges [{from,to,label,at,dashed,color, bend}] */
  C.diagram = (p, ctx) => {
    const e = el('div', 'k-layer'); box(e, p.box);
    const [, , w, h] = p.box;
    const svgNS = 'http://www.w3.org/2000/svg';
    const svg = document.createElementNS(svgNS, 'svg');
    svg.setAttribute('width', w); svg.setAttribute('height', h);
    Object.assign(svg.style, { position: 'absolute', left: 0, top: 0, overflow: 'visible' });
    // a rough, hand-drawn edge: turbulence displacement, re-seeded per step when the theme "boils"
    const fid = 'rough-' + ctx.uid();
    svg.innerHTML = `<defs><filter id="${fid}" filterUnits="userSpaceOnUse" x="-100" y="-100" width="${w + 200}" height="${h + 200}"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="3"/><feDisplacementMap in="SourceGraphic" scale="${ctx.theme.shape.rough ?? 2}"/></filter>
      <marker id="${fid}-a" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>`;
    e.appendChild(svg);
    const nodes = {};
    for (const [id, n] of Object.entries(p.nodes)) {
      const d = el('div', 'k-card', e, { left: n.x + 'px', top: n.y + 'px', width: n.w + 'px', height: n.h + 'px', display: 'grid', placeItems: 'center', textAlign: 'center' });
      paint(d, 'card', col(ctx, n.color || 'surface'));
      const s = el('div', 'k-body', d, { position: 'relative', fontSize: (n.size || 38) + 'px', lineHeight: 1.1, padding: '0 18px', color: n.ink ? col(ctx, n.ink) : inkOn(ctx, n.color || 'surface') });
      s.textContent = n.text;
      nodes[id] = { ...n, el: d };
    }
    const edges = p.edges.map((ed) => {
      const a = nodes[ed.from], b = nodes[ed.to];
      const ax = a.x + a.w / 2, ay = a.y + a.h / 2, bx = b.x + b.w / 2, by = b.y + b.h / 2;
      // clip the segment to the node boxes
      const cut = (x0, y0, x1, y1, n) => { const dx = x1 - x0, dy = y1 - y0; const s = Math.min(Math.abs((n.w / 2 + 14) / (dx || 1e-6)), Math.abs((n.h / 2 + 14) / (dy || 1e-6))); return [x0 + dx * s, y0 + dy * s]; };
      const [sx, sy] = cut(ax, ay, bx, by, a), [ex, ey] = cut(bx, by, ax, ay, b);
      const path = document.createElementNS(svgNS, 'path');
      const bend = ed.bend || 0, mx = (sx + ex) / 2 - (ey - sy) * bend, my = (sy + ey) / 2 + (ex - sx) * bend;
      path.setAttribute('d', `M${sx},${sy} Q${mx},${my} ${ex},${ey}`);
      Object.entries({ fill: 'none', stroke: col(ctx, ed.color || 'line'), 'stroke-width': ed.width || 9, 'stroke-linecap': 'round', 'marker-end': `url(#${fid}-a)`, filter: `url(#${fid})` }).forEach(([k, v]) => path.setAttribute(k, v));
      svg.appendChild(path);
      const len = Math.hypot(ex - sx, ey - sy) * 1.15;
      path.setAttribute('stroke-dasharray', ed.dashed ? '18 16' : `${len} ${len}`);
      const lab = el('div', 'k-val', e, { position: 'absolute', left: (ed.lx ?? mx) + 'px', top: (ed.ly ?? my) + 'px', transform: 'translate(-50%,-50%)', fontSize: (ed.size || 60) + 'px', color: txt(ctx, ed.labelColor || 'onBg'), whiteSpace: 'pre', textAlign: 'center', lineHeight: 1 });
      return { ed, path, len, lab };
    });
    return { el: e, update(t) {
      for (const n of Object.values(nodes)) enter(n.el, prog(t, n.at ?? p.at ?? 0, 0.45), 'pop', ctx);
      edges.forEach((o) => {
        const q = ease.inOut(prog(t, o.ed.at ?? 0, 0.7));
        if (o.ed.dashed) o.path.style.opacity = q; else o.path.setAttribute('stroke-dashoffset', o.len * (1 - q));
        const lq = prog(t, (o.ed.at ?? 0) + 0.5, 0.6);
        o.lab.style.opacity = clamp(lq * 2);
        // a label can morph from one exact value to another: "−0,80 → −0,59"
        if (o.ed.label2 && t >= (o.ed.at2 ?? 1e9)) {
          const mq = ease.inOut(prog(t, o.ed.at2, 1.0));
          o.lab.textContent = countText(o.ed.label2, mq, parseNum(o.ed.label).v);
        } else o.lab.textContent = o.ed.label;
      });
    } };
  };

  /** answer scale (Likert) on a painted card: rows of items, columns 1..n; one answer per row is marked when the
   *  voice gets there. props: box [x,y,w], title, items [{text, mark (column 1..n), at}], n (5), ends ['nunca',
   *  'sempre'], at, color (marked dot), size */
  C.scale = (p, ctx) => {
    const e = el('div', 'k-layer k-card'); box(e, p.box);
    paint(e, 'card', col(ctx, p.bg || 'surface'));
    const n = p.n || 5, w = p.box[2], padX = 44, labW = p.labelW ?? 290, cellW = (w - 2 * padX - labW) / n;
    const inn = el('div', 'k-card-in', e, { padding: `30px ${padX}px 34px` });
    if (p.title) { const h = el('div', 'k-body', inn, { fontSize: (p.titleSize || 40) + 'px', marginBottom: '10px', color: stxt(ctx, 'muted') }); h.textContent = p.title; }
    const head = el('div', '', inn, { position: 'relative', height: '96px' });
    for (let c = 0; c < n; c++) {
      const x = labW + c * cellW;
      const num = el('div', 'k-display', head, { position: 'absolute', left: x + 'px', width: cellW + 'px', top: 0, textAlign: 'center', fontSize: '48px', color: stxt(ctx, 'onSurface') });
      num.textContent = c + 1;
      const end = c === 0 ? p.ends?.[0] : c === n - 1 ? p.ends?.[1] : null;
      if (end) el('div', 'k-body', head, { position: 'absolute', left: x - 30 + 'px', width: cellW + 60 + 'px', top: '56px', textAlign: 'center', fontSize: '30px', color: stxt(ctx, 'muted') }).textContent = end;
    }
    const size = p.size || 46, rowH = p.rowH || 86, dot = 50;
    const rows = p.items.map((it) => {
      const r = el('div', '', inn, { position: 'relative', height: rowH + 'px' });
      const lab = el('div', 'k-body', r, { position: 'absolute', left: 0, top: (rowH - size * 1.2) / 2 + 'px', fontSize: size + 'px', color: stxt(ctx, 'onSurface') });
      lab.textContent = it.text;
      const dots = [];
      for (let c = 0; c < n; c++) dots.push(paint(r, 'dot', col(ctx, 'neutral'), { left: labW + c * cellW + (cellW - dot) / 2 + 'px', top: (rowH - dot) / 2 + 'px', width: dot + 'px', height: dot + 'px' }));
      const m = it.mark ? paint(r, 'dot', col(ctx, p.color || 'accent'), { left: labW + (it.mark - 1) * cellW + (cellW - 66) / 2 + 'px', top: (rowH - 66) / 2 + 'px', width: '66px', height: '66px' }) : null;
      return { r, m, it };
    });
    return { el: e, update(t) {
      enter(e, prog(t, p.at || 0, 0.5), 'up', ctx);
      rows.forEach((o, i) => {
        enter(o.r, prog(t, (p.at || 0) + 0.2 + i * 0.12, 0.4), 'up', ctx);
        if (o.m) enter(o.m, prog(t, o.it.at ?? 0, 0.35), 'pop', ctx);
      });
    } };
  };

  /** ruler: one dimension as a painted scale on a card (e.g. "two rulers": symptoms and mental health), with an
   *  example item under it. No numbers: the fill only shows that the ruler measures something.
   *  props: box [x,y,w], title, example, color, value (0..1 fill), at, exampleAt */
  C.ruler = (p, ctx) => {
    const e = el('div', 'k-layer k-card'); box(e, p.box);
    paint(e, 'card', col(ctx, p.bg || 'surface'));
    const inn = el('div', 'k-card-in', e, { paddingBottom: '30px' });
    const h = el('h3', '', inn, { fontSize: (p.titleSize || 54) + 'px' }); h.textContent = p.title;
    const tr = el('div', '', inn, { position: 'relative', height: '58px', margin: '14px 0 12px' });
    paint(tr, 'stroke', col(ctx, 'neutral'), { left: 0, right: 0, top: '10px', height: '38px', opacity: 0.8 });
    const fill = paint(tr, 'stroke', col(ctx, p.color || 'accent'), { left: 0, top: '10px', height: '38px', width: (p.value ?? 0.7) * 100 + '%' });
    const ticks = el('div', '', tr, { position: 'absolute', inset: 0 });
    for (let i = 0; i <= 10; i++) el('div', '', ticks, { position: 'absolute', left: i * 10 + '%', top: i % 5 ? '44px' : '40px', width: '4px', height: i % 5 ? '12px' : '18px', marginLeft: '-2px', background: col(ctx, 'line'), opacity: 0.55 });
    const ex = el('div', 'k-hand', inn, { fontSize: (p.exampleSize || 50) + 'px', lineHeight: 1.1, color: stxt(ctx, 'onSurface') });
    ex.textContent = p.example || '';
    return { el: e, update(t) {
      const at = p.at || 0;
      enter(e, prog(t, at, 0.5), 'up', ctx);
      fill.style.clipPath = `inset(0 ${100 - 100 * ease.cubic(prog(t, at + 0.35, 1.0))}% 0 0)`;
      enter(ex, prog(t, p.exampleAt ?? at + 0.6, 0.45), 'up', ctx);
    } };
  };

  /** stamp: a tilted label on a painted blob, dropped in (e.g. "caso ilustrativo"). props: text, box [x,y], at */
  C.stamp = (p, ctx) => {
    const e = el('div', 'k-layer k-chip k-hand'); box(e, p.box);
    paint(e, p.mask || 'card', col(ctx, p.color || 'surface'));
    const s = el('span', '', e, { color: p.ink ? stxt(ctx, p.ink) : (p.color && p.color !== 'surface' ? inkOn(ctx, p.color) : stxt(ctx, 'accent')), fontSize: (p.size || 46) + 'px' });   // a coloured stamp takes its fill's ink
    s.textContent = p.text;
    e.style.border = 'none';
    e.dataset.tilt = p.tilt ?? -5;
    return { el: e, update(t) { enter(e, prog(t, p.at || 0, 0.4), 'drop', ctx); } };
  };

  /** speech bubble. props: text, box [x,y,w], at, tail ('left'|'right') */
  C.bubble = (p, ctx) => {
    const e = el('div', 'k-layer k-card'); box(e, p.box);
    paint(e, 'card', col(ctx, p.color || 'surface'));
    const tail = paint(e, 'dot', col(ctx, p.color || 'surface'), { width: '46px', height: '46px', bottom: '-30px', [p.tail === 'right' ? 'right' : 'left']: '60px' });
    const s = el('div', 'k-hand', e, { position: 'relative', padding: '26px 40px', fontSize: (p.size || 58) + 'px', lineHeight: 1.05, color: col(ctx, 'on-surface') });
    s.textContent = p.text;
    return { el: e, update(t) { enter(e, prog(t, p.at || 0, 0.35), 'pop', ctx); } };
  };

  /** burned caption, 1-2 lines, active word highlighted. props: words [{w, t}] or text + at + wps;
   *  y (top), keywords [] get the accent colour; style 'plain'|'card'|'subtle'; still: no word highlight, the line
   *  cuts in at its first word and out at `until` (the next line's cut), so the screen is never left without text */
  C.caption = (p, ctx) => {
    const e = el('div', 'k-caption');
    if (p.bottom != null || p.y == null) e.style.bottom = 1920 - (p.bottom ?? K.reel.caption.bottom) + 'px'; else e.style.top = p.y + 'px';
    e.style.setProperty('--cap-ink', txt(ctx, p.ink || 'onBg'));
    const onCard = p.style === 'card';
    if (p.style === 'subtle') {   // text only: smaller, inside the safe column, with a thin halo of the page colour
      e.classList.add('k-cap-subtle');
      e.style.left = K.reel.caption.left + 'px'; e.style.right = K.reel.caption.right + 'px';
      e.style.setProperty('--cap-ink', stxt(ctx, 'onSurface')); e.style.setProperty('--cap-halo', col(ctx, 'surface'));
    }
    if (onCard) { const bg = paint(e, 'card', col(ctx, p.bg || 'surface')); bg.classList.add('k-cap-bg'); e.style.setProperty('--cap-ink', stxt(ctx, 'onSurface')); }
    let list = p.words;
    if (!list) { const wps = p.wps || 2.6; list = p.text.split(/\s+/).map((w, i) => ({ w, t: (p.at || 0) + i / wps })); }
    const keys = (p.keywords || []).map(clean);
    const spans = list.map((o) => { const s = el('span', 'k-word', e); el('span', 'k-txt', s).textContent = o.w; s.dataset.key = keys.includes(clean(o.w)) ? 1 : ''; return s; });
    if (p.still) {   // a still line: every word lit, no lift; shown from its first word until the next line takes over
      spans.forEach((s) => { if (s.dataset.key) s.style.color = onCard ? stxt(ctx, 'accent') : txt(ctx, 'accent'); });
      return { el: e, update(t) { e.style.opacity = t >= list[0].t - 0.12 && (p.until == null || t < p.until) ? 1 : 0; } };
    }
    return { el: e, update(t) {
      e.style.opacity = clamp(prog(t, list[0].t - 0.1, 0.15));
      spans.forEach((s, i) => {
        const on = t >= list[i].t;
        s.style.opacity = on ? 1 : (p.style === 'subtle' ? 0.6 : 0.35);
        const cur = on && (i === list.length - 1 || t < list[i + 1].t);
        s.style.color = s.dataset.key && on ? (onCard ? stxt(ctx, 'accent') : txt(ctx, 'accent')) : '';
        s.style.transform = cur ? 'translateY(-4px) scale(1.04)' : '';
      });
    } };
  };

  /** source footer. props: text, y, at */
  C.source = (p, ctx) => {
    const e = el('div', 'k-source k-body');
    if (p.top != null) e.style.top = (p.top === true ? K.reel.source.top : p.top) + 'px'; else e.style.bottom = 1920 - (p.bottom ?? 1412) + 'px';
    e.style.color = txt(ctx, p.color || 'onBg');
    e.textContent = p.text;
    return { el: e, update(t) { e.style.opacity = clamp(prog(t, p.at || 0, 0.4)); } };
  };

  /** safe zone overlay for 9:16 reels (K.reel.safe), plus the right-hand buttons of an opened Reel (soft limit) */
  C.safe = () => {
    const e = el('div', 'k-safe'), S = K.reel.safe;
    e.innerHTML = `<div class="z" style="left:0;right:0;top:0;height:${S.y0}px"></div><div class="z" style="left:0;right:0;top:${S.y1}px;bottom:0"></div>
      <div class="z" style="left:0;top:${S.y0}px;width:${S.x0}px;height:${S.y1 - S.y0}px"></div><div class="z" style="left:${S.x1}px;right:0;top:${S.y0}px;height:${S.y1 - S.y0}px"></div>
      <div class="z" style="left:880px;right:0;top:860px;height:810px;opacity:.45"></div>
      <div class="t" style="left:8px;top:${S.y0 - 34}px">y ${S.y0}</div><div class="t" style="left:8px;top:${S.y1 + 4}px">y ${S.y1}</div>`;
    return { el: e, update() {} };
  };

  // ---------------------------------------------------------------- theme
  K.loadTheme = async function (id, base = '/kit') {
    const th = await (await fetch(`${base}/themes/${id}.json`)).json();
    th.base = base;
    const css = [];
    for (const [, f] of Object.entries(th.fonts)) {
      for (const [wgt, file] of Object.entries(f.files)) css.push(`@font-face{font-family:'${f.family}';font-weight:${wgt};src:url(${base}/fonts/${file}) format('woff2');unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2190-2193,U+2212,U+2215;}`);
    }
    // Greek fallback (α) from Noto Sans, the only kit font with a Greek subset
    css.push(`@font-face{font-family:'Kit Greek';font-weight:400;src:url(${base}/fonts/noto-sans-greek-400-normal.woff2) format('woff2');}`);
    css.push(`@font-face{font-family:'Kit Greek';font-weight:700 900;src:url(${base}/fonts/noto-sans-greek-700-normal.woff2) format('woff2');}`);
    const st = document.createElement('style'); st.textContent = css.join('\n'); document.head.appendChild(st);
    // measured light/dark extremes of the painted backgrounds (written by kit/paint/make_ui_assets.py)
    try { th.bgMeta = await (await fetch(`${base}/assets/${id}/bg.json`)).json(); } catch (e) { th.bgMeta = {}; }
    return th;
  };

  // Text targets 4.5:1 on flat colour: the painted grain lowers the real contrast, and the audit
  // (tools/audit_screens.py) measures that real contrast on the rendered pixels.
  const MIN_TEXT = 5.2;
  function applyVars(frame, th, colors, bgRange) {
    const s = frame.style;
    const inks = [colors.onSurface, colors.surface, colors.onBg];
    const bestFor = (bgs) => inks.reduce((a, b) => (Math.min(...bgs.map((x) => contrast(b, x))) > Math.min(...bgs.map((x) => contrast(a, x))) ? b : a));
    const best = (bg) => bestFor([bg]);
    const page = [colors.bg, ...(bgRange || [])];          // the real painted page: flat colour + measured extremes
    for (const [k, v] of Object.entries(colors)) {
      if (!v.startsWith('#')) continue;
      const kk = kebab(k);
      s.setProperty('--' + kk, v);
      s.setProperty('--ink-' + kk, best(v));
      s.setProperty('--text-' + kk, readable(v, page, bestFor(page), MIN_TEXT));
      s.setProperty('--stext-' + kk, readable(v, [colors.surface], best(colors.surface), MIN_TEXT));
    }
    s.setProperty('--hl', colors.highlight);
    // aliases used by components
    s.setProperty('--on-bg', colors.onBg); s.setProperty('--on-surface', colors.onSurface);
  }

  // ---------------------------------------------------------------- mount a screen
  K.mount = function (root, screen, th, opts = {}) {
    const frame = el('div', 'k-frame', root);
    const s = frame.style;
    const F = th.fonts;
    s.setProperty('--f-display', `'${F.display.family}', 'Kit Greek', serif`); s.setProperty('--w-display', F.display.weight);
    s.setProperty('--f-body', `'${F.body.family}', 'Kit Greek', sans-serif`); s.setProperty('--w-body', F.body.weight);
    s.setProperty('--f-hand', `'${F.hand.family}', 'Kit Greek', cursive`); s.setProperty('--w-hand', F.hand.weight);
    const maskUrl = (n) => `url(${th.base}/assets/${th.style}/masks/${n}.png)`;
    for (const n of ['card', 'stroke', 'swipe', 'underline', 'ring', 'blob', 'dot']) s.setProperty('--m-' + n, maskUrl(n));
    s.setProperty('--radius', th.shape.radius + 'px');

    // mood: a name, or keyframes [[t, name], ...]; weight 0 = low, 1 = bright
    const mood = screen.mood || 'low';
    const moodWeight = (t) => {
      if (typeof mood === 'string') return mood === 'bright' ? 1 : 0;
      let w = mood[0][1] === 'bright' ? 1 : 0;
      for (let i = 1; i < mood.length; i++) {
        const [t0, m0] = mood[i - 1], [t1, m1] = mood[i];
        const a = m0 === 'bright' ? 1 : 0, b = m1 === 'bright' ? 1 : 0;
        if (t >= t1) w = b; else if (t > t0) { w = lerp(a, b, ease.inOut((t - t0) / (t1 - t0))); break; }
      }
      return w;
    };
    const low = { ...th.colors, ...((th.moods && th.moods.low && th.moods.low.colors) || {}) };
    const high = { ...low, ...((th.moods && th.moods.bright && th.moods.bright.colors) || {}) };
    let uid = 0;
    const ctx = { theme: th, duration: screen.duration, moodWeight, maskUrl, uid: () => ++uid,
      asset: (f) => `${th.base}/assets/${th.id}/${f}` };
    const layers = [];
    const all = [{ type: 'background', ...(screen.background || {}) }, ...screen.layers];
    if (opts.safe) all.push({ type: 'safe' });
    all.forEach((L, i) => {
      const f = C[L.type];
      if (!f) throw new Error('unknown component ' + L.type);
      const c = f(L, ctx);
      c.el.dataset.layer = i; c.el.dataset.type = L.type;
      if (L.id) c.el.dataset.id = L.id;
      frame.appendChild(c.el);
      layers.push({ c, i, in: L.in, out: L.out, boil: L.type !== 'background' && L.type !== 'safe' });
    });

    function seek(t) {
      // stepped motion ("on twos") quantises time; the theme's jitter "boils" each layer per step
      const fps = th.motion.fps, steps = th.motion.steps || 1;
      const tq = steps > 1 ? Math.floor(t * fps / steps) * steps / fps : t;
      const w = moodWeight(tq);
      const colors = {};
      for (const k of Object.keys(low)) colors[k] = low[k].startsWith('#') && high[k].startsWith('#') ? mixHex(low[k], high[k], w) : low[k];
      const rl = th.bgMeta['bg.jpg'], rh = th.bgMeta[(th.moods && th.moods.bright && th.moods.bright.bg) || ''] || rl;
      applyVars(frame, th, colors, rl ? [mixHex(rl.lo, rh.lo, w), mixHex(rl.hi, rh.hi, w)] : []);
      const step = Math.floor(t * fps / steps);
      for (const L of layers) {
        if (L.in != null || L.out != null) L.c.el.style.opacity = '';   // components that never set opacity start from 1
        L.c.update(tq);
        if (L.in != null) L.c.el.style.opacity = (L.c.el.style.opacity === '' ? 1 : +L.c.el.style.opacity) * prog(tq, L.in, 0.35);   // any layer can fade in (e.g. the rig)
        if (L.out != null) L.c.el.style.opacity = (L.c.el.style.opacity === '' ? 1 : +L.c.el.style.opacity) * (1 - prog(tq, L.out, 0.35));
        if (th.motion.jitter && L.boil) {
          const j = th.motion.jitter;
          L.c.el.style.translate = `${(hash(step * 7 + L.i) - 0.5) * 2 * j}px ${(hash(step * 13 + L.i * 3) - 0.5) * 2 * j}px`;
        }
      }
    }
    frame.__safe = K.reel.safe;
    // centre the screen's content block (everything but background, character, captions and source) in its zone.
    // Measured with offsetTop/offsetHeight, so entrance transforms do not matter; call after the fonts have loaded.
    function layout() {
      if (!screen.center) return;
      const skip = new Set(['background', 'rig', 'caption', 'source', 'safe', 'image']);
      const els = all.map((L, i) => (skip.has(L.type) || L.fixed ? null : layers[i].c.el)).filter(Boolean);   // fixed: stays put (e.g. a stamp next to the character)
      els.forEach((e) => (e.style.marginTop = ''));
      let y0 = 1e9, y1 = -1e9;
      for (const e of els) { y0 = Math.min(y0, e.offsetTop); y1 = Math.max(y1, e.offsetTop + e.offsetHeight); }
      const [z0, z1] = screen.zone || (all.some((L) => L.type === 'rig') ? K.reel.zoneRig : K.reel.zone);
      let dy = Math.round((z0 + z1 - y0 - y1) / 2);
      if (y1 - y0 > z1 - z0) dy = z0 - y0;            // taller than the zone: start at its top
      els.forEach((e) => (e.style.marginTop = dy + 'px'));
    }
    seek(0);
    return { frame, seek, layout, duration: screen.duration };
  };

  // ---------------------------------------------------------------- accessibility audit (geometry part)
  /** Collects, for the frame as it is now: every visible text run (tight boxes from Range rects, colour,
   *  font size, layer) and every solid design element (painted masks, cards, images, diagram strokes).
   *  tools/audit_screens.py adds the pixel part (contrast against what is really behind the text). */
  K.audit = function (frame) {
    const fr = frame.getBoundingClientRect();
    const rel = (r) => ({ x: r.left - fr.left, y: r.top - fr.top, w: r.width, h: r.height });
    const layerOf = (n) => { const l = n.closest('[data-layer]'); return l ? l.dataset.layer : '-1'; };
    const typeOf = (n) => { const l = n.closest('[data-layer]'); return l ? l.dataset.type : ''; };
    const opacity = (n) => { let o = 1; for (let e = n; e && e !== frame.parentNode; e = e.parentElement) o *= +getComputedStyle(e).opacity; return o; };
    const texts = [], solids = [];
    const ids = new Map(); const idOf = (n) => { if (!ids.has(n)) ids.set(n, ids.size + 1); return ids.get(n); };
    const ancestors = (n) => { const a = []; for (let e = n; e && e !== frame; e = e.parentElement) a.push(idOf(e)); return a; };
    const walker = document.createTreeWalker(frame, NodeFilter.SHOW_TEXT);
    let node = 0;
    for (let tn = walker.nextNode(); tn; tn = walker.nextNode()) {
      node++;
      if (!tn.textContent.trim()) continue;
      const e = tn.parentElement, cs = getComputedStyle(e);
      if (typeOf(e) === 'safe') continue;
      const op = opacity(e); if (op < 0.5) continue;
      const range = document.createRange(); range.selectNodeContents(tn);
      for (const r of range.getClientRects()) {
        if (r.width < 2) continue;
        texts.push({ text: tn.textContent.trim().slice(0, 40), full: tn.textContent.trim(), ...rel(r), color: cs.color, size: parseFloat(cs.fontSize),
          weight: +cs.fontWeight || 400, layer: layerOf(e), type: typeOf(e), opacity: op, node, anc: ancestors(e) });
      }
    }
    // strokes: points sampled along the path (its bounding box would flag everything near a diagonal arrow)
    frame.querySelectorAll('svg path').forEach((e) => {
      if (!e.closest('[data-layer]') || opacity(e) < 0.3 || e.closest('defs, marker')) return;
      const L = layerOf(e), T = typeOf(e), n = e.getTotalLength(), m = e.getScreenCTM();
      const hw = (+e.getAttribute('stroke-width') || 6) / 2 + 2;
      for (let k = 0; k <= 60; k++) {
        const q = e.getPointAtLength(n * k / 60), pt = new DOMPoint(q.x, q.y).matrixTransform(m);
        solids.push({ x: pt.x - fr.left - hw, y: pt.y - fr.top - hw, w: 2 * hw, h: 2 * hw, layer: L, type: T, kind: 'stroke' });
      }
    });
    frame.querySelectorAll('.k-axis').forEach((e) => {
      if (opacity(e) < 0.3) return;
      solids.push({ ...rel(e.getBoundingClientRect()), layer: layerOf(e), type: typeOf(e), kind: 'axis' });
    });
    frame.querySelectorAll('.k-guard').forEach((e) => {   // no-text zones (a character's face)
      if (opacity(e) < 0.3) return;
      solids.push({ ...rel(e.getBoundingClientRect()), layer: layerOf(e), type: typeOf(e), kind: 'guard' });
    });
    frame.querySelectorAll('.k-paint, .k-layer[style*="url("]').forEach((e) => {
      const L = layerOf(e), T = typeOf(e);
      if (L === '0' || L === '-1' || T === 'safe' || opacity(e) < 0.3) return;
      const r = e.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return;
      // owner: the element this shape belongs to; it may sit under text inside that element only
      solids.push({ ...rel(r), layer: L, type: T, kind: e.className.replace('k-paint ', ''), owner: idOf(e.parentElement) });
    });
    return { texts, solids, safe: frame.__safe };
  };

  window.KIT = K;
})();
