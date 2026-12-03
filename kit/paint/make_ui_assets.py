"""Paint the kit's UI textures with the same style libraries as the art, so screens match the characters.

Two kinds of output, both under kit/assets/:
  <style>/masks/*.png   colour-free alpha masks (card, stroke, swipe, ring, underline, blob). The HTML kit
                        colours them with CSS `mask-image`, so one painted mask serves every palette of a style.
  <theme>/bg.jpg        a 1080x1920 painted background per theme (palette-specific).

Masks are painted in ink on a single 1000x1800 sheet (so the paper grain keeps its scale) and cut out.
Alpha comes from how far each pixel moved from bare paper towards ink: the painted grain survives in the mask.

python3 kit/paint/make_ui_assets.py [--only <style>]
"""
import json, os, sys, time
import numpy as np
from PIL import Image

KIT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
ROOT = os.path.dirname(KIT)
sys.path.insert(0, os.path.join(ROOT, '.claude', 'skills', 'claude-drawing', 'lib'))

SHEET_W, SHEET_H = 1000, 1800
# where each mask is painted on the sheet: name -> (x0, y0, x1, y1)
SLOTS = {
    'card':      (40, 40, 960, 600),
    'stroke':    (40, 660, 960, 760),
    'swipe':     (40, 800, 960, 940),
    'underline': (40, 980, 960, 1040),
    'ring':      (60, 1080, 700, 1720),
    'blob':      (720, 1100, 980, 1360),
    'dot':       (740, 1440, 960, 1660),
}


def alpha_from(sheet, paper, ink):
    """0 where the sheet is bare paper, 1 where it is full ink (per-pixel, by luminance)"""
    lum = sheet @ np.array([0.299, 0.587, 0.114], np.float32)
    lp = float(np.dot(paper, [0.299, 0.587, 0.114])); li = float(np.dot(ink, [0.299, 0.587, 0.114]))
    a = (lp - lum) / (lp - li)
    return np.clip((a - 0.06) / 0.94, 0, 1)


def save_masks(img, paper, ink, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    A = alpha_from(img, paper, ink)
    for name, (x0, y0, x1, y1) in SLOTS.items():
        a = A[y0:y1, x0:x1]
        rgba = np.zeros(a.shape + (4,), np.uint8)
        rgba[..., 3] = (a * 255 + 0.5).astype(np.uint8)
        Image.fromarray(rgba, 'RGBA').save(os.path.join(out_dir, f'{name}.png'), optimize=True)


# ---------------------------------------------------------------- GrainBook
def grainbook_masks(out_dir):
    from grainbook import GrainBook, hexc
    g = GrainBook(SHEET_W, SHEET_H, seed=7, keep_stages=False)
    g.paper()
    g.finish(grain=1.0, speckle=0.6, soft=0.25)
    x0, y0, x1, y1 = SLOTS['card']
    r, p = 40, 14                                                    # rounded rectangle: two rects + 4 corners
    card = g.rect(x0 + p + r, y0 + p, x1 - p - r, y1 - p) | g.rect(x0 + p, y0 + p + r, x1 - p, y1 - p - r)
    for cx in (x0 + p + r, x1 - p - r):
        for cy in (y0 + p + r, y1 - p - r):
            card = card | g.ellipse(cx, cy, r)
    g.fill(card, 'ink', angle=-6, mottle=0.06, seed=2)
    x0, y0, x1, y1 = SLOTS['stroke']
    g.brush([(x0 + 10, (y0 + y1) / 2 + 4), (x1 - 10, (y0 + y1) / 2 - 4)], (y1 - y0) * 0.78, 'ink', taper=(0.02, 0.05),
            seed=3)
    x0, y0, x1, y1 = SLOTS['swipe']
    g.brush([(x0 + 14, (y0 + y1) / 2 + 10), (x1 - 14, (y0 + y1) / 2 - 8)], (y1 - y0) * 0.72, 'ink', taper=(0.04, 0.1),
            seed=4)
    x0, y0, x1, y1 = SLOTS['underline']
    g.crayon([(x0 + 10, y1 - 22), ((x0 + x1) / 2, y1 - 30), (x1 - 10, y1 - 26)], 14, 'ink', seed=5)
    x0, y0, x1, y1 = SLOTS['ring']
    cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - 20
    g.fill(g.ellipse(cx, cy, r) - g.ellipse(cx, cy, r * 0.74), 'ink', angle=30, seed=6)
    x0, y0, x1, y1 = SLOTS['blob']
    g.fill(g.blob((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - 16, (y1 - y0) / 2 - 16, rough=0.1, seed=8), 'ink',
           angle=20, seed=9)
    x0, y0, x1, y1 = SLOTS['dot']
    g.fill(g.ellipse((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2 - 14), 'ink', angle=-30, seed=10)
    save_masks(g.render(), hexc('paper'), hexc('ink'), out_dir)


def grainbook_bg(theme, out_path):
    from grainbook import GrainBook
    c = theme['paint']
    g = GrainBook(1080, 1920, seed=theme['seed'], keep_stages=False)
    g.paper(tone=c['paper'])
    g.finish(grain=1.0, speckle=1.0, soft=0.25)
    full = g.full()
    g.bands(full, c['bands'], c['band_ys'], angle=-6, wave=18, period=700, seed=11)
    if c.get('glow'):                    # one soft light patch behind the content area; no mottle (reads as camo)
        g.scumble(g.blob(540, 860, 600, 760, rough=0.05, seed=13), c['glow'], cover=0.22, angle=-8, seed=14)
    g.save(out_path)


def compact(path, quality=82):
    """re-save a background lighter: q82 keeps the paper grain and halves the size of the library's q92"""
    Image.open(path).save(path, quality=quality, subsampling=0, optimize=True)


def measure_bg(path):
    """darkest and lightest real colours of a painted background inside the text safe zone (1st / 99th
    percentile of luminance); kit.js checks text contrast against both, not against one flat colour"""
    a = np.asarray(Image.open(path).convert('RGB'), np.float32)[360:1420, 0:960].reshape(-1, 3)
    L = a @ np.array([0.299, 0.587, 0.114], np.float32)
    out = {}
    for name, q in (('lo', 1), ('hi', 99)):
        v = np.percentile(L, q)
        c = np.median(a[np.abs(L - v) < 3], axis=0)
        out[name] = '#' + ''.join(f'{int(round(x)):02x}' for x in c)
    return out


STYLES = {
    # a new style plugs in here: a function that paints the masks sheet and one that paints a background
    'grainbook': (grainbook_masks, grainbook_bg),
}


def main():
    only = sys.argv[sys.argv.index('--only') + 1] if '--only' in sys.argv else None
    themes_dir = os.path.join(KIT, 'themes')
    themes = [json.load(open(os.path.join(themes_dir, f))) for f in sorted(os.listdir(themes_dir)) if f.endswith('.json')]
    done = set()
    for th in themes:
        style = th['style']
        if only and style != only: continue
        masks, bg = STYLES[style]
        T0 = time.time()
        if style not in done:
            masks(os.path.join(KIT, 'assets', style, 'masks'))
            done.add(style)
        os.makedirs(os.path.join(KIT, 'assets', th['id']), exist_ok=True)
        d = os.path.join(KIT, 'assets', th['id'])
        bg(th, os.path.join(d, 'bg.jpg'))
        compact(os.path.join(d, 'bg.jpg'))
        meta = {'bg.jpg': measure_bg(os.path.join(d, 'bg.jpg'))}
        for mood, m in th.get('moods', {}).items():          # extra backgrounds, e.g. a brighter 'improvement' mood
            if 'paint' in m:
                bg(dict(th, paint=m['paint']), os.path.join(d, m['bg']))
                compact(os.path.join(d, m['bg']))
                meta[m['bg']] = measure_bg(os.path.join(d, m['bg']))
        json.dump(meta, open(os.path.join(d, 'bg.json'), 'w'), indent=2)
        print(f"{th['id']}: {time.time() - T0:.1f}s")


if __name__ == '__main__':
    main()
