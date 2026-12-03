"""apply_palette.py: put a palette from the live colour picker into the video's theme and repaint its page.

    python3 tools/apply_palette.py result.json [--theme grainbook-warm]     (or the JSON on stdin)

The picker (projects/01-metapsi-bia/moodboard/live, "Copiar resultado") gives {palette, bands: [top, middle, low],
colors: {...}}. This writes them into the theme's bright mood (bg = the middle band), repaints the bright page with
kit/paint/make_ui_assets.py and the picker's band masks, and prints the WCAG checks. Update MOTION.md's colour
table from the printed values.
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
from palette import ratio   # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), '..')
KEYS = ['surface', 'surfaceDark', 'accent', 'negative', 'accent2', 'highlight', 'swipe', 'positive', 'muted', 'neutral', 'shadow']


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    theme_id = sys.argv[sys.argv.index('--theme') + 1] if '--theme' in sys.argv else 'grainbook-warm'
    if theme_id in args: args.remove(theme_id)
    res = json.load(open(args[0])) if args else json.load(sys.stdin)
    bands, c = res['bands'], res['colors']
    p = os.path.join(ROOT, 'kit', 'themes', theme_id + '.json'); th = json.load(open(p))
    th['colors'].setdefault('surfaceDark', c['surfaceDark']); th['colors'].setdefault('swipe', th['colors']['highlight'])
    th['moods']['bright']['colors'] = dict({k: c[k] for k in KEYS if k in c}, bg=bands[1])
    th['moods']['bright']['paint'] = dict(th['moods']['bright']['paint'], bands=bands, glow=None)
    json.dump(th, open(p, 'w'), indent=2, ensure_ascii=False)
    subprocess.run([sys.executable, 'make_ui_assets.py', '--only', th['style']], cwd=os.path.join(ROOT, 'kit', 'paint'), check=True)
    ink, light = '#241812', '#fffaf0'
    for name, f, b, need in [('ink on top band', ink, bands[0], 4.5), ('ink on middle band', ink, bands[1], 4.5), ('ink on low band', ink, bands[2], 4.5),
                             ('ink on card', ink, c['surface'], 4.5), ('cream on statement card', light, c['surfaceDark'], 4.5),
                             ('cream on badge', light, c['accent2'], 4.5), ('card vs page', c['surface'], bands[1], 1.3)]:
        r = ratio(f, b); print(f"{'ok ' if r >= need else 'LOW'} {name:26} {r:5.2f}:1 (needs {need})")
    print(f"applied '{res.get('palette', '?')}' to {theme_id}: bands {bands}")


if __name__ == '__main__':
    main()
