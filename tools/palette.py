"""palette.py: build candidate bright palettes for the GrainBook kit from one base hex each (an art paint).

    python3 tools/palette.py --out projects/01-metapsi-bia/moodboard/palettes.json [--themes]

Method (color-palette skill, jezweb): an 11-shade scale per base (HSL, hue kept, lightness 97..10, saturation
x0.80..0.95 on the light shades so they do not turn into pastels), then roles from fixed shades:
page bands 200/300/400 (100/200 read as pastel and lose the cards), card 50, the statement card 900 of a partner hue, muted text 800, neutral 300.
Semantic colours (positive, negative/accent, highlight) stay the same in every model: they carry meaning.
Every text pair is checked against WCAG 2 (color-palette-generator skill, DhanushNehru): 4.5:1, 3:1 for large text.
--themes writes kit/themes/mb-<id>.json (the bright mood) so tools/snap.mjs can render real screens with each model.
"""
import argparse, colorsys, copy, json
from pathlib import Path

SHADES = {50: (97, .80), 100: (94, .80), 200: (87, .85), 300: (75, .90), 400: (62, .95), 500: (48, 1),
          600: (40, 1), 700: (33, 1), 800: (27, 1), 900: (20, 1), 950: (10, 1)}


def hsl(hexc):
    r, g, b = (int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h, s, l


def to_hex(h, s, l):
    return '#' + ''.join(f'{round(x * 255):02x}' for x in colorsys.hls_to_rgb(h, l, s))


def scale(base):
    h, s, _ = hsl(base)
    return {k: to_hex(h, min(1, s * m), l / 100) for k, (l, m) in SHADES.items()}


def lum(hexc):
    c = [int(hexc[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    la, lb = lum(a), lum(b)
    return round((max(la, lb) + 0.05) / (min(la, lb) + 0.05), 2)


INK, LIGHT = '#241812', '#fffaf0'
SEMANTIC = {'accent': '#d8331a', 'negative': '#d8331a', 'positive': '#1767c4', 'highlight': '#f6c445'}
ART = {'floor': '#e19c67', 'sky': '#0f81e8', 'board': '#2d6347', 'shirt': '#ea684f', 'dado': '#1e6a82', 'sun': '#f3cd53'}

MODELS = [
    # id, name, page base (an art paint), partner hue for the dark card and badges, why
    ('terracota', 'Terracota do piso', 'floor', 'dado',
     'O laranja do piso, claro e menos saturado: calor de sala de aula sem virar marrom; o azul-petróleo do rodapé '
     'dá o contraponto frio nos cartões de destaque.'),
    ('ceu', 'Céu da janela', 'sky', 'board',
     'O céu que a Bia vê pela janela: azul claro acalma e passa confiança (um tema de saúde mental); o verde do '
     'quadro marca os números. O vermelho e o amarelo saltam mais sobre o frio.'),
    ('quadro', 'Quadro e giz', 'board', 'dado',
     'O verde do quadro clareado como papel de caderno: escola e crescimento; o azul-petróleo do rodapé fica nos '
     'números. Mais neutro e "acadêmico".'),
    ('coral', 'Camisa coral', 'shirt', 'dado',
     'O coral da camisa da Bia, bem claro: o mais caloroso e próximo da personagem, um pêssego sem o amarelo; '
     'cartões de destaque em azul-petróleo.'),
]


def model(mid, name, base_key, partner_key, why):
    S, P = scale(ART[base_key]), scale(ART[partner_key])
    c = dict(SEMANTIC)
    c.update(bg=S[300], surface=S[50], surfaceDark=P[900], muted=S[800], neutral=S[300], shadow=S[300],
             accent2=P[700], swipe=SEMANTIC['highlight'], onBg=INK, onSurface=INK, line=INK)
    bands = [S[200], S[300], S[400]]
    checks = []
    for label, fg, bg in [('texto no fundo (topo)', INK, bands[0]), ('texto no fundo (meio)', INK, bands[1]),
                          ('texto no fundo (base, legenda)', INK, bands[2]), ('texto no cartão', INK, c['surface']),
                          ('meta no cartão', c['muted'], c['surface']), ('creme no cartão escuro', LIGHT, c['surfaceDark']),
                          ('creme no badge', LIGHT, c['accent2']), ('branco no vermelho', LIGHT, c['accent']),
                          ('branco no azul', LIGHT, c['positive']), ('texto no amarelo', INK, c['highlight']),
                          ('cartão sobre o fundo (forma)', c['surface'], bands[1]), ('cartão escuro sobre o fundo (forma)', c['surfaceDark'], bands[1])]:
        r = ratio(fg, bg)
        shape = 'forma' in label
        need = 1.3 if shape and 'escuro' not in label else (3.0 if shape else 4.5)
        checks.append({'pair': label, 'fg': fg, 'bg': bg, 'ratio': r, 'need': need, 'ok': r >= need})
    return {'id': mid, 'name': name, 'base': ART[base_key], 'base_paint': base_key, 'partner': ART[partner_key],
            'partner_paint': partner_key, 'why': why, 'scale': S, 'partner_scale': P, 'colors': c, 'bands': bands, 'checks': checks}


def current():
    th = json.load(open('kit/themes/grainbook-warm.json'))
    c = dict(th['colors']); c.update(th['moods']['bright']['colors'])
    return {'id': 'kraft', 'name': 'Kraft (atual)', 'why': 'A versão de agora, para comparar.', 'colors': c,
            'bands': th['moods']['bright']['paint']['bands'], 'checks': []}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--themes', action='store_true')
    a = ap.parse_args()
    ms = [model(*m) for m in MODELS]
    if a.themes:
        base = json.load(open('kit/themes/grainbook-warm.json'))
        for m in ms:
            th = copy.deepcopy(base); th['id'] = 'mb-' + m['id']; th['label'] = 'Mood board · ' + m['name']
            th['moods']['bright']['colors'] = {k: v for k, v in m['colors'].items() if k not in ('onBg', 'onSurface', 'line')}
            th['moods']['bright']['paint'] = {'paper': 'paper', 'bands': m['bands'], 'band_ys': [480, 1300], 'glow': None}
            json.dump(th, open(f"kit/themes/mb-{m['id']}.json", 'w'), indent=2, ensure_ascii=False)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    json.dump({'art': ART, 'models': [current()] + ms}, open(a.out, 'w'), indent=1, ensure_ascii=False)
    for m in ms:
        bad = [f"{c['pair']} {c['ratio']}" for c in m['checks'] if not c['ok']]
        print(f"{m['id']:10} bands {m['bands']} card {m['colors']['surface']} dark {m['colors']['surfaceDark']}  fails: {bad or 'none'}")


if __name__ == '__main__':
    main()
