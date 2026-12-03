"""band_masks.py: the bright page of a GrainBook theme as recolourable layers, for live colour pickers.

    python3 kit/paint/band_masks.py grainbook-warm <out dir>

Paints the theme's bands with the painter's own seed and strokes three times: in pure red/green/blue (the share of
each band per pixel -> band0/1/2.png alpha masks) and in mid grey (the brush and paper texture -> texture.png, 128 =
no change, meant for mix-blend-mode: soft-light). A page colours each mask with a band colour and lays the texture
over it, so a new palette shows with the same wavy borders and grain as a real repaint. Half size (540 x 960).
"""
import json, os, sys
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '.claude', 'skills', 'claude-drawing', 'lib'))
from grainbook import GrainBook   # noqa: E402


def paint(theme, bands):
    c = theme['moods']['bright']['paint']
    g = GrainBook(1080, 1920, seed=theme['seed'], keep_stages=False)
    g.paper(tone=c['paper'])
    g.finish(grain=1.0, speckle=1.0, soft=0.25)
    g.bands(g.full(), bands, c['band_ys'], angle=-6, wave=18, period=700, seed=11)
    path = '/tmp/_band.png'; g.save(path)
    return np.asarray(Image.open(path).convert('RGB'), np.float32)


def main():
    th = json.load(open(os.path.join(HERE, '..', 'themes', sys.argv[1] + '.json'))); out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    rgb = paint(th, ['#ff0000', '#00ff00', '#0000ff'])
    w = rgb / np.maximum(rgb.sum(-1, keepdims=True), 1)
    for i in range(3):
        a = Image.fromarray((np.clip(w[..., i], 0, 1) * 255).astype(np.uint8), 'L').resize((540, 960), Image.LANCZOS)
        m = Image.new('RGBA', a.size, (0, 0, 0, 0)); m.putalpha(a)          # CSS masks read the alpha channel
        m.save(os.path.join(out, f'band{i}.png'), optimize=True)
    grey = paint(th, ['#808080'] * 3).mean(-1)
    tex = np.clip(128 + 2.2 * (grey - np.median(grey)), 0, 255).astype(np.uint8)   # soft-light halves the swing: doubled to match a real repaint
    Image.fromarray(tex, 'L').resize((540, 960), Image.LANCZOS).save(os.path.join(out, 'texture.jpg'), quality=85)
    print('masks + texture ->', out)


if __name__ == '__main__':
    main()
