"""frame_strip.py: a strip of a video's frames, one every N seconds, each labelled with its time, for the final review.

    python3 tools/frame_strip.py <video.mp4> <strip.jpg> [--every 2] [--width 216] [--cols 10]
"""
import argparse, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video'); ap.add_argument('out')
    ap.add_argument('--every', type=float, default=2.0); ap.add_argument('--width', type=int, default=216)
    ap.add_argument('--cols', type=int, default=10)
    a = ap.parse_args()
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(['ffmpeg', '-v', 'error', '-i', a.video, '-vf', f'fps=1/{a.every},scale={a.width}:-2',
                        f'{d}/f%04d.png'], check=True)
        frames = sorted(Path(d).glob('f*.png'))
        ims = [Image.open(f).convert('RGB') for f in frames]
    w, h = ims[0].size
    lab, pad = 22, 8
    rows = (len(ims) + a.cols - 1) // a.cols
    sheet = Image.new('RGB', (pad + a.cols * (w + pad), pad + rows * (h + lab + pad)), '#26262a')
    d = ImageDraw.Draw(sheet); font = ImageFont.truetype(FONT, 15)
    for k, im in enumerate(ims):
        x, y = pad + (k % a.cols) * (w + pad), pad + (k // a.cols) * (h + lab + pad)
        sheet.paste(im, (x, y + lab))
        t = k * a.every                     # fps=1/N takes the frame at the middle of each N-second span
        d.text((x, y + 3), f'{int(t // 60)}:{t % 60:04.1f}–{int((t + a.every) // 60)}:{(t + a.every) % 60:04.1f}', fill='#f2efe6', font=font)
    sheet.save(a.out, quality=86)
    print(f'{a.out}: {len(ims)} frames, {sheet.size[0]}x{sheet.size[1]}')


if __name__ == '__main__':
    main()
