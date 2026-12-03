"""Contact sheet: a grid of 1080x1920 screen PNGs, labelled, for review and docs.

python3 tools/contact_sheet.py <dir with PNGs> <out.jpg> [--cols 6] [--width 270] [--title TEXT]
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont


def main():
    src, out = sys.argv[1], sys.argv[2]
    opt = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    cols, w = int(opt('--cols', 6)), int(opt('--width', 270))
    title = opt('--title', os.path.basename(os.path.normpath(src)))
    files = sorted(f for f in os.listdir(src) if f.endswith('.png') and not f.endswith('.notext.png'))
    h = w * 16 // 9
    rows = (len(files) + cols - 1) // cols
    pad, top, lab = 16, 56, 30
    sheet = Image.new('RGB', (pad + cols * (w + pad), top + rows * (h + lab + pad)), '#26262a')
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype('DejaVuSans-Bold.ttf', 24); small = ImageFont.truetype('DejaVuSans.ttf', 18)
    except OSError:
        font = small = ImageFont.load_default()
    d.text((pad, 16), title, fill='#ffffff', font=font)
    for i, f in enumerate(files):
        x, y = pad + (i % cols) * (w + pad), top + (i // cols) * (h + lab + pad)
        sheet.paste(Image.open(os.path.join(src, f)).convert('RGB').resize((w, h), Image.LANCZOS), (x, y))
        d.text((x, y + h + 5), f[:-4], fill='#cccccc', font=small)
    sheet.save(out, quality=86)
    print('saved', out, sheet.size)


if __name__ == '__main__':
    main()
