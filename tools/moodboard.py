"""moodboard.py: one self-contained HTML mood board comparing palette models on real kit renders.

    python3 tools/moodboard.py projects/01-metapsi-bia/moodboard

Reads <dir>/palettes.json (tools/palette.py) and <dir>/snaps/<screen>/<theme>/<screen>.png (tools/snap.mjs), and
the art (art/rig/base_bright.jpg). Writes <dir>/index.html: the art's own paints, then one column per model with
its screens, the colours really on each screen (pixel clusters), its tokens as editable swatches, its contrast
checks and its CSS. Swatches follow the color-picker pattern (uxpatterns.dev): the hex is always shown as text,
a native colour input plus a hex field (checked on blur, aria-invalid), a live region for the value; editing a
token recomputes that model's contrast table and CSS.
"""
import base64, io, json, sys
from pathlib import Path
from PIL import Image

D = Path(sys.argv[1]); P = json.load(open(D / 'palettes.json'))
SCREENS = [('s02-scale', 'Escala e artigo'), ('s05-quarter', 'Um quarto'), ('s07-cautions', 'Cuidados')]
THEME = {'kraft': 'grainbook-warm'}
ART = Path('projects/01-metapsi-bia/art/rig/base_bright.jpg')


def b64(im, q=80):
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=q); return 'data:image/jpeg;base64,' + base64.b64encode(buf.getvalue()).decode()


def clusters(im, n=8, min_share=0.012):
    """the main colours really on a frame: median-cut to n, merged, with their share of the pixels"""
    q = im.convert('RGB').resize((270, 480)).quantize(n, method=Image.Quantize.MEDIANCUT)
    pal, counts = q.getpalette(), sorted(q.getcolors(), reverse=True)
    tot = sum(c for c, _ in counts)
    return [('#%02x%02x%02x' % tuple(pal[i * 3:i * 3 + 3]), round(c / tot, 3)) for c, i in counts if c / tot >= min_share]


art = Image.open(ART)
art_cols = clusters(art, 12, 0.01)
models = []
for m in P['models']:
    th = THEME.get(m['id'], 'mb-' + m['id'])
    shots = []
    for sid, label in SCREENS:
        im = Image.open(D / 'snaps' / sid / th / f'{sid}.png')
        shots.append({'id': sid, 'label': label, 'img': b64(im.convert('RGB').resize((360, 640))), 'cols': clusters(im)})
    models.append(dict(m, shots=shots))
data = {'art': {'img': b64(art.convert('RGB').resize((540, 960)), 75), 'cols': art_cols, 'paints': P['art']}, 'models': models}

ROLES = [('bands', 'fundo: faixas topo / meio / base'), ('surface', 'cartão (leitura)'), ('surfaceDark', 'cartão de destaque'),
         ('accent2', 'números e "o resto"'), ('positive', 'afetos positivos'), ('negative', 'afetos negativos, valores'),
         ('highlight', 'marca-texto, ¼'), ('muted', 'texto secundário'), ('neutral', 'partes inativas')]

HTML = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mood board de cor · vídeo 01</title>
<style>
:root{--ink:#241812;--paper:#f7f3ec;--line:#d9d0c3}
*{box-sizing:border-box}body{margin:0;font:15px/1.45 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--ink);background:var(--paper)}
header{padding:28px 28px 8px}h1{font-size:26px;margin:0 0 6px}h2{font-size:19px;margin:0 0 4px}h3{font-size:14px;margin:14px 0 6px;text-transform:uppercase;letter-spacing:.04em;color:#6b5a4a}
p{margin:4px 0 10px;max-width:70ch}.note{color:#6b5a4a}
.art{display:flex;gap:24px;padding:12px 28px 24px;align-items:flex-start;flex-wrap:wrap}.art img{width:220px;border-radius:10px}
.chips{display:flex;flex-wrap:wrap;gap:6px}.chip{display:flex;align-items:center;gap:6px;font:12px ui-monospace,monospace;background:#fff;border:1px solid var(--line);border-radius:8px;padding:3px 7px 3px 3px}
.chip i{width:22px;height:22px;border-radius:5px;display:block;border:1px solid rgba(0,0,0,.12)}
.board{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:18px;padding:8px 28px 40px}
.model{background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px}
.shots{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.shots figure{margin:0}.shots img{width:100%;border-radius:6px;display:block}
.shots figcaption{font-size:11px;color:#6b5a4a;margin:3px 0}.shots .chips{gap:3px}.shots .chip{padding:1px 4px 1px 1px;font-size:10px}.shots .chip i{width:12px;height:12px}
.sw{display:grid;grid-template-columns:44px 1fr;gap:8px;align-items:center;padding:6px 0;border-top:1px solid #eee}
.sw .big{width:44px;height:44px;border-radius:8px;border:1px solid rgba(0,0,0,.15)}
.sw label{font-weight:600;font-size:13px;display:block}.sw .ctl{display:flex;gap:6px;align-items:center;margin-top:3px}
.sw input[type=color]{width:34px;height:28px;padding:0;border:1px solid var(--line);border-radius:6px;background:none}
.sw input[type=text]{width:88px;font:13px ui-monospace,monospace;padding:4px 6px;border:1px solid var(--line);border-radius:6px}
.sw input[aria-invalid=true]{border-color:#c0261a;outline:2px solid #f3c2bd}.err{color:#c0261a;font-size:12px}
.bands .sw:first-child{border-top:0}
:focus-visible{outline:3px solid #1767c4;outline-offset:2px}
table{width:100%;border-collapse:collapse;font-size:12.5px}td{padding:3px 4px;border-top:1px solid #eee}td.r{text-align:right;font-variant-numeric:tabular-nums}
.ok{color:#1d6b35;font-weight:700}.no{color:#c0261a;font-weight:700}
pre{background:#f4efe6;border-radius:8px;padding:10px;font-size:11.5px;overflow:auto;max-height:220px}
button{font:inherit;font-size:13px;padding:5px 10px;border-radius:7px;border:1px solid var(--line);background:#fff;cursor:pointer}
details summary{cursor:pointer;font-weight:600;margin-top:10px}
</style></head><body>
<header><h1>Mood board de cor · vídeo 01</h1>
<p>Quatro modelos de paleta tirados das tintas da própria ilustração, mais o kraft atual para comparar. Cada coluna mostra
três telas reais renderizadas pelo kit, as cores que aparecem de fato em cada tela (pixels agrupados) e os tokens do
modelo, editáveis: mude uma cor e a tabela de contraste e o CSS daquele modelo se recalculam.</p>
<p class="note">Método: escala de 11 tons por cor-base, com saturação reduzida nos tons claros (skill <i>color-palette</i>);
papéis, psicologia da cor, contraste WCAG e CSS (skill <i>color-palette-generator</i>); amostras com hex visível,
teclado e validação no blur (padrão <i>color-picker</i>). Vermelho, azul e amarelo são semânticos e ficam iguais.</p></header>
<section class="art" aria-label="A arte de referência"><img alt="Sala de aula com a Bia, arte de referência" id="artimg">
<div><h2>As tintas da arte</h2><p class="note">Cores que mais aparecem na ilustração (parcela dos pixels):</p><div class="chips" id="artcols"></div>
<h3>Tintas usadas como base</h3><div class="chips" id="paints"></div></div></section>
<main class="board" id="board"></main>
<script>
const DATA = __DATA__, ROLES = __ROLES__;
const PAINT_NAMES = {floor:'piso', sky:'céu da janela', board:'quadro-negro', shirt:'camisa da Bia', dado:'rodapé azul-petróleo', sun:'sol'};
const lum = (h) => { const c = [1,3,5].map(i => parseInt(h.slice(i,i+2),16)/255).map(x => x <= .03928 ? x/12.92 : ((x+.055)/1.055)**2.4); return .2126*c[0]+.7152*c[1]+.0722*c[2]; };
const ratio = (a,b) => { const A = lum(a), B = lum(b); return (Math.max(A,B)+.05)/(Math.min(A,B)+.05); };
const HEX = /^#[0-9a-fA-F]{6}$/;
const chip = (hex, txt) => `<span class="chip"><i style="background:${hex}"></i>${hex}${txt ? ' · ' + txt : ''}</span>`;
document.getElementById('artimg').src = DATA.art.img;
document.getElementById('artcols').innerHTML = DATA.art.cols.map(([h,s]) => chip(h, Math.round(s*100)+'%')).join('');
document.getElementById('paints').innerHTML = Object.entries(DATA.art.paints).map(([k,h]) => chip(h, PAINT_NAMES[k]||k)).join('');
const INK = '#241812', LIGHT = '#fffaf0';
function checks(c, b) {
  return [['texto no fundo (topo)', INK, b[0], 4.5], ['texto no fundo (meio)', INK, b[1], 4.5], ['legenda no fundo (base)', INK, b[2], 4.5],
    ['texto no cartão', INK, c.surface, 4.5], ['meta no cartão', c.muted, c.surface, 4.5], ['creme no cartão de destaque', LIGHT, c.surfaceDark, 4.5],
    ['creme no número', LIGHT, c.accent2, 4.5], ['branco no vermelho', LIGHT, c.negative, 4.5], ['branco no azul', LIGHT, c.positive, 4.5],
    ['texto no amarelo', INK, c.highlight, 4.5], ['cartão sobre o fundo (forma)', c.surface, b[1], 1.3], ['destaque sobre o fundo (forma, UI)', c.surfaceDark, b[1], 3]];
}
function css(m) {
  const c = m.colors, b = m.bands;
  return `/* ${m.name} */\n:root {\n  --page-top: ${b[0]};\n  --page: ${b[1]};\n  --page-low: ${b[2]};\n` +
    ['surface','surfaceDark','accent2','positive','negative','highlight','muted','neutral','shadow'].map(k => `  --${k.replace(/[A-Z]/g, x => '-' + x.toLowerCase())}: ${c[k]};`).join('\n') + `\n  --ink: ${INK};\n}`;
}
function render(m, el) {
  const rows = checks(m.colors, m.bands).map(([p, fg, bg, need]) => { const r = ratio(fg, bg); return `<tr><td><span class="chip" style="padding:1px 4px"><i style="background:${bg}"></i></span></td><td>${p}</td><td class="r">${r.toFixed(2)}:1</td><td class="${r >= need ? 'ok' : 'no'}">${r >= need ? 'passa' : 'falha'} <span class="note">(${need})</span></td></tr>`; }).join('');
  el.querySelector('tbody').innerHTML = rows;
  el.querySelector('pre').textContent = css(m);
}
function swatch(m, key, label, idx) {
  const val = idx == null ? m.colors[key] : m.bands[idx], id = `${m.id}-${key}${idx ?? ''}`;
  return `<div class="sw" data-key="${key}" ${idx != null ? `data-idx="${idx}"` : ''}><div class="big" style="background:${val}" aria-hidden="true"></div><div>
    <label for="${id}-t">${label}</label><div class="ctl">
    <input type="color" id="${id}-c" value="${val}" aria-label="${label}: seletor de cor">
    <input type="text" id="${id}-t" value="${val}" inputmode="text" maxlength="7" spellcheck="false" aria-describedby="${id}-e">
    <output id="${id}-o" aria-live="polite" class="note">${val}</output></div><div class="err" id="${id}-e"></div></div></div>`;
}
const board = document.getElementById('board');
for (const m of DATA.models) {
  const el = document.createElement('article'); el.className = 'model'; el.setAttribute('aria-labelledby', 'h-' + m.id);
  const base = m.base ? `<p class="note">Base: ${chip(m.base, PAINT_NAMES[m.base_paint])} · par: ${chip(m.partner, PAINT_NAMES[m.partner_paint])}</p>` : '';
  el.innerHTML = `<h2 id="h-${m.id}">${m.name}</h2><p>${m.why}</p>${base}
    <div class="shots">${m.shots.map(s => `<figure><img src="${s.img}" alt="${s.label}, paleta ${m.name}"><figcaption>${s.label}</figcaption>
      <div class="chips" aria-label="cores na tela">${s.cols.map(([h,p]) => chip(h, Math.round(p*100)+'%')).join('')}</div></figure>`).join('')}</div>
    <h3>Tokens (edite para testar)</h3>
    <div class="bands">${[0,1,2].map(i => swatch(m, 'bands', ['fundo topo','fundo meio','fundo base'][i], i)).join('')}</div>
    ${ROLES.slice(1).map(([k, l]) => swatch(m, k, l)).join('')}
    <h3>Contraste (WCAG)</h3><table><tbody></tbody></table>
    <details><summary>CSS do modelo</summary><pre></pre><button type="button">Copiar CSS</button></details>`;
  board.appendChild(el);
  render(m, el);
  el.querySelectorAll('.sw').forEach((sw) => {
    const key = sw.dataset.key, idx = sw.dataset.idx, [c, t] = sw.querySelectorAll('input'), o = sw.querySelector('output'), e = sw.querySelector('.err'), big = sw.querySelector('.big');
    const set = (v) => { if (idx != null) m.bands[+idx] = v; else m.colors[key] = v; if (key === 'negative') m.colors.accent = v;
      big.style.background = v; c.value = v; t.value = v; o.textContent = v; t.setAttribute('aria-invalid', 'false'); e.textContent = ''; render(m, el); };
    c.addEventListener('input', () => set(c.value));
    t.addEventListener('blur', () => { const v = t.value.trim().startsWith('#') ? t.value.trim() : '#' + t.value.trim();
      if (HEX.test(v)) set(v.toLowerCase()); else { t.setAttribute('aria-invalid', 'true'); e.textContent = 'Use #rrggbb, 6 dígitos.'; } });
    t.addEventListener('keydown', (ev) => { if (ev.key === 'Enter') t.blur(); });
  });
  el.querySelector('button').addEventListener('click', async (ev) => { try { await navigator.clipboard.writeText(el.querySelector('pre').textContent); ev.target.textContent = 'Copiado'; } catch (err) { ev.target.textContent = 'Selecione e copie'; } });
}
</script></body></html>"""
out = HTML.replace('__DATA__', json.dumps(data, ensure_ascii=False)).replace('__ROLES__', json.dumps(ROLES, ensure_ascii=False))
(D / 'index.html').write_text(out)
print(f"{D / 'index.html'}: {len(out) // 1024} KB, {len(models)} models")
