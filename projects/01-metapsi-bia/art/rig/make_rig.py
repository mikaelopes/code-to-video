"""Export Bia's animation rig from the GrainBook look-dev scene (production art, stage 6 start).

Layers (written next to this file, described in rig.json for kit/components 'rig'):
  base_low.jpg, base_bright.jpg   the full scene per mood, without the pencil on the desk
  face_<expr>.png                 the inner face (eyes, brows, nose, mouth) per expression, feathered RGBA crop.
                                  Skin is painted before the features, so a crop drops onto either base with no seam;
                                  faces carry no mood colour, so one set serves both moods.
  pen.png                         the pen in her right hand, its own RGBA layer, rotated about `pivot` (the grip)

python3 make_rig.py            (about 70 s: 6 full renders)
"""
import json, os, sys, time
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lookdev'))
import grainbook_bia_tired as scene_mod                      # the look-dev scene, reused as is
from grainbook import GrainBook

W, H = scene_mod.W, scene_mod.H
HX, HY = scene_mod.HX, scene_mod.HY
FACE = (HX - 66, HY - 16, HX + 66, HY + 90)                  # inner face box: below the fringe, inside the cheeks
FEATHER = 8
EXPRS = ['tired', 'smile', 'blink-tired', 'blink-smile']
# the pen: tip on the desk, grip in the right hand, end up and to the right
GRIP, TIP, END = (652, 1280), (630, 1320), (716, 1166)


def render(mood='low', expr='tired', pencil=False):
    scene_mod.M = scene_mod.MOODS[mood]
    scene_mod.EXPR = expr
    scene_mod.PENCIL = pencil
    g = GrainBook(W, H, seed=15, keep_stages=False)
    g.finish(); g.paper()
    scene_mod.scene(g, lambda name: None)
    return g


def feather_mask(w, h, f):
    y = np.minimum(np.arange(h), np.arange(h)[::-1])[:, None]
    x = np.minimum(np.arange(w), np.arange(w)[::-1])[None, :]
    return np.clip(np.minimum(x, y) / f, 0, 1)


def region_alpha(R):
    return R.crop(0, 0, H, W)


def pen_layer():
    """the pen painted alone on a page, cut out by the union of its shapes' masks"""
    g = GrainBook(W, H, seed=21, keep_stages=False)
    g.finish(); g.paper()
    k = g.k
    t = np.array(TIP, np.float32); e = np.array(END, np.float32)
    d = (e - t) / np.linalg.norm(e - t)
    cone = t + d * 22
    body = g.tube([cone, e - d * 16], 11 * k)
    shapes = [body]
    g.fill(body, 'mustard', angle=float(np.degrees(np.arctan2(d[1], d[0]))), streak=0.3, dry=0.15)
    wood = g.poly([t + np.array([-d[1], d[0]]) * 1.5, cone + np.array([-d[1], d[0]]) * 5.5,
                   cone - np.array([-d[1], d[0]]) * 5.5, t - np.array([-d[1], d[0]]) * 1.5])
    g.fill(wood, 'kraft', dry=0, edge=0.5); shapes.append(wood)
    g.dots([tuple(t + d * 3)], 2.6 * k, 'ink')
    eraser = g.tube([e - d * 18, e], 11 * k)
    g.fill(eraser, 'snow', dry=0.1, edge=0.6); shapes.append(eraser)
    band = g.tube([e - d * 22, e - d * 16], 12 * k)
    g.fill(band, 'gold', dry=0, edge=0.5); shapes.append(band)
    # two fingertips wrapped over the grip, so it reads as held
    for j, off in enumerate((-9, 6)):
        c = np.array(GRIP, np.float32) + d * off + np.array([-d[1], d[0]]) * 4
        f = g.blob(float(c[0]), float(c[1]), 11, 8, rough=0.05, seed=40 + j)
        g.fill(f, 'skin', dry=0, edge=0.6); shapes.append(f)
        g.crayon([tuple(c + np.array([-d[1], d[0]]) * 9 - d * 4), tuple(c + np.array([-d[1], d[0]]) * 9 + d * 5)],
                 1.8 * k, 'skin_shade', alpha=0.8, taper=(0.3, 0.3))
    a = np.maximum.reduce([region_alpha(r) for r in shapes])
    rgb = (g.render() * 255 + 0.5).astype(np.uint8)
    ys, xs = np.nonzero(a > 0.01)
    x0, y0, x1, y1 = xs.min() - 4, ys.min() - 4, xs.max() + 5, ys.max() + 5
    rgba = np.dstack([rgb, (np.clip(a, 0, 1) * 255).astype(np.uint8)])[y0:y1, x0:x1]
    Image.fromarray(rgba, 'RGBA').save(os.path.join(HERE, 'pen.png'), optimize=True)
    return [int(x0), int(y0), int(x1 - x0), int(y1 - y0)]


def main():
    T0 = time.time()
    rig = {'size': [W, H], 'face': {'box': [FACE[0], FACE[1], FACE[2] - FACE[0], FACE[3] - FACE[1]], 'src': {}}}
    for mood in ('low', 'bright'):
        g = render(mood, 'tired')
        g.save(os.path.join(HERE, f'base_{mood}.jpg'), quality=86)
        rig[f'base_{mood}'] = f'base_{mood}.jpg'
    x0, y0, x1, y1 = FACE
    fm = feather_mask(x1 - x0, y1 - y0, FEATHER)
    for ex in EXPRS:
        rgb = (render('low', ex).render() * 255 + 0.5).astype(np.uint8)[y0:y1, x0:x1]
        Image.fromarray(np.dstack([rgb, (fm * 255).astype(np.uint8)]), 'RGBA').save(
            os.path.join(HERE, f'face_{ex}.png'), optimize=True)
        rig['face']['src'][ex] = f'face_{ex}.png'
    rig['pen'] = {'src': 'pen.png', 'box': pen_layer(), 'pivot': list(GRIP), 'tip': list(TIP)}
    json.dump(rig, open(os.path.join(HERE, 'rig.json'), 'w'), indent=2)
    print(f'rig written in {time.time() - T0:.0f}s')


if __name__ == '__main__':
    main()
