"""Stage 3 (character): the render sheet, every pose the script needs at phone size, for the visual review and the gate.

    python3 tools/character_sheet.py projects/02-how-we-made-it

Reads <project>/art/character/character.json:

    {"name": "Bia", "decision": "reuse" | "new",
     "decision_note": "who decided, when",
     "rig": "projects/01-metapsi-bia/art/rig/rig.json",            (repo-relative)
     "needs": [
       {"scene": 1, "need": "at her desk, low mood", "pose": {"mood": "low", "face": "tired"}},
       {"scene": 4, "need": "the arm before the elbow fix", "files": ["projects/02-.../art/character/elbows_before.jpg"]}
     ]}

A `pose` is composed from the rig: the base of its mood, the face layer at the rig's face box, and the pen. A `files`
need shows the files as they are. Each tile is 390 px wide, a phone's width in CSS pixels, so the sheet shows the art at
the size a viewer sees it. Writes art/character/sheet.jpg (tiles labelled "scene N · need").
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
TILE = 390                      # phone width in CSS px
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def compose(rig_path, mood, face):
    rig_dir = Path(rig_path).parent
    r = json.load(open(rig_path))
    img = Image.open(rig_dir / r[f'base_{mood}']).convert('RGBA')
    fx, fy, fw, fh = r['face']['box']
    f = Image.open(rig_dir / r['face']['src'][face]).convert('RGBA').resize((fw, fh))
    img.alpha_composite(f, (fx, fy))
    if 'pen' in r:
        px, py, pw, ph = r['pen']['box']
        img.alpha_composite(Image.open(rig_dir / r['pen']['src']).convert('RGBA').resize((pw, ph)), (px, py))
    return img.convert('RGB')


def tiles(spec):
    for need in spec['needs']:
        label = f"scene {need['scene']} · {need['need']}"
        if 'pose' in need:
            yield label, [compose(ROOT / spec['rig'], need['pose']['mood'], need['pose']['face'])]
        else:
            yield label, [Image.open(ROOT / f).convert('RGB') for f in need['files']]


def fit(img, w):
    return img.resize((w, round(img.height * w / img.width)), Image.LANCZOS)


def main():
    P = Path(sys.argv[1]) if Path(sys.argv[1]).is_absolute() else ROOT / sys.argv[1]
    spec = json.load(open(P / 'art' / 'character' / 'character.json'))
    font = ImageFont.truetype(FONT, 18)
    rows = []
    for label, imgs in tiles(spec):
        ims = [fit(i, TILE) for i in imgs]
        h = max(i.height for i in ims)
        row = Image.new('RGB', (len(ims) * (TILE + 12) - 12, h + 34), '#26262a')
        for k, i in enumerate(ims):
            row.paste(i, (k * (TILE + 12), 34))
        ImageDraw.Draw(row).text((0, 6), label, fill='#f2efe6', font=font)
        rows.append(row)
    pad = 24
    W = max(r.width for r in rows) + 2 * pad
    sheet = Image.new('RGB', (W, sum(r.height + pad for r in rows) + pad + 40), '#26262a')
    ImageDraw.Draw(sheet).text((pad, 14), f"{spec['name']} · {spec['decision']} · tiles at phone width ({TILE} px)",
                               fill='#f2efe6', font=ImageFont.truetype(FONT, 22))
    y = 40 + pad
    for r in rows:
        sheet.paste(r, (pad, y)); y += r.height + pad
    out = P / 'art' / 'character' / 'sheet.jpg'
    sheet.save(out, quality=88)
    print(f'{out.relative_to(ROOT)}: {len(rows)} needs, {sheet.size[0]}x{sheet.size[1]}')


if __name__ == '__main__':
    main()
