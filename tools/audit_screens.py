"""Accessibility audit for kit screens: contrast, collisions, minimum type size, safe zone.

Reads what `node tools/snap.mjs ... --audit` writes per screen (<id>.audit.json, <id>.notext.png) and checks:
  contrast   WCAG 2 ratio between the text colour and the REAL pixels behind it (the screenshot with text
             hidden), taken at the 10th percentile so paper grain or a stroke edge cannot hide a bad spot.
             Needs >= 4.5, or >= 3.0 for large text (>= 48 px, or >= 40 px bold, in the 1080-wide frame).
  collision  a text run touching any design element (painted shape, image, diagram stroke, chart axis,
             number badge) or any other text run. Only its own container (card) or highlight (swipe)
             may sit under it. A character's face (the rig's guard zone) takes no text and no shape at all.
  size       text >= 30 px in the 1080 x 1920 frame (about 11 px on a phone held upright).
  figure     a painted card or chip standing off its surroundings (luminance ratio >= 1.3 or colour distance >= 70).
  safe       text inside the reel safe zone the kit reports (K.reel.safe: x 110..970, y 250..1420).

python3 tools/audit_screens.py <snap out dir> [--report docs/....md] [--strict-figure]     exit code 1 if anything fails
(figure is a warning unless --strict-figure; a video's own screens run strict)
"""
import json, os, re, sys
import numpy as np
from PIL import Image

MIN_SIZE, SAFE = 30, dict(x0=40, x1=960, y0=360, y1=1420)


def lum(rgb):
    c = np.asarray(rgb, np.float64) / 255
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c @ np.array([0.2126, 0.7152, 0.0722])


def parse_colour(s):
    v = [float(x) for x in re.findall(r'[\d.]+', s)]
    return v[:3]


def overlap(a, b, pad=2):
    return (a['x'] + pad < b['x'] + b['w'] and b['x'] < a['x'] + a['w'] - pad and
            a['y'] + pad < b['y'] + b['h'] and b['y'] < a['y'] + a['h'] - pad)


def ink(t):
    """the ink band of a line (about 0.8 em around its middle): the line box is taller than the letters and
    overlaps on purpose when the leading is tight"""
    c, hh = t['y'] + t['h'] / 2, 0.4 * t['size']
    return dict(t, y=c - hh, h=2 * hh)


def check(json_path, png_path, full_path):
    geo = json.load(open(json_path))
    img = np.asarray(Image.open(png_path).convert('RGB'))
    full = np.asarray(Image.open(full_path).convert('RGB'))
    # glyph pixels: where the frame with text differs from the frame without it (grown by 2 px for the edge)
    glyph = np.abs(full.astype(np.int16) - img.astype(np.int16)).sum(-1) > 60
    g = glyph.copy()
    for dy in (-2, 0, 2):
        for dx in (-2, 0, 2):
            g |= np.roll(np.roll(glyph, dy, 0), dx, 1)
    glyph = g
    H, W = img.shape[:2]
    issues = []
    for t in geo['texts']:
        tag = f"“{t['text']}”"
        # contrast against the real background
        x0, y0 = max(0, int(t['x'])), max(0, int(t['y']))
        x1, y1 = min(W, int(t['x'] + t['w'])), min(H, int(t['y'] + t['h']))
        sel = glyph[y0:y1, x0:x1] if (x1 > x0 and y1 > y0) else None
        if sel is not None and sel.sum() > 20:
            Lb = lum(img[y0:y1, x0:x1][sel])
            Lt = lum(parse_colour(t['color']))
            ratio = (np.maximum(Lb, Lt) + 0.05) / (np.minimum(Lb, Lt) + 0.05)
            worst = float(np.percentile(ratio, 10))
            large = t['size'] >= 48 or (t['size'] >= 40 and t['weight'] >= 700)
            need = 3.0 if large else 4.5
            if worst < need:
                issues.append(('contrast', f"{tag} {worst:.2f}:1 < {need}:1 ({t['size']:.0f}px)"))
        if t['size'] < MIN_SIZE:
            issues.append(('size', f"{tag} {t['size']:.0f}px < {MIN_SIZE}px"))
        S = geo.get('safe') or SAFE      # the kit reports its reel safe zone (K.reel.safe); older snaps use the default
        if t['y'] < S['y0'] or t['y'] + t['h'] > S['y1'] or t['x'] < S['x0'] or t['x'] + t['w'] > S['x1']:
            issues.append(('safe', f"{tag} at x {t['x']:.0f}–{t['x'] + t['w']:.0f}, y {t['y']:.0f}–{t['y'] + t['h']:.0f}"))
        ti = ink(t)
        for s in geo['solids']:
            # a painted shape may sit under text only when the text lives inside the shape's own element
            # (a card under its text, a swipe under its word, a badge under its number); strokes and axes never
            mine = s.get('owner') in t.get('anc', []) and s['kind'] not in ('stroke', 'axis')
            if not mine and overlap(ti, s):
                issues.append(('collision', f"{tag} (layer {t['layer']} {t['type']}) × {s['kind']} of layer {s['layer']} {s['type']}"))
    # a painted card or chip must stand off what is around it (Mikael: green chips vanished on the green blackboard).
    # Its own fill (median inside, 20 % inset) against a 14 px ring just outside it, in the frame without text:
    # flag when both the luminance ratio and the colour distance are small.
    for s in geo['solids']:
        if not s['kind'].startswith('k-m-card') and not s['kind'].startswith('k-m-swipe'): continue
        x0, y0, x1, y1 = int(s['x']), int(s['y']), int(s['x'] + s['w']), int(s['y'] + s['h'])
        if x1 - x0 < 40 or y1 - y0 < 30 or x0 < 0 or y0 < 0 or x1 > W or y1 > H: continue
        ix, iy = (x1 - x0) // 5, (y1 - y0) // 5
        inner = img[y0 + iy:y1 - iy, x0 + ix:x1 - ix].reshape(-1, 3)
        R = 14
        ring = np.concatenate([img[max(0, y0 - R):y0, x0:x1].reshape(-1, 3), img[y1:min(H, y1 + R), x0:x1].reshape(-1, 3),
                               img[y0:y1, max(0, x0 - R):x0].reshape(-1, 3), img[y0:y1, x1:min(W, x1 + R)].reshape(-1, 3)])
        if len(inner) < 50 or len(ring) < 50: continue
        a_, b_ = np.median(inner, 0), np.median(ring, 0)
        la, lb = lum(a_), lum(b_)
        ratio = (max(la, lb) + 0.05) / (min(la, lb) + 0.05)
        dist = float(np.linalg.norm(a_ - b_))
        if ratio < 1.3 and dist < 70:
            issues.append(('figure', f"{s['kind']} of layer {s['layer']} {s['type']} blends into what is around it ({ratio:.2f}:1, Δ {dist:.0f})"))
    # no shape (card, chip, stroke) may cover a character's face either: guards are no-go zones for everything
    guards = [g for g in geo['solids'] if g['kind'] == 'guard']
    for g in guards:
        for s in geo['solids']:
            if s['kind'] != 'guard' and s['layer'] != g['layer'] and overlap(s, g):
                issues.append(('collision', f"{s['kind']} of layer {s['layer']} {s['type']} covers the character's face (layer {g['layer']})"))
    texts = [ink(t) for t in geo['texts']]
    for i, a in enumerate(texts):
        for b in texts[i + 1:]:
            if a.get('node') != b.get('node') and overlap(a, b):      # lines of one paragraph are fine
                issues.append(('collision', f"“{a['text']}” × “{b['text']}” (layers {a['layer']}/{b['layer']})"))
    # one line per distinct issue
    seen, out = set(), []
    for k, m in issues:
        if (k, m) not in seen: seen.add((k, m)); out.append((k, m))
    return out


def main():
    root = sys.argv[1]
    report = sys.argv[sys.argv.index('--report') + 1] if '--report' in sys.argv else None
    strict = '--strict-figure' in sys.argv
    lines, total, screens, warns = ['| theme | screen | check | issue |', '|---|---|---|---|'], 0, 0, []
    for theme in sorted(os.listdir(root)):
        d = os.path.join(root, theme)
        if not os.path.isdir(d): continue
        for f in sorted(os.listdir(d)):
            if not f.endswith('.audit.json'): continue
            sid = f[:-len('.audit.json')]
            screens += 1
            for k, m in check(os.path.join(d, f), os.path.join(d, sid + '.notext.png'), os.path.join(d, sid + '.png')):
                if k == 'figure' and not strict:      # a warning unless --strict-figure (the video's screens run strict)
                    warns.append(f'| {theme} | {sid} | {k} (warning) | {m} |'); continue
                lines.append(f'| {theme} | {sid} | {k} | {m} |'); total += 1
    summary = f'{screens} screens audited, {total} issue(s)'
    print(summary)
    if total: print('\n'.join(lines))
    if warns: print(f'{len(warns)} warning(s)\n' + '\n'.join(warns))
    if report:
        with open(report, 'w') as fh:
            fh.write(f'# Screen audit\n\nGenerated by `tools/audit_screens.py`. {summary}.\n\n' + ('\n'.join(lines) if total else 'All checks pass.') + '\n')
    sys.exit(1 if total else 0)


if __name__ == '__main__':
    main()
