"""Look-dev · BlueBook · Bia (15, fictional) tired, seated at her school desk in a classroom.

Same composition and geometry as grainbook_bia_tired.py, so the two styles compare fairly. Painted in the
BlueBook order (claude-drawing-skill, imported from .claude/skills): blue blocks -> ink line -> dark
scribbles and hatching -> coral / skin / mustard accents -> chalk whites -> print.

Palette note: BlueBook holds to three blues + ink + paper white + a touch of coral, pink and mustard.
Bia's brown hair is a fourth hue; it uses the palette's own 'freckle' brown, kept to the hair only.

python3 bluebook_bia_tired.py out.jpg [--mood low|bright] [--stages DIR]
"""
import os, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, '.claude', 'skills', 'claude-drawing', 'lib'))
import numpy as np
from bluebook import BlueBook, INK
from core import smoothstep

W, H = 1080, 1920
HAIR = '#8a5a44'          # 'freckle' brown, a touch lighter so ink strands read on it
JEANS = 'cobalt'
# --- main geometry (px), shared with the GrainBook look-dev
FLOOR, WAINSCOT = 1500, 1080
HX, HY, HR = 540, 905, 90
SH_Y = 1040
DESK_BACK, DESK_FRONT = 1235, 1335
SEAT = 1495
WIN = (745, 250, 1045, 900)
BOARD = (40, 300, 660, 830)
CLOCK = (560, 175, 58)
# mood palettes: 'low' is the subdued look of the problem scenes; 'bright' is the same room when things improve
MOODS = {
    'low':    dict(wall='powder', wainscot='cornflower', sky='mist', tree='#a3c1e2', board='teal', sun=None, tree_dark='deep'),
    'bright': dict(wall='butter', wainscot='blue', sky='cornflower', tree='#6fbf7a', board='cobalt', sun='mustard', tree_dark='#2f7a4a'),
}
M = MOODS['low']
KNEES = {-1: (HX - 70, SEAT - 34), 1: (HX + 70, SEAT - 30)}
ANKLES = {-1: (HX + 30, 1772), 1: (HX - 26, 1796)}


class Page:
    def __init__(self, b):
        self.b = b
        self.Y, self.X = np.mgrid[0:H, 0:W].astype(np.float32)
        self.shapes()

    # ============================================================ shapes (float masks)
    def shapes(self):
        b = self.b
        S = self.S = {}
        wx0, wy0, wx1, wy1 = WIN
        S['window'] = b.poly([(wx0, wy0), (wx1, wy0), (wx1, wy1), (wx0, wy1)], smooth=False)
        S['frame'] = np.clip(b.poly([(wx0 - 20, wy0 - 20), (wx1 + 20, wy0 - 20), (wx1 + 20, wy1 + 20),
                                     (wx0 - 20, wy1 + 20)], smooth=False) - S['window'], 0, 1)
        bx0, by0, bx1, by1 = BOARD
        S['board'] = b.poly([(bx0, by0), (bx1, by0), (bx1, by1), (bx0, by1)], smooth=False)
        cx, cy, cr = CLOCK
        S['clock'] = b.ellipse(cx, cy, cr, cr)
        # Bia
        S['head'] = b.ellipse(HX, HY, HR, HR * 1.02)
        t = np.linspace(np.pi, 2 * np.pi, 30)
        cap = [(HX + 1.08 * HR * np.cos(a), HY - 0.05 * HR + 1.12 * HR * np.sin(a)) for a in t]
        bot = HY + 1.4 * HR
        S['hair_back'] = b.poly(cap + [(HX + 1.12 * HR, HY + 0.2 * HR), (HX + 1.1 * HR, bot),
                                       (HX - 1.1 * HR, bot), (HX - 1.12 * HR, HY + 0.2 * HR)])
        fringe_y = HY - 0.42 * HR
        S['fringe'] = b.poly(cap + [(HX + 1.08 * HR, fringe_y + 0.3 * HR), (HX + 0.4 * HR, fringe_y),
                                    (HX - 0.1 * HR, fringe_y - 0.12 * HR), (HX - 0.5 * HR, fringe_y + 0.04 * HR),
                                    (HX - 1.08 * HR, fringe_y + 0.32 * HR)])
        S['locks'] = np.maximum.reduce([b.poly([(HX + s * 1.12 * HR, HY - 0.3 * HR), (HX + s * 0.84 * HR, HY - 0.1 * HR),
                                                (HX + s * 0.9 * HR, bot - 4), (HX + s * 1.12 * HR, bot)]) for s in (-1, 1)])
        # below the ears, back hair shows only at the sides (no 'beard' under the chin)
        sides = ((np.abs(self.X - HX) > 0.62 * HR) | (self.Y < HY + 0.45 * HR)).astype(np.float32)
        S['hair'] = np.maximum.reduce([S['hair_back'] * (1 - S['head']) * sides, S['fringe'], S['locks']])
        S['neck'] = b.band([(HX, HY + 60), (HX, SH_Y + 10)], 58)
        S['torso'] = b.poly([(HX - 40, SH_Y - 12), (HX - 112, SH_Y + 14), (HX - 148, SH_Y + 70), (HX - 156, DESK_BACK + 40),
                             (HX + 156, DESK_BACK + 40), (HX + 148, SH_Y + 70), (HX + 112, SH_Y + 14), (HX + 40, SH_Y - 12)])
        S['sleeves'] = np.maximum.reduce([b.poly([(HX + s * 100, SH_Y + 16), (HX + s * 135, SH_Y + 18), (HX + s * 168, SH_Y + 55),
                                                  (HX + s * 184, SH_Y + 104), (HX + s * 122, SH_Y + 112), (HX + s * 96, SH_Y + 50)])
                                          for s in (-1, 1)])
        S['upper_arms'] = np.maximum.reduce([b.band([(HX + s * 150, SH_Y + 80), (HX + s * 176, SH_Y + 140),
                                                     (HX + s * 200, DESK_BACK + 50)], 50, 46) for s in (-1, 1)])
        S['shirt'] = np.maximum(S['torso'], S['sleeves'])
        S['neckline'] = b.poly([(HX - 42, SH_Y - 12), (HX, SH_Y + 26), (HX + 42, SH_Y - 12)])
        self.fa1 = [(HX - 200, DESK_BACK + 50), (HX - 70, DESK_BACK + 62), (HX + 85, DESK_BACK + 56)]
        self.fa2 = [(HX + 200, DESK_BACK + 50), (HX + 70, DESK_BACK + 80), (HX - 80, DESK_BACK + 84)]
        S['fa1'] = b.band(self.fa1, 50, 42); S['fa2'] = b.band(self.fa2, 52, 44)
        S['hand1'] = b.ellipse(HX + 100, DESK_BACK + 52, 32, 22); S['hand2'] = b.ellipse(HX - 96, DESK_BACK + 82, 34, 24)
        S['forearms'] = np.maximum.reduce([S['fa1'], S['fa2'], S['hand1'], S['hand2']])
        # legs
        legs = []
        for s in (1, -1):
            kx, ky = KNEES[s]; ax, ay = ANKLES[s]
            legs.append(np.maximum.reduce([b.ellipse(kx - s * 6, ky - 36, 64, 58), b.ellipse(kx, ky - 4, 60, 38),
                                           b.band([(kx, ky + 6), (kx + (ax - kx) * 0.45, 1640), (ax, ay)], 58, 44)]))
        S['leg_back'], S['leg_front'] = legs
        S['legs'] = np.maximum(legs[0], legs[1])
        S['shoes'] = np.maximum.reduce([b.ellipse(ANKLES[s][0] - s * 26, ANKLES[s][1] + 22, 56, 26) for s in (-1, 1)])
        # desk and chair
        S['desk_top'] = b.poly([(250, DESK_BACK), (830, DESK_BACK), (885, DESK_FRONT), (195, DESK_FRONT)], smooth=False)
        S['desk_edge'] = b.poly([(195, DESK_FRONT), (885, DESK_FRONT), (885, DESK_FRONT + 22), (195, DESK_FRONT + 22)], smooth=False)
        S['rack'] = b.poly([(235, DESK_FRONT + 22), (845, DESK_FRONT + 22), (845, DESK_FRONT + 95), (235, DESK_FRONT + 95)], smooth=False)
        S['notebook'] = b.poly([(330, DESK_BACK + 22), (750, DESK_BACK + 22), (770, DESK_FRONT - 12), (310, DESK_FRONT - 12)],
                               smooth=False)
        S['backrest'] = b.poly([(HX - 175, DESK_BACK - 70), (HX + 175, DESK_BACK - 70), (HX + 168, DESK_BACK + 10),
                                (HX - 168, DESK_BACK + 10)])
        S['seat'] = b.poly([(HX - 200, SEAT - 50), (HX + 200, SEAT - 50), (HX + 212, SEAT + 2), (HX - 212, SEAT + 2)])
        S['bia'] = np.maximum.reduce([S['head'], S['hair'], S['neck'], S['shirt'], S['upper_arms'], S['forearms'],
                                      S['legs'], S['shoes']])
        S['desk'] = np.maximum.reduce([S['desk_top'], S['desk_edge'], S['rack']])
        S['front'] = np.maximum.reduce([S['bia'], S['desk'], S['backrest'], S['seat']])

    # ============================================================ 1 blue colour blocks
    def blue(self):
        b, S, X, Y = self.b, self.S, self.X, self.Y
        # paper is reserved under every warm accent, so coral, skin and hair sit on white, not on blue
        keep_white = np.maximum.reduce([S['window'], S['frame'], S['clock'], S['head'], S['neck'], S['forearms'],
                                        S['upper_arms'], S['desk_top'], S['desk_edge'], S['shoes'], S['neckline'],
                                        S['shirt'], S['hair']])
        b.block((40, 40, 1040, FLOOR + 6), M['wall'], rough=10, corner=26, avoid=keep_white, halo=3, seed=31)
        lower = (Y > WAINSCOT + 3 * np.sin(X / 70)).astype(np.float32) * (Y < FLOOR) * (X > 46) * (X < 1034)
        b.fill(lower * (1 - keep_white), M['wainscot'], pressure=0.95, angle=-4, loose=3, edge=8, mottle=0.12,
               avoid=keep_white, halo=3, seed=32)
        # the sky and the tree in the window
        wx0, wy0, wx1, wy1 = WIN
        b.fill(S['window'] * (Y < wy0 + 380), M['sky'], pressure=0.9, angle=-10, slip=0, loose=2, edge=5, seed=33)
        tree = np.maximum(b.blob(wx0 + 170, wy0 + 470, 190, 230, 0.18, 41), b.blob(wx0 + 70, wy0 + 560, 120, 150, 0.2, 42))
        if M['sun']:
            b.fill(b.ellipse(wx1 - 80, wy0 + 90, 46), M['sun'], pressure=0.96, angle=0, medium='gouache', seed=37)
        b.fill(tree * S['window'], M['tree'], pressure=0.95, angle=-80, slip=0, loose=3, edge=8, seed=34)
        b.fill(S['window'] * (Y > wy1 - 70) * (1 - tree), 'powder', pressure=0.9, angle=0, slip=0, seed=35)
        # chalkboard
        b.fill(S['board'], M['board'], pressure=0.96, angle=-8, loose=2, edge=6, mottle=0.14, seed=36)
        # Bia's clothes and the furniture
        b.fill(S['legs'], JEANS, pressure=0.95, angle=80, mottle=0.12, avoid=S['shoes'], halo=2, seed=40)
        b.fill(S['leg_back'] * (1 - S['leg_front']), 'deep', pressure=0.8, angle=80, slip=0, seed=41)
        b.fill(S['rack'], 'navy', pressure=0.95, angle=0, slip=0, loose=2, seed=42)
        # floor: paper white with a few pale blue drags
        r = np.random.default_rng(9)
        drags = []
        for _ in range(30):
            x, y = r.uniform(60, 1000), r.uniform(FLOOR + 30, 1880)
            L = r.uniform(60, 200)
            drags.append([(x, y), (x + L, y + r.uniform(-3, 3))])
        b.crayon(drags, 'powder', width=8, pressure=0.6, dry=0.6, seed=43)

    # ============================================================ 2 the ink line
    def ink(self):
        b, S = self.b, self.S
        wx0, wy0, wx1, wy1 = WIN
        b.outline([(wx0 - 20, wy0 - 20), (wx1 + 20, wy0 - 20), (wx1 + 20, wy1 + 20), (wx0 - 20, wy1 + 20)], 4.0,
                  smooth=False, seed=100)
        b.outline([(wx0, wy0), (wx1, wy0), (wx1, wy1), (wx0, wy1)], 3.2, smooth=False, seed=101)
        mx, my = (wx0 + wx1) / 2, wy0 + 0.45 * (wy1 - wy0)
        b.ink([(mx, wy0), (mx, wy1)], 3.4, seed=102); b.ink([(wx0, my), (wx1, my)], 3.4, seed=103)
        b.ink([(wx0 - 34, wy1 + 34), (wx1 + 34, wy1 + 32)], 4.2, seed=104)
        b.ink([(wx0 + 168, wy1), (wx0 + 172, wy0 + 600)], 5, seed=105)                 # tree trunk
        bx0, by0, bx1, by1 = BOARD
        b.outline([(bx0 - 16, by0 - 16), (bx1 + 16, by0 - 16), (bx1 + 16, by1 + 16), (bx0 - 16, by1 + 16)], 4.6,
                  smooth=False, seed=106)
        b.ink([(bx0 - 6, by1 + 30), (bx1 + 6, by1 + 30)], 5, seed=107)                 # chalk tray
        cx, cy, cr = CLOCK
        t = np.linspace(0, 2 * np.pi, 50)
        b.ink(np.stack([cx + cr * np.cos(t), cy + cr * np.sin(t)], 1), 4.6, seed=108)
        b.ink([(cx, cy), (cx + cr * 0.45, cy + cr * 0.18)], 4.2, seed=109)
        b.ink([(cx, cy), (cx - cr * 0.1, cy - cr * 0.68)], 3.2, seed=110)
        b.ink([(46, WAINSCOT), (1034, WAINSCOT + 2)], 3.0, clip=1 - S['front'], seed=111)
        b.ink([(46, FLOOR), (1034, FLOOR - 2)], 4.0, seed=112)
        # chair
        behind = 1 - np.maximum.reduce([S['bia'], S['desk']])
        b.outline([(HX - 175, DESK_BACK - 70), (HX + 175, DESK_BACK - 70), (HX + 168, DESK_BACK + 10),
                   (HX - 168, DESK_BACK + 10)], 3.6, clip=behind, seed=113)
        for s in (-1, 1):
            b.ink([(HX + s * 160, SEAT + 2), (HX + s * 164, 1820)], 5.5, clip=behind, seed=114 + s)
        b.ink([(HX - 212, SEAT + 2), (HX + 212, SEAT)], 4.0, clip=1 - S['legs'], seed=116)
        # desk
        b.outline([(250, DESK_BACK), (830, DESK_BACK), (885, DESK_FRONT), (195, DESK_FRONT)], 4.4, smooth=False, seed=117)
        b.ink([(195, DESK_FRONT + 22), (885, DESK_FRONT + 22)], 4.0, seed=118)
        for x in (250, 830):
            b.ink([(x, DESK_FRONT + 20), (x + (x - 540) * 0.06, 1830)], 7, seed=119 + x)
        b.ink([(250, 1700), (830, 1700)], 5, clip=1 - S['legs'], seed=121)
        b.outline([(330, DESK_BACK + 22), (750, DESK_BACK + 22), (770, DESK_FRONT - 12), (310, DESK_FRONT - 12)], 2.6,
                  smooth=False, seed=122)
        # Bia: head, hair, shirt, arms
        t = np.linspace(-0.15 * np.pi, 1.15 * np.pi, 60)                                 # face contour, under the hair
        b.ink(np.stack([HX + HR * np.cos(t), HY + 1.02 * HR * np.sin(t)], 1), 4.6, clip=1 - S['hair'], seed=130)
        t = np.linspace(np.pi, 2 * np.pi, 30)
        cap = [(HX + 1.08 * HR * np.cos(a), HY - 0.05 * HR + 1.12 * HR * np.sin(a)) for a in t]
        b.outline([(HX - 1.12 * HR, HY + 1.4 * HR), (HX - 1.12 * HR, HY)] + cap + [(HX + 1.12 * HR, HY),
                  (HX + 1.12 * HR, HY + 1.4 * HR)], 4.2, closed=False, seed=131)
        b.ink([(HX - 1.0 * HR, HY - 0.15 * HR), (HX - 0.5 * HR, HY - 0.38 * HR), (HX - 0.1 * HR, HY - 0.56 * HR),
               (HX + 0.4 * HR, HY - 0.42 * HR), (HX + 1.0 * HR, HY - 0.12 * HR)], 3.6, seed=132)    # fringe edge
        b.outline([(HX - 40, SH_Y - 12), (HX - 112, SH_Y + 14), (HX - 148, SH_Y + 70), (HX - 156, DESK_BACK + 10)], 4.2,
                  closed=False, clip=1 - S['sleeves'], seed=133)
        b.outline([(HX + 40, SH_Y - 12), (HX + 112, SH_Y + 14), (HX + 148, SH_Y + 70), (HX + 156, DESK_BACK + 10)], 4.2,
                  closed=False, clip=1 - S['sleeves'], seed=134)
        b.ink([(HX - 46, SH_Y - 10), (HX, SH_Y + 30), (HX + 46, SH_Y - 10)], 3.2, seed=135)
        for s in (-1, 1):
            b.ink([(HX + s * 122, SH_Y + 112), (HX + s * 184, SH_Y + 104)], 3.2, seed=136 + s)
            b.ink([(HX + s * 178, SH_Y + 108), (HX + s * 196, SH_Y + 170), (HX + s * 226, DESK_BACK + 40)], 3.6, seed=138 + s)
        b.ink([p for p in self.fa2] + [(HX - 120, DESK_BACK + 90)], 3.2, seed=140)
        b.ink([(HX + 190, DESK_BACK + 80), (HX + 70, DESK_BACK + 106), (HX - 80, DESK_BACK + 108)], 3.2, seed=141)
        b.ink([(HX - 200, DESK_BACK + 40), (HX - 60, DESK_BACK + 46), (HX + 110, DESK_BACK + 36)], 3.0, seed=142)
        for j in range(3):
            y = DESK_BACK + 74 + j * 9
            b.ink([(HX - 124, y), (HX - 104, y + 3)], 2.0, seed=143 + j)
        # tired face, features a little low (head tipped forward)
        dy = 14
        for s in (-1, 1):
            ex, ey = HX + s * 36, HY + 12 + dy
            b.ink([(ex - 17, ey + 1), (ex - 6, ey - 3), (ex + 6, ey - 3), (ex + 17, ey + 1)], 3.0, seed=150 + s)
            b.dot(ex, ey + 4, 5.2, 3.6, seed=152 + s)                                     # iris under the lid
            b.ink([(ex - s * 20, ey - 26), (ex, ey - 30), (ex + s * 18, ey - 23)], 2.6, seed=154 + s)   # brow
            b.ink([(ex - 10, ey + 15), (ex + 10, ey + 15)], 1.6, colour='slate', seed=156 + s)          # tired
        b.ink([(HX, HY + 30 + dy), (HX - 4, HY + 40 + dy), (HX + 3, HY + 42 + dy)], 2.3, seed=158)      # nose
        b.ink([(HX - 12, HY + 60 + dy), (HX, HY + 57 + dy), (HX + 12, HY + 60 + dy)], 2.6, seed=159)    # mouth
        # legs and shoes
        for s in (1, -1):
            kx, ky = KNEES[s]; ax, ay = ANKLES[s]
            b.ink([(kx - 58, ky - 6), (kx - 40, ky - 36), (kx, ky - 42), (kx + 40, ky - 36), (kx + 58, ky - 6)], 3.4,
                  seed=160 + s)
            b.ink([(kx + 52 * s, ky + 4), (ax + 22 * s, ay - 10)], 3.2, seed=162 + s)
        b.ink([(HX - 22, 1640), (HX + 30, 1700)], 2.6, seed=165)
        for s in (-1, 1):
            fx, fy = ANKLES[s][0] - s * 26, ANKLES[s][1] + 22
            t = np.linspace(np.pi * 1.0, np.pi * 2.0, 20)
            b.ink(np.stack([fx + 56 * np.cos(t), fy + 26 * np.sin(t)], 1), 3.4, seed=166 + s)
            b.ink([(fx - 56, fy + 2), (fx + 56, fy + 2)], 3.4, seed=168 + s)

    # ============================================================ 3 dark masses and hatching
    def dark(self):
        b, S, X, Y = self.b, self.S, self.X, self.Y
        wx0, wy0, wx1, wy1 = WIN
        tree_dark = S['window'] * (Y > wy0 + 520) * (Y < wy1 - 70) * (np.sin(X / 23) + np.sin(Y / 31) > -0.2)
        b.scribble(tree_dark.astype(np.float32), width=4.2, spacing=5.0, angle=70, colour=M['tree_dark'], dry=0.5, seed=300)
        b.hatch(S['shirt'] * (1 - S['forearms']) * (1 - S['desk']) * smoothstep(HX - 60, HX - 140, X), angle=74, spacing=8, length=(16, 30), width=2.2,
                colour='tomato', medium='crayon', dry=0.4, seed=301)
        b.hatch(S['legs'] * (Y < SEAT + 40) * (Y > SEAT - 10), angle=-10, spacing=7, length=(14, 26), width=2.0,
                dry=0.4, seed=302)
        b.hatch(S['backrest'] * (1 - S['bia']), angle=60, spacing=10, length=(14, 24), width=2.0, colour='mustard',
                medium='crayon', dry=0.4, density=0.8, seed=303)
        b.scribble((S['rack'] * (1 - S['legs'])).astype(np.float32), width=4.0, spacing=4.6, angle=0, dry=0.5,
                   colour='navy', seed=304)
        b.hatch(S['forearms'] * (Y > DESK_BACK + 90), angle=-20, spacing=7, length=(8, 14), width=1.8,
                colour='slate', density=0.6, seed=305)
        floor_shadow = b.ellipse(HX, 1845, 290, 26)
        b.hatch(floor_shadow, angle=-15, spacing=9, length=(20, 40), width=2.2, colour='cornflower', medium='crayon',
                dry=0.5, seed=306)

    # ============================================================ 4 accents: coral shirt, skin, hair, mustard
    def accents(self):
        b, S, X, Y = self.b, self.S, self.X, self.Y
        b.fill(S['shirt'] * (1 - S['neckline']) * (1 - S['forearms']) * (1 - S['desk']), 'coral', pressure=0.96, angle=80, loose=2.5, mottle=0.12,
               medium='crayon', seed=400)
        skin = np.maximum.reduce([S['head'] * (1 - S['hair']), S['neck'], S['neckline'], S['upper_arms'] * (1 - S['shirt']),
                                  S['forearms']])
        b.fill(skin, 'flesh', pressure=0.55, angle=30, loose=2, edge=6, dry_edge=0.5, lanes=0, seed=401)
        b.fill(S['hair'], HAIR, pressure=0.95, angle=88, loose=2.5, mottle=0.14, seed=402)
        strands = [[(HX + s * (30 + 14 * i), HY - 90 + 10 * i), (HX + s * (60 + 14 * i), HY + 20),
                    (HX + s * (70 + 10 * i), HY + 1.35 * HR)] for s in (-1, 1) for i in range(3)]
        b.crayon(strands, '#5e3a2c', width=3.2, pressure=0.7, dry=0.4, seed=403)
        b.blush(HX - 50, HY + 60, 13, seed=404, density=0.6); b.blush(HX + 50, HY + 60, 13, seed=405, density=0.6)
        b.fill(S['seat'] * (1 - S['legs']), 'mustard', pressure=0.95, angle=0, loose=2, seed=406)
        b.fill(S['backrest'] * (1 - S['bia']), 'butter', pressure=0.92, angle=0, loose=2, seed=407)
        b.crayon([[(770, DESK_FRONT - 30), (860, DESK_FRONT - 60)]], 'mustard', width=10, pressure=0.9, seed=408)
        b.fill(S['shoes'] * (Y > 1810), 'coral', pressure=0.9, angle=0, slip=0,
               loose=1, medium='gouache', seed=409)

    # ============================================================ 5 chalk whites
    def chalk(self):
        b, S = self.b, self.S
        bx0, by0, bx1, by1 = BOARD
        r = np.random.default_rng(5)
        paths = []
        for i in range(6):
            y = by0 + 80 + i * 62
            x = bx0 + 50 + r.uniform(0, 30)
            xend = bx0 + r.uniform(360, 560)
            while x < xend:
                L = r.uniform(30, 95)
                paths.append([(x + u * L, y + 2 * np.sin(u * 5 + x)) for u in np.linspace(0, 1, 5)])
                x += L + r.uniform(16, 28)
        b.chalk(paths, width=5, pressure=0.7, seed=500)
        b.chalk([[(bx0 + 40, by1 - 60), (bx0 + 260, by1 - 90)]], width=14, pressure=0.35, seed=501)   # eraser ghost
        wx0, wy0, wx1, wy1 = WIN
        b.chalk(b.cloud(wx0 + 110, wy0 + 110, 150, 60, 4, seed=502), pressure=0.8, angle=-6, seed=502)
        b.chalk([[(wx0 + 30, wy0 + 60), (wx0 + 80, wy0 + 20)], [(wx1 - 90, wy1 - 200), (wx1 - 40, wy1 - 250)]],
                width=5, pressure=0.6, seed=503)
        b.chalk([[(HX + 30, HY - 75), (HX + 70, HY - 62)]], width=6, pressure=0.6, seed=504)   # hair sheen
        b.speckle((40, 40, 1040, FLOOR), 'chalk', n=900, size=(0.5, 1.4), avoid=S['bia'], seed=505)
        b.spatter((40, 40, 1040, FLOOR), INK, n=30, size=(0.8, 3.0), avoid=S['front'], seed=506)

    def finish(self):
        self.b.printed(1.0)


PHASES = ('blue', 'ink', 'dark', 'accents', 'chalk')


def main():
    out = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else 'bluebook_bia_tired.jpg'
    stages = sys.argv[sys.argv.index('--stages') + 1] if '--stages' in sys.argv else None
    global M
    M = MOODS[sys.argv[sys.argv.index('--mood') + 1] if '--mood' in sys.argv else 'low']
    T0 = time.time()
    b = BlueBook(W, H, seed=15, keep_stages=bool(stages), stages_dir=stages)
    b.paper()
    b.stage('paper')
    p = Page(b)
    for ph in PHASES:
        getattr(p, ph)()
        b.stage(ph)
    p.finish()
    b.save(out, stages_dir=stages)
    print('saved', out, f'{time.time() - T0:.1f}s')


if __name__ == '__main__':
    main()
