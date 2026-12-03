"""bundle_live.py: the live colour picker as one self-contained HTML file (kit, fonts, masks, data inlined).

    python3 tools/bundle_live.py projects/01-metapsi-bia/moodboard/live  ->  <dir>/seletor_de_cores.html

The page in <dir>/index.html loads the kit and its files by path (to serve from a folder). This inlines
kit.js (its theme, bg.json, font and mask URLs swapped for embedded data), kit.css, screens.json,
presets.json and the band masks, so the file opens on its own, with no server.
"""
import base64, json, sys
from pathlib import Path

D = Path(sys.argv[1]); K = Path('kit')
uri = lambda p, t: f'data:{t};base64,' + base64.b64encode(Path(p).read_bytes()).decode()
theme = json.load(open(K / 'themes/grainbook-warm.json'))
fonts = {f: uri(K / 'fonts' / f, 'font/woff2') for f in sorted(p.name for p in (K / 'fonts').glob('*.woff2'))}
masks = {p.stem: uri(p, 'image/png') for p in sorted((K / 'assets/grainbook/masks').glob('*.png'))}
js = (K / 'components/kit.js').read_text()
for a, b in [("const th = await (await fetch(`${base}/themes/${id}.json`)).json();", "const th = JSON.parse(JSON.stringify(window.__THEME));"),
             ("src:url(${base}/fonts/${file})", "src:url(${window.__FONTS[file]})"),
             ("try { th.bgMeta = await (await fetch(`${base}/assets/${id}/bg.json`)).json(); } catch (e) { th.bgMeta = {}; }",
              "th.bgMeta = window.__BGMETA || {};"),
             ("const maskUrl = (n) => `url(${th.base}/assets/${th.style}/masks/${n}.png)`;", "const maskUrl = (n) => `url(${window.__MASKS[n]})`;")]:
    assert a in js, a; js = js.replace(a, b)
html = (D / 'index.html').read_text()
data = ('<script>window.__THEME=' + json.dumps(theme, ensure_ascii=False) + ';window.__FONTS=' + json.dumps(fonts) +
        ';window.__MASKS=' + json.dumps(masks) + ';window.__BGMETA=' + (K / 'assets/grainbook-warm/bg.json').read_text() +
        ';window.__SCREENS=' + (D / 'screens.json').read_text() + ';window.__PRESETS=' + (D / 'presets.json').read_text() + ';</script>')
for a, b in [('<link rel="stylesheet" href="kit/components/kit.css">', '<style>' + (K / 'components/kit.css').read_text() + '</style>'),
             ('<script src="kit/components/kit.js"></script>', data + '<script>' + js + '</script>'),
             ("fetch('screens.json').then((r) => r.json())", "Promise.resolve(window.__SCREENS)"),
             ("fetch('presets.json').then((r) => r.json())", "Promise.resolve(window.__PRESETS)")]:
    assert a in html, a; html = html.replace(a, b)
bands = json.dumps([uri(D / 'page' / f'band{i}.png', 'image/png') for i in range(3)])
a_ = '-webkit-mask-image:url(page/band${i}.png);mask-image:url(page/band${i}.png)'
assert a_ in html; html = html.replace(a_, '-webkit-mask-image:url(${window.__BANDS[i]});mask-image:url(${window.__BANDS[i]})')
html = html.replace('<script>window.__THEME=', '<script>window.__BANDS=' + bands + ';window.__THEME=', 1)
html = html.replace('url(page/texture.jpg)', f'url({uri(D / "page/texture.jpg", "image/jpeg")})')
out = D / 'seletor_de_cores.html'; out.write_text(html)
print(f'{out}: {len(html) // 1024} KB')
