"""Look-dev · GrainBook · Bia (15) cansada, sentada na carteira, sala de aula.

Página cheia 1080x1920 (formato do vídeo). Pintada de trás pra frente com a biblioteca GrainBook
(claude-drawing-skill, importada de .claude/skills, sem cópia): parede de duas cores com a barra pintada,
lousa, janela com árvore, relógio, chão; a carteira; a Bia (figura adolescente montada com as primitivas
da lib, não com child(), que é uma criança pequena).

python3 grainbook_bia_cansada.py out.jpg [--stages DIR]
"""
import os, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '.claude', 'skills', 'claude-drawing', 'lib'))
import numpy as np
from grainbook import GrainBook

W, H = 1080, 1920
CORAL = '#f2694f'          # camiseta da Bia (não existe "coral" na paleta GrainBook)
CORAL_SH = '#c9483a'
JEANS = '#2f55a4'
JEANS_SH = '#1d356e'
METAL = '#3d3c44'      # estrutura da carteira e pés da cadeira (cinza-grafite)
CHAIR = 'wood'

# --- geometria principal (px)
FLOOR = 1500               # onde a parede encontra o chão
BARRA = 1080               # topo da barra pintada da parede
HX, HY, HR = 540, 905, 90  # cabeça da Bia
SH_Y = 1040                # linha dos ombros
DESK_BACK, DESK_FRONT = 1235, 1335


def tired_eye(g, cx, cy, w, seed=0):
    """olho cansado olhando pra baixo: pálpebra pesada que cobre 2/3 do olho e desce para os cantos,
    só a borda de baixo da íris aparece; vinco e olheira bem leves"""
    k = g.k
    a = np.linspace(0, 1, 14)
    lid = np.stack([cx - 0.55 * w + 1.1 * w * a, cy + 0.02 * w - 0.13 * w * np.sin(np.pi * a)], 1)
    # íris: só a faixa abaixo da pálpebra, encostada na borda de baixo (olhar para baixo)
    below = g.poly(np.vstack([lid, [(cx + 0.6 * w, cy + 0.5 * w), (cx - 0.6 * w, cy + 0.5 * w)]]))
    g.fill(g.ellipse(cx, cy + 0.12 * w, 0.27 * w, 0.24 * w), 'coffee', angle=90, streak=0.1, dry=0, edge=0.3,
           soft=0.4, mottle=0, clip=below, seed=seed)
    g.crayon(lid, max(2.6 * k, 0.1 * w), 'ink', taper=(0.25, 0.25), wobble=0.3, seed=seed + 2)
    crease = np.stack([cx - 0.4 * w + 0.8 * w * a, cy - 0.2 * w - 0.1 * w * np.sin(np.pi * a)], 1)
    g.crayon(crease, max(1.4 * k, 0.04 * w), 'skin_shade', taper=(0.4, 0.4), alpha=0.8, wobble=0.3, seed=seed + 3)
    under = np.stack([cx - 0.32 * w + 0.64 * w * a, cy + 0.42 * w + 0.07 * w * np.sin(np.pi * a)], 1)
    g.crayon(under, max(1.6 * k, 0.06 * w), 'shadow', taper=(0.4, 0.4), alpha=0.5, wobble=0.3, seed=seed + 4)


def scene(g, stage):
    k = g.k
    r = np.random.default_rng(3)
    wx0, wy0, wx1, wy1 = 745, 250, 1045, 900          # vão da janela
    win = g.rect(wx0, wy0, wx1, wy1)
    # ------------------------------------------------------------ janela primeiro: céu e árvore (a parede recorta)
    g.bands(win, ['cobalt', 'cobalt_bright', 'sky_pale'], [wy0 + 200, wy0 + 420], angle=-5, streak=0.28)
    g.round_tree(wx0 + 175, wy1 + 60, 560, 380, crown='green', light='moss', trunk='brown', seed=5)
    g.fill(win & g.rect(wx0, wy1 - 70, wx1, wy1), 'moss', angle=0, streak=0.3)
    stage('janela')
    # ------------------------------------------------------------ parede: creme em cima, barra azul-petróleo embaixo
    wall = g.rect(0, 0, W, FLOOR + 10) - win
    g.fill(wall, 'cream_dark', angle=-4, streak=0.1, dry=0.2, mottle=0.1, hi='#f3e2c0')
    xs, ys = g.wavy(-20, W + 20, BARRA, 3 * k, 700 * k, seed=4)
    g.fill(g.below(xs, ys) & g.rect(0, 0, W, FLOOR + 10), 'teal', angle=-4, streak=0.25, dry=0.25, mottle=0.15)
    g.fill(g.rect(0, BARRA - 10, W, BARRA + 8), 'dusty_dark', angle=0, streak=0.3, dry=0.2, edge=0.8)   # filete
    # moldura branca da janela, por cima de tudo
    frame = g.rect(wx0 - 22, wy0 - 22, wx1 + 22, wy1 + 22) - win
    g.fill(frame, 'white', angle=90, streak=0.2, dry=0.1, edge=0.6)
    g.fill(g.rect((wx0 + wx1) / 2 - 9, wy0, (wx0 + wx1) / 2 + 9, wy1), 'white', angle=90, dry=0.1, edge=0.6)
    g.fill(g.rect(wx0, wy0 + 0.45 * (wy1 - wy0) - 9, wx1, wy0 + 0.45 * (wy1 - wy0) + 9), 'white', angle=0, dry=0.1,
           edge=0.6)
    g.fill(g.rect(wx0 - 34, wy1 + 14, wx1 + 34, wy1 + 34), 'white', angle=0, dry=0.1, edge=0.6)      # peitoril
    # sol entrando: faixa clara na parede, à esquerda da janela
    stage('parede')
    # ------------------------------------------------------------ lousa verde com moldura de madeira
    bx0, by0, bx1, by1 = 40, 300, 660, 830
    g.fill(g.rect(bx0 - 18, by0 - 18, bx1 + 18, by1 + 18), 'wood', angle=0, streak=0.35, dry=0.15, edge=0.7)
    g.fill(g.rect(bx0, by0, bx1, by1), 'pine_mid', angle=-8, streak=0.25, dry=0.2, mottle=0.12, edge=0.6)
    g.scumble(g.rect(bx0 + 30, by0 + 40, bx1 - 60, by0 + 230), 'sage', angle=-8, cover=0.2)   # giz mal apagado
    # escrita: "palavras" curtas de giz em linhas
    for i in range(5):
        y = by0 + 300 + i * 52
        x = bx0 + 50 + r.uniform(0, 30)
        xend = bx0 + r.uniform(380, 560)
        while x < xend:
            L = r.uniform(30, 95)
            pts = [(x + u * L, y + 1.5 * np.sin(u * 5 + x)) for u in np.linspace(0, 1, 5)]
            g.crayon(pts, 4.2 * k, 'cream', pressure=0.55, taper=(0.15, 0.25), wobble=0.5, alpha=0.8,
                     seed=int(x) + i)
            x += L + r.uniform(16, 28)
    g.fill(g.rect(bx0 - 10, by1 + 14, bx1 + 10, by1 + 34), 'wood_dark', angle=0, dry=0.1, edge=0.6)   # calha do giz
    stage('lousa')
    # ------------------------------------------------------------ relógio acima da lousa
    cx, cy, cr = 560, 175, 58
    g.fill(g.ellipse(cx, cy, cr + 8), 'ink', dry=0, edge=0.5, soft=0.6, streak=0.1)
    g.fill(g.ellipse(cx, cy, cr), 'white', dry=0, edge=0.4, soft=0.5, streak=0.1)
    for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
        g.dots([(cx + np.cos(a) * cr * 0.8, cy + np.sin(a) * cr * 0.8)], 2.6 * k, 'ink')
    g.crayon([(cx, cy), (cx + cr * 0.45, cy + cr * 0.18)], 5 * k, 'ink', taper=(0, 0.3))
    g.crayon([(cx, cy), (cx - cr * 0.1, cy - cr * 0.68)], 3.6 * k, 'ink', taper=(0, 0.3))
    stage('relogio')
    # ------------------------------------------------------------ chão
    xs, ys = g.wavy(-20, W + 20, FLOOR, 2 * k, 900 * k, seed=6)
    floor = g.below(xs, ys)
    g.fill(floor, 'apricot', angle=-2, streak=0.3, dry=0.25, mottle=0.12, lo='#e99a62')
    g.scumble(floor, 'orange_light', angle=-2, cover=0.3)
    g.fill(g.rect(0, FLOOR - 6, W, FLOOR + 22), 'dusty_dark', angle=0, dry=0.1, edge=0.6, lo='#24506a')  # rodapé
    stage('chao')
    # ------------------------------------------------------------ cadeira atrás dela (madeira + pés de metal)
    SEAT = 1495
    g.fill(g.poly([(HX - 175, DESK_BACK - 70), (HX + 175, DESK_BACK - 70), (HX + 168, DESK_BACK + 10),
                   (HX - 168, DESK_BACK + 10)], smooth=True), CHAIR, angle=0, streak=0.35, dry=0.15)  # encosto
    for s in (-1, 1):
        g.limb([(HX + s * 160, DESK_BACK + 10), (HX + s * 165, 1820)], 16 * k, 15 * k, METAL)
    stage('cadeira')
    # ------------------------------------------------------------ a Bia: cabelo de trás, pescoço, tronco, braços
    g.hair(HX, HY, HR, 'bob', 'brown', turn=0.0, layer='back', length=1.95, strands=False)
    g.fill(g.tube([(HX, HY + 60), (HX, SH_Y + 10)], 64 * k), 'skin', angle=90, dry=0, edge=0.5, lo='#eeb594')
    g.shadow(g.ellipse(HX, HY + 108, 44, 22), 'skin_shade', depth=0.7)
    torso = g.poly([(HX - 40, SH_Y - 12), (HX - 112, SH_Y + 14), (HX - 148, SH_Y + 70), (HX - 156, DESK_BACK + 40),
                    (HX + 156, DESK_BACK + 40), (HX + 148, SH_Y + 70), (HX + 112, SH_Y + 14), (HX + 40, SH_Y - 12)],
                   smooth=True)
    g.fill(torso, CORAL, angle=88, streak=0.32, dry=0.2, dry_px=14 * k, mottle=0.12)
    # luz da janela (direita): sombra lisa do lado esquerdo, luz seca do lado direito
    g.shadow(torso & g.blob(HX - 170, SH_Y + 130, 95, 200, rough=0.12), 'shadow', depth=0.45)
    g.fill(g.poly([(HX - 42, SH_Y - 12), (HX, SH_Y + 26), (HX + 42, SH_Y - 12)], smooth=True), 'skin',
           dry=0, edge=0.5)                                                       # decote
    g.crayon([(HX - 46, SH_Y - 10), (HX, SH_Y + 30), (HX + 46, SH_Y - 10)], 4 * k, CORAL_SH, taper=(0.2, 0.2),
             wobble=0.4)
    # braços: mangas curtas arredondadas que caem dos ombros
    for s in (-1, 1):
        sh = (HX + s * 150, SH_Y + 80)
        el = (HX + s * 200, DESK_BACK + 50)
        g.limb([sh, (HX + s * 176, SH_Y + 140), el], 54 * k, 50 * k, 'skin')
        sleeve = g.poly([(HX + s * 100, SH_Y + 16), (HX + s * 135, SH_Y + 18), (HX + s * 168, SH_Y + 55),
                         (HX + s * 184, SH_Y + 104), (HX + s * 122, SH_Y + 112), (HX + s * 96, SH_Y + 50)],
                        smooth=True)
        g.fill(sleeve, CORAL, angle=95, streak=0.32, dry=0.12)
        g.crayon([(HX + s * 128, SH_Y + 105), (HX + s * 172, SH_Y + 95)], 3 * k, CORAL_SH, alpha=0.7,
                 taper=(0.3, 0.3))
    stage('bia_corpo')
    # assento de madeira: a borda da frente passa ATRÁS dos joelhos (é o que mostra que ela está sentada)
    g.fill(g.poly([(HX - 200, SEAT - 50), (HX + 200, SEAT - 50), (HX + 212, SEAT - 14), (HX - 212, SEAT - 14)],
                  smooth=True), CHAIR, angle=0, streak=0.35, dry=0.12)
    g.fill(g.rect(HX - 212, SEAT - 14, HX + 212, SEAT + 2), 'wood_dark', angle=0, dry=0.08, edge=0.6)
    # pernas dobradas: coxas curtas vindo em direção a quem vê, joelhos à frente da borda do assento,
    # canelas convergindo e tornozelos cruzados (pose largada de cansaço; a assimetria vende o "sentada")
    knees = {-1: (HX - 70, SEAT - 34), 1: (HX + 70, SEAT - 30)}
    ankles = {-1: (HX + 30, 1772), 1: (HX - 26, 1796)}       # cruzam: o pé esquerdo vai pra direita e vice-versa
    for s in (1, -1):                                        # perna de trás primeiro
        kx, ky = knees[s]
        g.fill(g.blob(kx - s * 6, ky - 36, 64, 58, rough=0.04), JEANS, angle=90, streak=0.3, dry=0.1)  # coxa
        g.limb([(kx, ky + 6), (kx + (ankles[s][0] - kx) * 0.45, 1640), ankles[s]], 60 * k, 46 * k,
               JEANS if s == -1 else '#2a4c93')
        g.fill(g.ellipse(kx, ky - 4, 60, 38), JEANS, angle=0, streak=0.3, dry=0.05, edge=0.8)    # topo do joelho
        g.scumble(g.ellipse(kx - 8, ky - 16, 30, 14), '#7196d8', angle=0, cover=0.45)            # luz na rótula
        g.shadow(g.blob(kx + 2, ky + 40, 46, 14, rough=0.06), JEANS_SH, depth=0.2, edge=2.0)    # sombra suave
        ax, ay = ankles[s]
        fx = ax - s * 26                                     # pés passam um pelo outro
        g.fill(g.blob(fx, ay + 20, 56, 26, rough=0.05), 'white', angle=0, dry=0, edge=0.6)
        g.fill(g.rect(fx - 56, ay + 28, fx + 56, ay + 44), 'tomato', angle=0, dry=0.05, edge=0.5)
    # ------------------------------------------------------------ a carteira (tampo bege, estrutura cinza-grafite)
    top = g.poly([(250, DESK_BACK), (830, DESK_BACK), (885, DESK_FRONT), (195, DESK_FRONT)])
    g.fill(top, 'cream_dark', angle=0, streak=0.3, dry=0.15, mottle=0.15, lo='#d8bf96')
    g.fill(g.poly([(195, DESK_FRONT), (885, DESK_FRONT), (885, DESK_FRONT + 22), (195, DESK_FRONT + 22)]), 'kraft',
           angle=0, dry=0.1, edge=0.6)
    g.fill(g.rect(235, DESK_FRONT + 22, 845, DESK_FRONT + 95), '#55545d', angle=0, streak=0.3, dry=0.15)
    for x in (250, 830):
        g.limb([(x, DESK_FRONT + 20), (x + (x - 540) * 0.06, 1830)], 20 * k, 18 * k, METAL)
    g.shadow(g.rect(HX - 150, DESK_FRONT + 95, HX + 150, DESK_FRONT + 112), 'shadow_blue', depth=0.6)
    g.limb([(250, 1700), (830, 1700)], 14 * k, 14 * k, METAL)
    g.shadow(g.blob(HX, 1845, 280, 26, rough=0.1), 'shadow', depth=0.7)
    # caderno aberto e lápis
    nb = g.poly([(330, DESK_BACK + 22), (750, DESK_BACK + 22), (770, DESK_FRONT - 12), (310, DESK_FRONT - 12)])
    g.fill(nb, 'white', angle=0, streak=0.15, dry=0.05, edge=0.5)
    g.crayon([(540, DESK_BACK + 22), (540, DESK_FRONT - 12)], 3 * k, 'cream_dark', taper=(0, 0))
    g.brush([(770, DESK_FRONT - 30), (860, DESK_FRONT - 60)], 12 * k, 'mustard', taper=(0.0, 0.0))
    stage('carteira')
    # ------------------------------------------------------------ antebraços cruzados, mãos visíveis
    fa1 = [(HX - 200, DESK_BACK + 50), (HX - 70, DESK_BACK + 62), (HX + 85, DESK_BACK + 56)]   # de baixo
    fa2 = [(HX + 200, DESK_BACK + 50), (HX + 70, DESK_BACK + 80), (HX - 80, DESK_BACK + 84)]   # de cima
    g.shadow(g.tube([(p[0], p[1] + 18) for p in fa2], 60 * k, 50 * k), 'shadow', depth=0.5)
    g.limb(fa1, 52 * k, 44 * k, 'skin')
    g.fill(g.blob(HX + 100, DESK_BACK + 52, 32, 22, rough=0.06), 'skin', dry=0, edge=0.6)      # mão de baixo
    g.limb(fa2, 54 * k, 46 * k, 'skin', lo='#f0b898')
    g.crayon([p for p in [(HX + 190, DESK_BACK + 82), (HX + 70, DESK_BACK + 106), (HX - 70, DESK_BACK + 108)]],
             2.6 * k, 'skin_shade', alpha=0.8, taper=(0.3, 0.3))                                 # borda de baixo
    g.fill(g.blob(HX - 96, DESK_BACK + 82, 34, 24, rough=0.06), 'skin', dry=0, edge=0.6)       # mão de cima
    for j in range(3):                                                                         # dedos
        y = DESK_BACK + 72 + j * 9
        g.crayon([(HX - 124, y), (HX - 100, y + 3)], 2.4 * k, 'skin_shade', alpha=0.9, taper=(0.3, 0.3))
    stage('bracos')
    # ------------------------------------------------------------ cabeça: rosto cansado, um pouco inclinada pra baixo
    F = g.face(HX, HY, HR, turn=0.0, eyes=None, cheeks=False, mouth=None, nose=None, brows=False, ears=True,
               seed=8)
    DY = 14                                   # traços descem: lê como cabeça inclinada pra frente
    for s, sd in ((-1, 80), (1, 90)):
        tired_eye(g, HX + s * 34 * k, HY + 12 + DY, 32 * k, seed=sd)
        # sobrancelha cansada: ponta de dentro levemente erguida
        bx = HX + s * 36 * k
        g.crayon([(bx - s * 20, HY - 18 + DY - 4), (bx, HY - 22 + DY), (bx + s * 20, HY - 16 + DY)], 3.2 * k,
                 'brown', taper=(0.2, 0.35), wobble=0.3, seed=sd + 7)
    g.nose(HX, HY + 38 + DY, 0.1 * HR, 'button', colour='skin_shade')
    g.cheek(HX - 50, HY + 46 + DY, 13, alpha=0.4)
    g.cheek(HX + 50, HY + 46 + DY, 13, alpha=0.4)
    g.crayon([(HX - 12, HY + 60 + DY), (HX, HY + 58 + DY), (HX + 12, HY + 61 + DY)], 3.0 * k, 'brick',
             taper=(0.3, 0.3), wobble=0.2)
    g.hair(HX, HY, HR, 'bob', 'brown', turn=0.0, layer='front', length=1.95, strands=False)
    for i in range(6):                                    # fios lisos, dentro da massa do cabelo
        s = -1 if i % 2 else 1
        x0 = HX + s * (70 + 6 * (i // 2))
        g.crayon([(x0, HY - 40), (x0 + s * 22, HY + 40), (x0 + s * 26, HY + 140)], 2.0 * k, 'coffee',
                 taper=(0.3, 0.5), alpha=0.5, wobble=0.4, seed=200 + i)
    g.scumble(g.ellipse(HX + 40, HY - 72, 38, 18), 'brown_light', angle=-20, cover=0.4)   # brilho (lado da janela)
    stage('bia_rosto')


def main():
    out = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else 'grainbook_bia_cansada.jpg'
    stages = sys.argv[sys.argv.index('--stages') + 1] if '--stages' in sys.argv else None
    T0 = time.time()
    g = GrainBook(W, H, seed=15, keep_stages=bool(stages), stages_dir=stages)
    g.finish()
    g.paper()
    g.stage('papel')
    scene(g, g.stage)
    g.save(out, stages_dir=stages)
    print('saved', out, f'{time.time() - T0:.1f}s')


if __name__ == '__main__':
    main()
