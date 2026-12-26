# The everyday rooms: four spots for each season, one a day in turn, each drawn at several stages of its season (v.stage, 0 the first weeks). The sky, the weather and the hour are laid in by the widget (see sky.py and
# KonaWidget.cs), so these leave the sky open and mark what is outdoors, indoors and lit. lit: it is dusk or dark, so the lamps are on.
import math
from rooms import *
from rooms import O, Y, Rd, FONT, pumpkin
FAR = ['eebb78', 'f6cc90', 'e2a662']

def outside(v, bands, y=5, wet=0):                       # an open-air backdrop: sky down to the first band. wet: how many of the bands are water
    v.sky(5, y, 62, 51 - y)
    for k, (y0, col) in enumerate(bands): (v.r if k < wet else lambda *q: land(v, lambda: v.r(*q)))(5, y0, 62, 51 - y0, col)
    for j, k in enumerate((4, 2, 1, 1)): v.g[y + j, 5:5 + k] = 0; v.g[y + j, 67 - k:67] = 0

def hills(v, *hs):
    land(v, lambda: [v.disc(cx, cy, rx, col, ry) for cx, cy, rx, col, ry in hs])

def patches(v, col, n, x0, y0, w, h, seed=0, wide=4, among=None):   # bits of colour lying on the bare ground there: petals, leaves, grass through the snow
    land(v, lambda: [dab(v, x0 + rnd(k, seed) * w, y0 + rnd(k, seed, 1) * h, 1 + int(rnd(k, seed, 2) * wide), col[k % len(col)]) for k in range(n)])

def dab(v, x, y, w, col):
    for q in range(int(x), int(x) + w):
        if 0 <= q < W and 0 <= y < H and v.g[int(y), q, 3] == LAND: v.r(q, int(y), 1, 1, col)

def twig(v, x0, y0, x1, y1, col, o=0.):                  # a bare branch; o: how far the wind has its end
    n = max(1, round(max(abs(x1 - x0), abs(y1 - y0))))
    for k in range(n + 1): v.r(x0 + (x1 + o - x0) * k / n, y0 + (y1 - y0) * k / n, 1, 1, col)

def tufts(v, spots, cols, o=0., seed=0, n=5, w=4, h=3):  # loose clusters of leaves or blossom, with daylight between them
    for k, (x, y) in enumerate(spots):
        for j in range(n): v.r(x + o + (rnd(k, seed, j) - .5) * w, y + (rnd(k, seed + 1, j) - .5) * h, 1 + (j + k) % 2, 1, cols[(k + j) % len(cols)])

GREENS = ['6aa04a', '8cc060', '4f8038']; BARK = '5e3a26'
def far_tree(v, x, y, w, h, cols, seed):                 # a small one far off; no colours: bare
    v.r(x + w // 2, y + h - 2, 1, 5, '8a6a50')
    if cols: leafball(v, x, y, w, h, cols, seed); return
    for dx, dy in ((-w / 2 + 1, 0), (w / 2 - 1, 1), (0, -h / 3), (-w / 4, -h / 4), (w / 4, -h / 4)): twig(v, x + w // 2, y + h - 2, x + w // 2 + dx, y + h / 3 + dy, '8a6a50')

def window(v, x, y, w, h, frame, view, bars=(1, 1), sill=None):     # view(): draws the land outside; the sky is already there
    v.r(x, y, w, h, frame); v.level = OUT; v.sky(x + 2, y + 2, w - 4, h - 4); keep = v.g.copy(); view()
    v.level = IN; m = np.ones((H, W), bool); m[y + 2:y + h - 2, x + 2:x + w - 2] = False; v.g[m] = keep[m]
    if bars[0]: v.r(x + w // 2 - 1, y, 2, h, frame)
    if bars[1]: v.r(x, y + h * 2 // 5, w, 1, frame)
    v.r(x - 1, y + h - 1, w + 2, 2, sill or frame)

def fir(v, x, y, h, col='2f6457', snow='f4f8ff', o=0.):              # x, y: foot of the trunk
    for k in range(h): w = 1 + (k % 5) + k // 4; v.r(x - w // 2 + round(o * (h - k) / h), y - h + k, w, 1, snow if snow and k % 5 == 0 else col)

def lamp(v, x, i, lit):                                  # a floor lamp; click to flick it
    flick = i is not None and (i < 2 or 4 <= i < 5 or 8 <= i < 16); on = lit != flick
    v.r(x + 5, 25, 1, 22, '4a3527'); v.r(x + 2, 47, 7, 2, '4a3527')
    if on: v.level = LIT; v.r(x + 1, 26, 9, 1, 'ffe9a8')
    for k in range(7): v.r(x + 3 - k // 2, 19 + k, 5 + k // 2 * 2, 1, ('ffd87a' if k > 2 else 'ffe9a8') if on else ('d9c08a' if k > 2 else 'e6d3a4'))
    v.level = IN
    return on

def smoke(v, f, x, y, n=3, more=0, col='ffffff'):
    for k in range(n + more): p = (f / N * 3 + k / (n + more)) % 1; v.r(x + 3 * p + k % 2, y - p * 9, 2 if p > .5 else 1, 1, c(col, int(230 * (1 - p))))

# ---------------------------------------------------------------- winter
def winter(v, f, a, lit):                                # a snowy evening through the window
    ground(v, '7a4e30', 'a06a42')
    panel(v, [(5, 'c98f5c'), (37, '8a5534')]); v.r(5, 36, 62, 1, 'e0b27c')
    for x in range(9, 66, 6): v.r(x, 38, 1, 12, '774627')
    i = a.get('snowman'); hop = at(HOP, i)
    def view():
        k = v.stage; hills(v, (36, 35, 23, ('dfe9f2', 'e8f1fa', 'c9d3c0')[k], 8)); land(v, lambda: v.r(15, 31, 42, 4, ('dfe9f2', 'e8f1fa', 'd3dccb')[k])); patches(v, ['a9b48a', '98a578'], (16, 0, 26)[k], 15, 28, 41, 7, 3)
        for x, h in ((17, 13), (28, 16), (34, 11), (51, 14)): fir(v, x, 29, h, snow=('dfeaf0', 'f4f8ff', None)[k])
        pet(v, 1)
        if k != 1:                                        # just begun, or melting away; he still jumps
            v.disc(23, 28 - hop, (2.6, 4)[k > 1], 'ffffff', (2.4, 2.4)[k > 1]); v.disc(23, 24.4 - hop, 1.8, 'ffffff'); v.r(22, 24 - hop, 1, 1, '14151a'); v.r(24, 24 - hop, 1, 1, '14151a'); v.r(23, 25 - hop, 2, 1, F2)
            if k > 1: v.r(20, 21 - hop, 5, 1, '2a2d36'); v.r(21, 19 - hop, 3, 2, '2a2d36'); v.r(27, 30, 4, 1, RED); [v.rows(x, y, ['w.w', '.g.', '.g.'], {'w': 'ffffff', 'g': '5da24a'}) for x, y in ((44, 30), (49, 31), (39, 32))]
            up = i is not None and i < 18 and i % 4 < 2; v.r(26, 25 - hop - (2 if up else 0), 1, 3, WOOD); v.r(19, 26 - hop, 1, 2, WOOD); return
        v.disc(23, 27 - hop, 3.6, 'ffffff'); v.disc(23, 21 - hop, 2.6, 'ffffff'); v.r(21, 17 - hop, 5, 1, '2a2d36'); v.r(22, 15 - hop, 3, 2, '2a2d36'); v.r(22, 20 - hop, 1, 1, '14151a'); v.r(24, 20 - hop, 1, 1, '14151a'); v.r(23, 21 - hop, 2, 1, F2); v.r(21, 23 - hop, 5, 1, RED)
        up = i is not None and i < 18 and i % 4 < 2
        v.r(27, 22 - hop - (3 if up else 0), 1, 3, WOOD); v.r(26, 24 - hop, 1, 1, WOOD); v.r(19, 24 - hop, 1, 2, WOOD)
    window(v, 13, 5, 46, 32, 'f1e6d6', view, sill='fff7ea')
    s = at(SWAY, a.get('curtains'))
    for y in range(4, 37):
        o = int(round(s * (y - 4) / 32))
        for k in range(5): v.r(9 + k + (o if k > 1 else 0), y, 1 + abs(o) * (k == 1), 1, ('b23a3a', 'cf4d48', 'b23a3a', 'cf4d48', '9c2f33')[k]); v.r(58 + k + (o if k < 4 else 0), y, 1 + abs(o) * (k == 3), 1, ('9c2f33', 'cf4d48', 'b23a3a', 'cf4d48', 'b23a3a')[k])
    v.r(7, 3, 58, 1, GOLD); v.r(6, 2, 2, 3, GOLD); v.r(64, 2, 2, 3, GOLD)
    mat(v, a, '3f6f8f', 'e8f1fa', lambda x, y: 'e8f1fa' if (x + (y - 45)) % 8 == 0 or (x - (y - 45)) % 8 == 0 else None)
    on = lamp(v, 2, a.get('lamp'), lit)
    books_and_mug(v, f, a.get('mug'))
    if on: v.glow(7, 24, 19, False)

def books_and_mug(v, f, i, col='e9e2d4'):
    hop = at(HOP, i)
    v.r(59, 47, 12, 3, '8b4a5c'); v.r(59, 47, 12, 1, 'a65f73'); v.r(60, 44, 10, 3, '4d7f62'); v.r(60, 44, 10, 1, '639b79'); v.r(68, 45, 2, 2, CREAM); v.r(69, 48, 2, 2, CREAM)
    v.r(61, 38 - hop, 6, 6, col); v.r(67, 39 - hop, 2, 1, col); v.r(68, 40 - hop, 1, 2, col); v.r(67, 42 - hop, 1, 1, col); v.r(61, 38 - hop, 6, 1, '5a3322'); v.rows(62, 40 - hop, ['r.r', 'rrr', '.r.'], {'r': RED})
    if i is not None: v.r(62, 36 - hop, 2, 2, 'ffffff'); v.r(65, 37 - hop, 1, 1, 'ffffff')
    steam(v, f, 62, 36, 3, more=0 if i is None else 4)

def cabin(v, f, a, lit):                                 # out in the snow by a log cabin
    k = v.stage; v.level = OUT; ground(v, 'b9cbdc', 'eef5fb')
    outside(v, [(33, 'dbe7f2')]); hills(v, (22, 38, 24, ('d3ddd6', 'e6eff7', 'cfd9c8')[k], 9), (55, 38, 20, ('dfe7e2', 'f3f8fc', 'd9e2d2')[k], 9)); patches(v, ['a3ad86', '8f9c70', '98785a'], (60, 0, 95)[k], 5, 28, 62, 17, 4); patches(v, ['8f9c70', '7d8a5e'], (8, 0, 16)[k], 3, 51, 64, 2, 6)
    i = a.get('firs'); s = at(SWAY, i) / 2
    for x, y, h in ((24, 33, 14), (30, 34, 19), (50, 33, 15), (64, 36, 27), (57, 35, 20)): fir(v, x, y, h, o=s, snow=('dbe8ea', 'f4f8ff', None)[k])
    shed(v, i, ['ffffff', 'e3edf6'], 40, 20, 14, 48, 26, 12, 16)
    i = a.get('fox')                                      # a fox looks round the tree
    y = 23 - at([0, 1, 2, 2, 1, 0, 0, 1, 2, 3, 2, 1, 0, 0, 1, 1, 0, 0, 0, 0], i); w = 1 if i is not None and i % 5 == 2 else 0
    pet(v, 1); v.rows(23, y, ['o....o', 'oo..oo', 'oooooo', 'okooko' if not w else 'oooooo', 'wooooW', '.wkkw.', '..ww..'], {'o': 'd9702b', 'k': '2a2320', 'w': 'ffffff', 'W': 'ffffff'}); v.r(24, y + 7, 4, 6, 'd9702b'); v.r(25, y + 7, 2, 5, 'ffffff'); pet(v, 0)
    i = a.get('cabin'); on = lit if i is None or i > 15 else i % 4 < 2
    for y in range(26, 48): v.r(1, y, 19, 1, '7d4f30' if y % 3 else '5c3822')
    for k in range(9): v.r(9.5 - 1.5 * k - 1, 16 + k, 3 * k + 3, 1, 'f6fafe'); v.r(9.5 - 1.5 * k, 17 + k, 3 * k + 1, 1, '6a4128' if k < 8 else 'f6fafe')
    v.r(0, 25, 22, 2 if v.stage == 1 else 1, 'ffffff'); v.r(15, 12, 3, 9, '8a6a5c')
    if v.stage > 1:                                       # icicles, dripping
        for q in range(7): v.r(2 + q * 3, 26, 1, 1 + (q * 2) % 3, 'd5ecf6'); p = (f / N * 4 + q * .37) % 1; v.r(2 + q * 3, 28 + p * 18, 1, 1, '9fd0ea') if p < .8 else None; v.r(14, 11, 5, 2, 'ffffff')
    v.r(9, 36, 5, 12, '4a2c1c'); v.r(12, 42, 1, 1, GOLD)
    if on: v.level = LIT
    for x in (3, 15): v.r(x, 32, 4, 5, 'ffd87a' if on else '7ea0b8'); 
    v.level = OUT
    for x in (3, 15): v.r(x + 1, 32, 1, 5, '4a2c1c'); v.r(x, 34, 4, 1, '4a2c1c'); v.r(x - 1, 37, 6, 1, 'ffffff')
    if i is not None:                                     # snow slides off the roof
        for k in range(22):
            q = i - 1 - k % 4
            if 0 <= q < 11: v.r(1 + (k * 7) % 20, 25 + q * 2.2, 2, 1, 'ffffff')
    smoke(v, f, 16, 10, 3, 0 if i is None else 4, 'e4e9ee')
    mat(v, a, '9c3a3a', 'f4e8d2', lambda x, y: 'f4e8d2' if y == 47 and x % 4 < 2 else '2f5a4a' if y in (46, 48) else None)
    i = a.get('sled'); dx = 0 if i is None else [0, 1, 2, 3, 3, 2, 0, -1, -2, -2, -1, 0, 1, 1, 0, 0, 0, 0, 0, 0][i]
    for x in (59, 63, 67): v.r(x + dx, 40, 2, 3, '7a4526')
    v.r(57 + dx, 38, 14, 2, 'c23a34'); v.r(57 + dx, 38, 14, 1, 'e2605a'); v.r(56 + dx, 43, 14, 1, '5a3a28'); v.r(69 + dx, 41, 2, 2, '5a3a28'); v.r(70 + dx, 39, 1, 3, '5a3a28')
    v.r(60 + dx, 34, 7, 4, '2f7a68'); v.r(63 + dx, 34, 1, 4, GOLD); v.r(62 + dx, 33, 3, 1, GOLD)
    v.r(56, 44, 16, 6, 'eef5fb')
    if lit: v.glow(10, 35, 15)

def stove(v, f, a, lit):                                 # a log room with a wood stove
    ground(v, '5e3b25', '7d5233')
    panel(v, [(5, 'a8703f')])
    for y in range(8, 51, 5): v.r(5, y, 62, 1, '7f5230'); v.r(5, y + 1, 62, 1, 'bb8350')
    for j, k in enumerate((4, 2, 1, 1)): v.g[5 + j, 5:5 + k] = 0; v.g[5 + j, 67 - k:67] = 0
    k = v.stage; window(v, 18, 6, 19, 20, 'e9dcc6', lambda: (hills(v, (24, 27, 12, ('dbe4dd', 'e8f1fa', 'd3dccb')[k], 7), (36, 27, 9, ('e6eee8', 'f6fafe', 'dfe6d8')[k], 6)), patches(v, ['a3ad86', '8f9c70'], (9, 0, 16)[k], 20, 20, 15, 4, 2, 3), [fir(v, x, y, h, snow=('dbe8ea', 'f4f8ff', None)[k]) for x, y, h in ((23, 23, 10), (31, 24, 13))]), sill='fff7ea')
    i = a.get('lights')                                   # a string of little bulbs along the beam
    v.r(5, 4, 62, 2, '6a4128')
    for k in range(11):
        x = 7 + k * 5.6; y = 6 + (k % 2); on = lit and wave(1 + k % 2, f, k) > -.9 if i is None or i > 17 else (i - k) % 5 < 2; v.level = LIT if on else IN; v.r(x, y, 2, 2, ('ffd87a' if on else 'c9b48a')); v.level = IN
    i = a.get('skis'); s = at(SWAY, i) * .5              # skis on the wall
    for x, col in ((60, '3f7fc0'), (64, '3f7fc0')):
        for y in range(9, 34): v.r(x + s * (y - 9) / 25 + (1 if y < 11 else 0), y, 2, 1, 'f4e8d2' if y in (20, 21) else col)
    v.r(59, 15, 9, 1, '4a2c1c')
    i = a.get('stove'); hot = i is not None and i < 18
    v.r(7, 5, 3, 18, '3b3e48'); v.r(6, 14, 5, 1, '555a68'); v.r(1, 23, 15, 3, '4a4e5b'); v.r(1, 23, 15, 1, '666b7a'); v.r(2, 26, 13, 19, '34373f'); v.r(2, 26, 1, 19, '50545f'); v.r(2, 45, 3, 5, '26282e'); v.r(12, 45, 3, 5, '26282e')
    v.r(4, 30, 9, 9, '1c1d22'); v.level = LIT; v.r(5, 31, 7, 7, '5a2410')
    for x in range(5, 12):
        h = min(7, max(1, (3.2 + 1.5 * wave(9, f, x * 1.3) + 1.1 * wave(13, f, x * 2)) * (1.8 if hot else 1) * (1.15 - abs(x - 8) / 6)))
        v.r(x, 38 - h, 1, h, F1); v.r(x, 38 - h * .7, 1, h * .7, F2); v.r(x, 38 - h * .4, 1, h * .4, F3)
    v.level = IN; v.r(8, 30, 1, 9, '26282e'); v.r(4, 41, 9, 2, '26282e')
    i = a.get('kettle'); hop = 0 if i is None or i > 16 else i % 2
    v.r(3, 18 - hop, 6, 5, 'c23a34'); v.r(4, 17 - hop, 4, 1, 'e2605a'); v.r(9, 18 - hop, 2, 1, 'c23a34'); v.r(5, 15 - hop, 2, 1, '26282e'); v.r(3, 19 - hop, 1, 3, 'e2605a')
    steam(v, f, 10, 17, 3, more=0 if i is None else 6)
    mat(v, a, '4a6a8a', 'f4e8d2', lambda x, y: ('c8553d', 'f4e8d2', '6b8f71', 'e0b04a')[(x // 4 + (y - 45) // 3) % 4] if (x // 4 + (y - 45) // 3) % 5 else None)
    i = a.get('logs')
    for k, (x, y) in enumerate(((58, 45), (63, 45), (68, 45), (60, 41), (65, 41), (63, 37), (58, 37), (68, 37), (60, 33), (65, 33))[:(10, 6, 3)[v.stage]]):          # the pile goes down as the winter does
        hop = 0 if i is None or i < k // 2 else at([1, 3, 3, 1, 0, 1, 0], i - k // 2) * (k > 2 or v.stage == 2); v.disc(x + 2, y + 2.5 - hop, 2.6, 'c99a66'); v.disc(x + 2, y + 2.5 - hop, 1.4, 'a8763f'); v.r(x + 2, y + 2 - hop, 1, 1, '7a4e30'); v.r(x - .5, y + 4 - hop, 5, 1, '6a4128')
    v.glow(8, 35, 19 if lit else 9, False)

# ---------------------------------------------------------------- spring
PINK = ['f4a6c0', 'ffd0de', 'e283a6']; LEAF = ['7fbb55', 'a6d878', '5f9a40']
def cherry(v, i, s, x=0):                                # buds, first blossom, full bloom, petals coming down, leaves
    k = v.stage; B, Bl = '6a4436', '86594a'
    v.r(8 + x, 20, 4, 28, B); v.r(8 + x, 20, 1, 28, Bl); v.r(12 + x, 22, 3, 2, B); v.r(14 + x, 20, 3, 2, B)
    if k < 2:
        tips = ((2, 12), (5, 6), (10, 3), (15, 5), (20, 3), (25, 6), (29, 11), (1, 17), (22, 11), (13, 10), (7, 11), (17, 13), (26, 14), (4, 9), (12, 6))
        for (x0, y0, x1, y1) in ((9, 21, 2, 11), (9, 21, 1, 17), (10, 20, 6, 5), (10, 20, 11, 3), (15, 20, 15, 5), (16, 20, 21, 3), (16, 20, 26, 6), (17, 20, 29, 11), (17, 20, 23, 11), (11, 20, 13, 9), (5, 14, 4, 8), (18, 17, 27, 14)): twig(v, x0 + x, y0, x1 + x, y1, B, s); twig(v, x0 + x + 1, y0, (x0 + x1) / 2 + x + 1, (y0 + y1) / 2, B, s / 2)
        if k == 0: [v.r(px + x + s + (j % 2), py + j * 1.3 - 1, 1, 1, ('e283a6', 'f4a6c0', '9fc46a')[(q + j) % 3]) for q, (px, py) in enumerate(tips) for j in range(3)]
        else: tufts(v, [(px + x, py) for px, py in tips], PINK, s, 3, 9, 6, 5)
        return
    P = LEAF if k == 4 else PINK
    leafball(v, 1 + x, 5, 19, 17, P, 1, s); leafball(v, 12 + x, 2, 18, 13, P, 2, s); leafball(v, x, 0, 16, 11, P, 3, s)
    if k == 3: tufts(v, [(3 + x, 8), (9 + x, 4), (17 + x, 6), (25 + x, 8), (6 + x, 15), (14 + x, 13), (22 + x, 12), (11 + x, 18), (27 + x, 11), (2 + x, 13)], LEAF, s, 5, 6, 6, 4)
    if k == 4: tufts(v, [(5 + x, 6), (19 + x, 9), (12 + x, 15)], ['ffd0de'], s, 5, 2, 6, 5)

def bird(v, x, y, body, wing, flap=0, left=0):
    art = ['.bb..', 'obbb.', '.bwwb', '.bbb.'] if not flap else ['w....', '.wbb.', 'obbbb', '..b..']
    pet(v, 1); v.rows(x, y, art if not left else [l[::-1] for l in art], {'b': body, 'w': wing, 'o': F2}); pet(v, 0)

def fly(v, f, i, x, y, body='4f8fd6', wing='356bb0'):     # sits, and flies a circle when clicked
    if i is None or i in (0, 19): bird(v, x, y + (1 if wave(4, f) > .8 else 0), body, wing)
    else: t = i / 19 * 2 * math.pi; bird(v, x - 9 * math.sin(t) + 1, y - 9 * (1 - math.cos(t)), body, wing, i % 2, i > 9)

def spring(v, f, a, lit):                                # under the cherry tree
    k = v.stage; v.level = OUT; ground(v, ('7f8c48', '738e42', '6b8f3f', '6b8f3f', '5f8c3a')[k], ('a3b25e', '98b958', '8fbf55', '8fbf55', '80ba4c')[k])
    outside(v, [(34, ('98a85a', '88af56', '7db554', '7db554', '70b04c')[k])]); hills(v, (54, 38, 18, ('b0bb68', '9cc364', '8fc963', '8fc963', '7fc556')[k], 8), (22, 39, 20, ('a4b162', '92bb5e', '86c05c', '86c05c', '78bb50')[k], 7))
    if k > 1: patches(v, ['ffd0de', 'f4a6c0', 'ffe6ee'], (0, 0, 14, 70, 12)[k], 5, 32, 34, 13, 7, 2); patches(v, ['ffd0de', 'f4a6c0'], (0, 0, 5, 22, 4)[k], 3, 51, 60, 1, 8, 3)
    i = a.get('fence')
    v.r(5, 34, 62, 1, 'e9e4d6'); v.r(5, 40, 62, 1, 'e9e4d6')
    for k, x in enumerate(range(6, 66, 5)):
        o = [2, 4, 2, 0][min(max(i - k // 2, 0), 3)] if i is not None and i >= k // 2 else 0
        v.r(x, 31 - o, 3, 15 + o, 'fbf8ee'); v.r(x + 1, 30 - o, 1, 1, 'fbf8ee'); v.r(x + 2, 31 - o, 1, 15 + o, 'd8d2c0')
    fly(v, f, a.get('bird'), 27, 26)
    i = a.get('tree'); cherry(v, i, at(SWAY, i) / 2)
    fall(v, f, ['ffd0de', 'f4a6c0'], (0, 3, 9, 34, 3)[v.stage], 4, 14, 36 if v.stage == 3 else 30, 32, 1, 3, 5); shed(v, i, (['9fc46a', 'e283a6'], ['ffd0de', 'f4a6c0', 'ffffff'], ['ffd0de', 'f4a6c0', 'ffffff'], ['ffd0de', 'f4a6c0', 'a6d878'], LEAF[:2])[v.stage], (18, 30, 46, 60, 34)[v.stage], 2, 14, 30, 32, 6, 17)
    mat(v, a, 'e8f0ea', '6fb0a0', lambda x, y: '6fb0a0' if (x // 3 + (y - 45) // 2) % 2 == 0 else None)
    i = a.get('tulips'); s = at(SWAY, i)
    for k, (x, h, col, dk) in enumerate(((60, 6, 'f2564f', 'c43c3c'), (64, 9, 'ffc845', 'd99e25'), (67, 6, 'e06bb0', 'b84c8d'))):
        if v.stage == 0: h -= 3; col, dk = '8cc060', '5da24a'                                                   # still shut
        tulip(v, x, 49, h, col, dk, s * (1 if k % 2 else .7) + (1 if wave(1, f, k * 2) > .6 else 0))
    v.r(59, 48, 12, 3, 'b9673f'); v.r(59, 48, 12, 1, 'd18256')
    butterfly(v, f, a.get('butterfly'), 63, 28)

def butterfly(v, f, i, cx, cy):
    t = f / N * 2 * math.pi + (0 if i is None else i / 20 * 4 * math.pi); R = 1 if i is None else 1 + 1.2 * math.sin(math.pi * i / 19)
    pet(v, 1); v.rows(cx + 3 * math.cos(t) * R, cy + 3 * math.sin(2 * t) * R, ['w.w', 'wbw', 'w.w'] if (f if i is None else i) % 2 else ['.w.', '.b.', '.w.'], {'w': 'ff9d3c', 'b': '3a2a20'}); pet(v, 0)

def porch(v, f, a, lit):                                 # the covered porch: dry when it rains
    ground(v, '8a6a4c', 'b08a64'); v.level = OUT
    k = v.stage; outside(v, [(33, ('9cab62', '86bd5c', '76b84e')[k])]); hills(v, (20, 38, 22, ('b3be74', '9ccc6e', '8cc85e')[k], 9), (56, 38, 22, ('94a65c', '79b356', '6bae48')[k], 8)); patches(v, ['ffffff', 'ffd257', 'f4a6c0'], (0, 9, 22)[k], 9, 30, 54, 14, 5, 1)
    for x, w, h, cs in ((22, 9, 9, (None, PINK, LEAF)[k]), (55, 9, 8, (None, ['8fc963', 'a9dd86', '6fae4a'], GREENS)[k])): far_tree(v, x, 29 - h, w, h, cs, x)
    if k == 0: tufts(v, [(26, 21), (59, 23), (24, 24), (29, 23)], ['e283a6', '9fc46a'], 0, 4, 4, 6, 4)
    v.level = IN; fence = 'f3efe2'
    for x in range(10, 63, 4): v.r(x, 34, 2, 12, fence); v.r(x + 1, 34, 1, 12, 'd6d0bd')
    v.r(8, 32, 57, 2, 'fffdf4'); v.r(8, 44, 57, 1, 'd6d0bd')
    for x in (5, 63): v.r(x, 8, 4, 42, 'fffdf4'); v.r(x + 3, 8, 1, 42, 'd6d0bd'); v.r(x - 1, 8, 6, 2, 'e9e4d6')
    v.r(2, 2, 68, 3, '5b7f8c'); v.r(1, 5, 70, 3, '476672'); v.r(1, 8, 70, 1, 'fffdf4')
    for x in range(2, 70, 4): v.r(x, 3, 1, 2, '476672'); v.r(x + 2, 5, 1, 3, '3a5560')
    i = a.get('chime'); s = at(SWAY, i) * .7 + (.6 * wave(2, f))            # wind chime
    v.r(56, 9, 1, 2, '8a7a5c'); v.r(53, 11, 7, 1, 'b08a50')
    for k, (x, h) in enumerate(((53, 5), (55, 7), (57, 6), (59, 4))): o = s * (1 if (i or 0) % 2 == k % 2 else .4); [v.r(x + o * j / h, 12 + j, 1, 1, 'dfe7ee' if j % 3 else 'ffffff') for j in range(h)]
    i = a.get('basket'); s = at(SWAY, i) * .8 + .5 * wave(1, f)            # hanging flowers
    for j in range(5): v.r(18 + s * j / 14, 9 + j, 1, 1, '8a7a5c')
    v.r(14 + s * .6, 17, 9, 3, '8a5a34'); v.r(15 + s * .7, 20, 7, 1, '6d4427'); leafball(v, 12 + s * .5, 13, 13, 5, ['5da24a', '7cc065', '3f8038'], 4)
    for k, (x, y) in enumerate(((13, 14), (17, 13), (21, 14), (15, 16), (19, 16), (23, 16), (12, 19), (24, 18), (14, 12), (20, 12), (11, 16), (25, 14), (13, 21), (23, 20), (17, 15))[:(2, 8, 15)[v.stage]]): v.r(x + s * .6, y, 2, 1, ('e0364f', 'ffffff', 'e06bb0')[k % 3])
    if i is not None: shed(v, i, ['e0364f', 'ffffff', 'e06bb0'], 14, 11, 18, 14, 14, 3, 13)
    fly(v, f, a.get('bird'), 28, 28, 'd9563c', 'a83a28')
    mat(v, a, '5f8f7a', 'f3efe2', lambda x, y: 'f3efe2' if y in (46, 48) and x % 6 < 4 else None)
    i = a.get('boots')                                    # wellies
    for k, x in enumerate((1, 8)):
        h = 0 if i is None else at([3, 0], (i + k) % 2) if i < 12 else 0; v.r(x, 39 - h, 4, 9, 'f2c12e'); v.r(x, 46 - h, 6, 3, 'f2c12e'); v.r(x, 39 - h, 4, 1, 'fff0a0'); v.r(x, 49 - h, 6, 1, '8a6414'); v.r(x + 3, 41 - h, 1, 6, 'd9a823')
    i = a.get('can'); tip = 0 if i is None else [0, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 0, 0, 0, 0, 0, 0, 0][i]
    v.r(63, 41 - tip, 8, 9, '4a98b8'); v.r(63, 41 - tip, 1, 9, '7cc0d8'); v.r(63, 41 - tip, 8, 1, '7cc0d8'); v.r(65, 38 - tip, 4, 1, '3a7a96'); v.r(64, 39 - tip, 1, 2, '3a7a96'); v.r(69, 39 - tip, 1, 2, '3a7a96')
    for k in range(5): v.r(62 - k, 45 - k - tip + (tip * k) // 2, 1, 2, '4a98b8')
    v.r(56, 39 - tip // 2 + (1 if tip else 0), 2, 3, '3a7a96')
    if tip == 2:
        for k in range(9): v.r(55 - k % 3, 42 + (k * 3 + i * 2) % 8, 1, 1, '9fdcf2')
    if lit: v.level = LIT; v.r(35, 9, 4, 3, 'ffe9a8'); v.r(36, 12, 2, 1, 'ffd87a'); v.level = IN; v.glow(37, 10, 30, False)
    else: v.r(35, 9, 4, 3, 'e6e0cc'); v.r(36, 12, 2, 1, 'c9c2aa')

def sill(v, f, a, lit):                                  # seedlings on a windowsill
    ground(v, 'a9805a', 'cfa57c')
    panel(v, [(5, 'cfe3c8'), (40, 'f6f2e6')]); v.r(5, 39, 62, 1, 'ffffff')
    for y in range(9, 38, 6):
        for x in range(7 + (y // 6) % 2 * 3, 66, 6): v.r(x, y, 1, 1, 'e4f1de')
    q = v.stage; window(v, 13, 5, 46, 32, 'ffffff', lambda: (hills(v, (22, 34, 18, ('b3be74', '9ccc6e', '8cc85e')[q], 9), (50, 35, 18, ('a4b162', '86c05c', '78bb50')[q], 11)), v.r(28, 20, 2, 8, '86594a'), leafball(v, 22, 11, 14, 12, (PINK, LEAF)[q - 1], 5) if q else [twig(v, 28 + (tx > 28), 20, tx, ty, '86594a') for tx, ty in ((22, 14), (25, 11), (29, 10), (33, 12), (36, 16))] + [tufts(v, [(23, 14), (26, 12), (30, 11), (34, 13), (36, 16)], ['e283a6', 'f4a6c0', '9fc46a'], 0, 4, 3, 5, 4)], q and [v.r(x, y, 1, 1, col) for x, y, col in ((18, 29, 'ffd257'), (21, 31, 'ffffff'), (25, 28, 'ffd257'), (19, 33, 'ffffff'), (55, 28, 'ffd257'), (53, 31, 'ffffff'))]), sill='ffffff')
    s = at(SWAY, a.get('curtains')) + .7 * wave(1, f)
    for y in range(5, 24):
        o = round(s * (y - 5) / 18); w = 6 if y < 12 else 5 if y < 19 else 4
        for k in range(w): v.r(9 + k + (o if k else 0), y, 1, 1, ('fff6d8', 'ffe9a8')[(k + y // 3) % 2]); v.r(62 - k + (o if k else 0), y, 1, 1, ('fff6d8', 'ffe9a8')[(k + y // 3) % 2])
    v.r(7, 4, 58, 1, 'b08a64'); v.r(6, 3, 2, 3, 'b08a64'); v.r(64, 3, 2, 3, 'b08a64')
    i = a.get('jar'); on = lit != (i is not None and 1 < i < 16)            # a candle jar
    v.r(60, 32, 8, 7, 'dcebe8'); v.r(61, 35, 6, 4, 'f4e8d2'); v.r(60, 32, 1, 7, 'ffffff')
    if on: v.level = LIT; v.r(63 + (1 if wave(9, f) > 0 else 0), 32, 1, 1, F2); v.r(63, 33, 2, 2, F3); v.level = IN
    v.r(58, 39, 12, 1, 'ffffff')
    mat(v, a, 'f0a3a0', 'ffffff', lambda x, y: 'ffffff' if (x // 2 + y) % 4 == 0 else 'f7c6c0' if (x // 2 - y) % 4 == 0 else None)
    i = a.get('sprouts'); grow = 0 if i is None else [1, 2, 3, 4, 5, 6, 6, 6, 6, 6, 6, 6, 6, 5, 4, 3, 2, 1, 0, 0][i]
    for k, (x, h) in enumerate((((1, 1), (7, 2)), ((1, 3), (7, 5)), ((1, 7), (7, 10)))[v.stage]):
        g = h + (grow if v.stage < 2 else grow * .6); g = int(g); o = 1 if wave(1, f, k * 2) > .4 else 0
        for j in range(g): v.r(x + 2 + (o if j > g / 2 else 0), 41 - j, 1, 1, '5da24a')
        v.r(x + o, 41 - g, 2, 1, '7cc065'); v.r(x + 3 + o, 41 - g, 2, 1, '7cc065')
        if grow > 3 or v.stage > 1: v.rows(x + 1 + o, 38 - g, ['.p.', 'pyp', '.p.'], {'p': ('ffffff', 'e06bb0')[k], 'y': 'ffc845'})
        if g > 5: v.r(x + 3, 41 - g // 2, 2, 1, '7cc065')
        v.r(x, 42, 5, 2, 'd9774a'); v.r(x + 1, 44, 4, 6, 'b9673f'); v.r(x + 1, 44, 1, 6, 'd9774a')
    i = a.get('daisies'); s = at(SWAY, i)
    for k, (x, y) in enumerate(((60, 34), (64, 31), (68, 35))): o = s * (.6 if k % 2 else .9) + (1 if wave(1, f, k) > .5 else 0); [v.r(x + 1 + (65 - x) * j / 9 * .5 + o * (9 - j) / 9, y + 2 + j, 1, 1, '5da24a') for j in range(43 - y - 2)]; v.rows(x + o, y, ['.w.', 'wyw', '.w.'], {'w': 'ffffff', 'y': 'ffc845'})
    v.r(60, 42, 10, 8, '4f86c6'); v.r(60, 42, 10, 1, '86b4e6'); v.r(60, 45, 10, 1, 'ffffff'); v.r(60, 42, 1, 8, '86b4e6')
    if on: v.glow(64, 34, 24, False)

# ---------------------------------------------------------------- summer
def summer(v, f, a, lit):                                # the beach
    v.level = OUT; ground(v, 'd2a968', 'f0d190')
    outside(v, [(25, '1f8fc4'), (30, '2ea6d3'), (35, '58c4de'), (38, 'f3dca0')], wet=3)
    i = a.get('boat'); bx = 33 + (0 if i is None else 3 * math.sin(math.pi * i / 19)); by = (1 if wave(4, f) > 0 else 0) - (at([0, 1, 1, 0], i % 4) if i is not None and i < 16 else 0)
    v.rows(bx - 7, 19 + by, ['...m....', '..wm....', '.wwmr...', 'wwwmrr..', '...m....', 'hhhhhhh.', '.hhhhh..'], {'m': WOOD, 'w': 'ffffff', 'r': RED, 'h': 'a5452f'})
    i = a.get('sea')
    for k, y in enumerate((27, 29, 32, 34)):
        for x in range(5, 67):
            if (x + int(round(3 * wave(1, f, k * 1.7))) + k * 5) % (11 + k) < 4: v.r(x, y, 1, 1, '9fe2f0' if k % 2 else '7fd0e8')
    if i is not None and i < 16:                          # a dolphin jumps
        t = i / 15; x, y = 13 + 7 * t, 31 - 15 * math.sin(math.pi * t); art = ['..dd...', '.ddddd.', 'dd.lldo', 'd......'] if t < .4 else ['.d.dd..', 'ddddddd', '....lldo'] if t < .65 else ['dd.....', '.ddd...', '..dddd.', '...lldo']
        if y < 30: v.rows(x, y, art, {'d': '4f78b5', 'l': 'e4eef8', 'o': '4f78b5'})
        if i in (0, 1, 14, 15): v.r(x, 30, 1, 2, 'ffffff'); v.r(x + 3, 29, 1, 3, 'ffffff'); v.r(x + 6, 30, 1, 2, 'ffffff')
    e = int(round(1.4 * wave(2, f)))
    for x in range(5, 67): y = 37 + e + (1 if math.sin(x * .5) > .3 else 0); v.r(x, 35, 1, max(y - 35, 0), '58c4de'); v.r(x, y, 1, 1, 'ffffff')
    i = a.get('palm'); s = at(SWAY, i) + .8 * wave(2, f)
    for k in range(32): v.r(7 + 5 * (k / 31) ** 2 + s * .5 * (k / 31), 47 - k, 3, 1, '8a5a34' if k % 4 else '6d4427')
    tx, ty = 13 + s * .5, 15
    for ang, n in ((-2.75, 13), (-2.2, 12), (-1.2, 8), (-.6, 9), (0.05, 9), (-3.25, 13)):
        for k in range(n):
            x, y = tx + math.cos(ang) * k + s * .3 * k / n, ty + math.sin(ang) * k + .055 * k * k
            v.r(x, y, 2, 2, '2f8f4a' if k % 3 else '46ad5c')
            if k % 2: v.r(x, y + 2, 1, 1, '236f3a')
    cx = [(tx - 1, ty + 2), (tx + 2, ty + 3)]
    if i is not None and 2 < i <= 16: cx[1] = (tx + 3 + min(i, 8) * .25, min(ty + 3 + .9 * (i - 2) ** 2, 45))
    for x, y in cx: v.r(x, y, 2, 2, '5a3520')
    mat(v, a, 'ff7a59', 'fff3df', lambda x, y: 'fff3df' if (x // 4) % 2 else None)
    i = a.get('castle'); hop = i % 2 if i is not None and i < 10 else 0; k = v.stage                        # a bucket and a heap, a castle, a bigger one
    if k == 0:
        v.disc(5, 50, 6, 'e0b56c', 5); v.r(0, 50, 12, 1, 'e0b56c'); v.r(3, 46, 3, 1, 'f0cd8a'); v.r(2, 47, 2, 1, 'f0cd8a'); v.r(7, 41 - hop * 2, 6, 6, '3f8fe0'); v.r(7, 41 - hop * 2, 6, 1, '9ccaff'); v.r(8, 38 - hop * 2, 4, 1, 'ffffff'); v.r(7, 39 - hop * 2, 1, 2, 'ffffff'); v.r(12, 39 - hop * 2, 1, 2, 'ffffff'); v.r(2, 38 - hop, 1, 9, 'e8503f'); v.r(1, 36 - hop, 3, 3, 'ff7a68')
    else:
        v.r(1, 43, 11, 8, 'e0b56c'); v.r(1, 43, 1, 8, 'f0cd8a'); v.r(3, 39 - hop, 7, 5 + hop, 'e0b56c'); v.r(3, 39 - hop, 1, 5, 'f0cd8a')
        if k > 1: v.r(3, 34 - hop, 6, 6 + hop, 'e0b56c'); v.r(3, 34 - hop, 1, 6, 'f0cd8a'); [v.r(x, 33 - hop, 1, 1, 'e0b56c') for x in (3, 5, 8)]; v.r(5, 36 - hop, 2, 2, '9c7436'); v.r(0, 39, 3, 12, 'e0b56c'); v.r(0, 38, 1, 1, 'e0b56c'); v.r(2, 38, 1, 1, 'e0b56c'); v.r(10, 40, 3, 11, 'd6a95e'); v.r(10, 39, 1, 1, 'd6a95e'); v.r(12, 39, 1, 1, 'd6a95e'); v.r(1, 49, 1, 1, 'ffffff'); v.r(10, 48, 2, 1, 'ff9a8a')
        for x in (1, 4, 7, 10): v.r(x, 42, 2, 1, 'e0b56c')
        for x in (3, 6, 9): v.r(x, 38 - hop, 1, 1, 'e0b56c')
        v.r(5, 47, 3, 4, '9c7436'); v.r(5, 41 - hop, 1, 1, '9c7436'); v.r(8, 41 - hop, 1, 1, '9c7436'); y = 32 - hop - (5 if k > 1 else 0); v.r(6, y, 1, 6, WOOD); fl = (f // 2 if i is None else i) % 2; v.r(7, y + fl, 2, 2, RED); v.r(9, y, 2, 2, RED)
    if lit and k: v.level = LIT; v.r(5, 47, 3, 3, 'ffd87a'); v.r(6, 46, 1, 1, 'ffe9a8'); v.level = OUT
    i = a.get('ball'); hop = at([3, 6, 9, 11, 12, 11, 9, 6, 3, 0, 3, 5, 6, 5, 3, 0, 2, 2, 0, 1, 0], i); k = 0 if i is None else i % 4
    v.disc(65, 45 - hop, 5.2, 'ffffff')
    for y in range(-5, 6):
        for x in range(-5, 6):
            if x * x + y * y < 28:
                t = math.asin(max(-1, min(1, (x + y * .35) / math.sqrt(28 - y * y))))              # upright stripes, turning as it bounces
                v.r(65 + x, 45 + y - hop, 1, 1, ('ff5b4d', 'ffffff', '3f8fe0', 'ffffff', 'ffc53d', 'ffffff')[int((t + 1.6 + k * .7) / .7) % 6] if y > -5 else 'ff5b4d')
    if lit: v.glow(6, 47, 9)

def flames(v, f, x0, w, y, tall, hot):                    # a small fire standing on row y
    v.level = LIT
    for x in range(x0, x0 + w):
        h = max(0, (tall + 2 * wave(9, f, x * 1.1) + 1.6 * wave(13, f, x * 2)) * (1.7 if hot else 1) * (1 - ((x - x0 - w / 2 + .5) / (w / 2 + .5)) ** 2))
        v.r(x, y - h, 1, h, F1); v.r(x, y - h * .72, 1, h * .72, F2); v.r(x, y - h * .45, 1, h * .45, F3); v.r(x, y - h * .2, 1, h * .2, F4)

def camp(v, f, a, lit):                                  # a tent by the lake
    k = v.stage; v.level = OUT; ground(v, ('557f3a', '5a7a3c', '8a7f42')[k], ('78ad52', '7da352', 'b5a55a')[k])
    outside(v, [(32, '3f86ad'), (38, ('68a348', '6f9a4a', 'a39a50')[k])], wet=1); hills(v, (18, 33, 20, '6f93a0', 13), (46, 33, 20, '5f8593', 11))
    v.r(5, 32, 62, 6, '3f86ad'); i = a.get('lake')
    for x in range(5, 67):
        for k, y in enumerate((33, 35, 37)):
            if (x + round(2 * wave(1, f, k)) + k * 5) % 12 < 4: v.r(x, y, 1, 1, '7ab6d2')
    patches(v, ['ffffff', 'ffd257', 'e06bb0'] if k == 0 else ['c9bc6e', 'dccf86'], (26, 0, 30)[v.stage], 16, 38, 50, 7, 5, 2)
    if i is not None and i < 14: t = i / 13; v.rows(23 + 6 * t, 29 - 13 * math.sin(math.pi * t), ['ff..t', 'fkfft', '.ff.t'] if t < .5 else ['t.ff.', 'tffkf', 't..ff'], {'f': 'c8d4dc', 't': '9fb0bb', 'k': '2a2320'}); v.r(23, 32, 3, 1, 'ffffff'); v.r(29, 33, 3, 1, 'ffffff')
    i = a.get('pines'); s = at(SWAY, i) / 2
    for x, y, h in ((30, 35, 16), (55, 36, 20), (66, 38, 29), (60, 38, 24)): fir(v, x, y, h, '2c5f45', '3a7a58', s)
    shed(v, i, ['3a7a58', '8a5a34'], 26, 50, 16, 19, 24, 5, 15)
    i = a.get('tent'); flap = 0 if i is None else [0, 1, 2, 3, 3, 3, 3, 2, 1, 2, 3, 3, 3, 2, 1, 0, 0, 0, 0, 0][i]
    for k in range(27): v.r(11 - k * .42, 21 + k, 1 + k * .84, 1, 'e8803a' if k % 9 else 'c9662a'); v.r(11 + k * .2, 21 + k, 1 + k * .22, 1, 'c9662a')
    for k in range(17): w = k * .42; v.level = LIT if lit else OUT; v.r(10.5 - w / 2 - flap * k / 34, 31 + k, 1 + w + flap * k / 17, 1, 'ffd87a' if lit else '4a3527'); v.level = OUT
    v.r(11, 18, 1, 4, '5a3a28')
    if flap > 1: v.level = LIT; v.r(8, 42, 1, 1, 'ffffff'); v.r(11, 42, 1, 1, 'ffffff'); v.level = OUT    # someone is in there
    mat(v, a, '3f5f9a', 'e0b04a', lambda x, y: '5578b8' if (x // 5) % 2 else None)
    i = a.get('fire'); hot = i is not None and i < 18
    for x, y, w in ((58, 47, 13), (60, 45, 9)): v.r(x, y, w, 2, '6a4128'); v.r(x, y, w, 1, '8a5a34')
    for k, x in enumerate((57, 61, 66, 70)): v.r(x, 48, 3, 3, '8f8f98' if k % 2 else 'a6a6b0')
    flames(v, f, 59, 11, 47, 8, hot); v.level = OUT
    if hot:
        v.level = LIT
        for k in range(12):
            q = (i + k * 2) % 11; v.r(64 + (rnd(k, 2) - .5) * q, 38 - q * 2, 1, 1, F3 if k % 2 else F4)
        v.level = OUT
    v.glow(64, 42, 25 if lit else 10)
    if lit: v.glow(10, 40, 14)

def hammock(v, f, a, lit):                               # a hammock between two trees
    k = v.stage; v.level = OUT; ground(v, ('5a9238', '5f8f3a', '8f8a44')[k], ('7cc04c', '82b850', 'bcae5e')[k])
    outside(v, [(35, ('76c450', '7fbf55', 'b0ae58')[k])]); hills(v, (20, 40, 22, ('8ad660', '93cf66', 'c6bd6c')[k], 8), (54, 40, 22, ('80cd56', '8ac75e', 'bcb562')[k], 9)); patches(v, ['ffffff', 'ffd257', 'f58aa8'] if k == 0 else ['dccf86', 'a59a4e'], (34, 0, 34)[k], 8, 32, 58, 10, 9, 2)
    v.r(26, 24, 9, 8, 'f4eee0'); v.r(33, 24, 2, 8, 'ddd4c0'); [v.r(25 - 0 + k, 23 - k, 11 - 2 * k, 1, 'c8553d') for k in range(5)]; v.level = LIT if lit else OUT; v.r(28, 26, 2, 3, 'ffd87a' if lit else '8ab4cc'); v.level = OUT
    P = (['5dad4c', '8bd36c', '43883f'], ['4f9a45', '79c25f', '37763a'], ['7a9a45', 'a3b85a', '5c7a38'])[v.stage]; i, j = a.get('treeL'), a.get('treeR'); s, q = at(SWAY, i) / 2, at(SWAY, j) / 2
    v.r(3, 18, 5, 30, '7a5236'); v.r(3, 18, 1, 30, '966a4a'); v.r(65, 18, 5, 30, '7a5236'); v.r(65, 18, 1, 30, '966a4a')
    leafball(v, -2, 7, 20, 15, P, 1, s); leafball(v, 5, 2, 17, 13, P, 2, s); leafball(v, 55, 7, 18, 14, P, 4, q); leafball(v, 53, 1, 16, 13, P, 5, q)
    if v.stage > 1: tufts(v, [(4, 10), (14, 6), (19, 11), (58, 6), (66, 10), (61, 16), (8, 18)], ['e0b040', 'f0c85a'], s, 6, 3, 5, 4); fall(v, f, ['e0b040', 'c9a03a'], 4, 5, 14, 60, 30, 1, 3, 4)          # the first yellow leaves
    shed(v, i, P[:2], 26, 0, 15, 22, 28, 5, 16); shed(v, j, P[:2], 26, 54, 15, 17, 28, 7, 16)
    k0 = a.get('lights')                                  # lights strung across
    for x in range(18, 57):
        y = 9 + 5 * math.sin((x - 18) / 38 * math.pi) + (0 if k0 is None else 2 * math.sin(k0 * 1.1 + x * .12) * max(0, 1 - k0 / 20)); v.r(x, y, 1, 1, '3a4a3a')
        if x % 6 == 0:
            k = x // 6; on = lit if k0 is None or k0 > 17 else (k0 - k) % 4 < 2; v.level = LIT if on else OUT; v.r(x, y + 1, 2, 2, ('ffd87a', 'ff9a6a', '9ce8b0', '9ccaff')[k % 4] if on else 'e6e0cc'); v.level = OUT
    i = a.get('grass')
    for k, x in enumerate(range(10, 63, 4)): o = 0 if i is None else round(1.5 * math.sin(i - k * .7)) if i < 18 else 0; G = ('5da24a', '5da24a', 'a3943e')[v.stage]; v.r(x + o, 40, 1, 2, G); v.r(x, 42, 1, 3, G); v.r(x + 1 + o, 41, 1, 1, ('ffffff', 'ffffff', 'e6d488')[v.stage] if k % 3 == 0 else G)
    if i is not None and i < 16: fr = at([0, 7, 12, 15, 12, 7, 0, 0], i % 8); v.rows(12 - i * .3, 42 - fr, ['.g.g', 'gkgk', 'gggg', 'g..g'], {'g': '3f9a4f', 'k': 'ffffff'})
    i = a.get('mat'); s = 0 if i is None else round(1.6 * math.sin(i * .9) * (1 - i / 20))              # the hammock itself
    for x in range(8, 65):
        y = 41 + 7 * math.sin((x - 8) / 56 * math.pi) ** .55 + s * math.sin((x - 8) / 56 * math.pi); v.r(x, y - 2, 1, 4, ('d8503f', 'fff3df', '3f8fb0', 'fff3df')[(x // 4) % 4]); v.r(x, y + 2, 1, 1, 'b08a50')
        if x % 5 == 0: v.r(x, y + 3, 1, 1, 'e8d8b0')
    for k in range(5): v.r(7 + k * .5, 38 + k * .8, 1, 1, 'e8d8b0'); v.r(65 - k * .5, 38 + k * .8, 1, 1, 'e8d8b0')
    i = a.get('lemonade'); hop = at(HOP, i)
    v.r(61, 47, 10, 2, 'c99a66'); v.r(62, 49, 1, 2, '8a5a34'); v.r(69, 49, 1, 2, '8a5a34'); v.r(63, 39 - hop, 6, 8, 'eaf4f4'); v.r(63, 41 - hop, 6, 6, 'ffe25a'); v.r(64, 43 - hop, 2, 2, 'ffffff'); v.r(67, 35 - hop, 1, 5, 'e0364f'); v.r(66, 35 - hop, 2, 1, 'e0364f'); v.disc(63.5, 39 - hop, 1.8, 'ffd23f')
    for k in range(0 if i is None else 5): v.r(63 + (k * 2) % 6, 46 - (i + k * 2) % 6, 1, 1, 'ffffff')
    if lit: v.glow(37, 13, 29)

# ---------------------------------------------------------------- autumn
TURN = ['a9b04a', 'c9c65c', '8a9a3e']                      # just turning
CROWNS = ((GREENS, GREENS, TURN), (TURN, Y, GREENS), (O, Rd, Y), (O, Rd, Y), None)      # the park's trees, month by month: green, turning, all colour, thinning, bare
def autumn(v, f, a, lit):                                # leaves coming down in the park
    n = v.stage; v.level = OUT; ground(v, ('6f7a3a', '7f6c38', '8a5a34', '8f5630', '7a5238')[n], ('92a04e', 'a68f4a', 'b57b45', 'bd7340', '9c7450')[n])
    outside(v, [(34, ('8aa04a', 'a39a44', 'b98b3e', 'b98b3e', '9a8456')[n])])
    for q, (x, h) in enumerate(((21, 7), (30, 11), (47, 12), (58, 9))): far_tree(v, x - 1, 33 - h - 2, 10, h, (['9cb866', 'b6cc80', '86a452'], ['cdbb62', 'dccd7e', 'b0a24e'], FAR, ['e0a062', 'eab87c', 'cc8a4e'] if q % 2 else None, None)[n], x)
    hills(v, (36, 41, 32, ('9db254', 'b5a850', 'c99a48', 'c4924a', 'ab9464')[n], 8))
    cols = ((GREENS[1], TURN[1], Y[1]), (TURN[1], Y[1], O[1]), (O[1], Rd[1], Y[1]), (O[1], Rd[1], Y[1]), (O[2], Rd[2], Y[2]))[n]; patches(v, cols, (0, 10, 30, 84, 100)[n], 6, 33, 60, 12, 6, 2); patches(v, cols, (0, 3, 9, 24, 20)[n], 3, 51, 64, 1, 7, 3)
    i = a.get('treeL'); s = at(SWAY, i) / 2; j = a.get('treeR'); z = at(SWAY, j) / 2; C = CROWNS[n]
    v.r(6, 22, 4, 26, BARK); v.r(6, 22, 1, 26, '7a4e34'); v.r(10, 25, 4, 2, BARK); v.r(13, 23, 3, 2, BARK); v.r(64, 22, 3, 26, BARK)
    if n > 2:                                             # you can see the branches again
        for x0, y0, x1, y1 in ((7, 23, 1, 13), (7, 23, 0, 18), (8, 22, 5, 5), (8, 22, 10, 3), (14, 23, 15, 7), (15, 23, 20, 6), (15, 23, 24, 12), (4, 17, 2, 8), (12, 24, 21, 17), (8, 12, 13, 5)): twig(v, x0, y0, x1, y1, BARK, s); twig(v, x0 + 1, y0, (x0 + x1) / 2 + 1, (y0 + y1) / 2, BARK, s / 2)
        for x0, y0, x1, y1 in ((65, 22, 58, 12), (65, 22, 57, 18), (65, 22, 61, 5), (65, 22, 66, 4), (66, 22, 69, 9), (66, 22, 70, 15), (61, 16, 56, 8)): twig(v, x0, y0, x1, y1, BARK, z); twig(v, x0 + 1, y0, (x0 + x1) / 2 + 1, (y0 + y1) / 2, BARK, z / 2)
        L = [(2, 12), (6, 5), (11, 3), (16, 7), (21, 6), (24, 12), (1, 18), (21, 17), (9, 11), (14, 13), (5, 20)]; Q = [(58, 12), (61, 5), (66, 4), (69, 9), (57, 18), (70, 15), (63, 12), (56, 8)]
        if n == 3: tufts(v, L, [C[0][0], C[1][1], C[2][1], C[1][0]], s, 3, 10, 6, 5); tufts(v, Q, [C[1][0], C[0][1], C[1][2]], z, 4, 9, 5, 5)
        else: tufts(v, L[::3], [Rd[0], O[2]], s, 3, 2, 3, 3); tufts(v, Q[::3], [O[2], Rd[0]], z, 4, 2, 3, 3)
    else: leafball(v, 0, 8, 17, 17, C[0], 1, s); leafball(v, 9, 4, 16, 14, C[1], 2, s); leafball(v, 0, 1, 15, 12, C[2], 3, s); leafball(v, 57, 9, 14, 17, C[1], 5, z); leafball(v, 55, 3, 14, 13, C[0], 4, z)
    fall(v, f, cols, (2, 7, 13, 24, 4)[n], 5, 12, 60, 36, 1, 3, 8, 2)
    shed(v, i, cols, (30, 36, 44, 44, 16)[n], 1, 12, 26, 34, 6, 17); shed(v, j, cols, (20, 26, 30, 30, 14)[n], 53, 14, 17, 32, 7, 17)
    i = a.get('squirrel'); k = 0 if i is None else [0, 2, 4, 6, 8, 9, 9, 9, 8, 9, 9, 8, 9, 9, 8, 6, 4, 2, 0, 0][i]; q = 0 if i is None else [0, 1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 0][i]
    pet(v, 1); v.rows(15 + k, 21 - q, ['.tt.....', 'tttt.e..', 'tt.tsss.', 'tt.ssks.', '.tssss..', '.tssba..', '..sss...', '..ssss..'], {'t': 'a8481c', 's': '74300f', 'k': 'ffffff', 'e': '74300f', 'b': 'f7dcb0', 'a': '3a2412'}); pet(v, 0)
    v.r(12, 29, 16, 2, '7a4e34'); v.r(12, 29, 16, 1, '96684a')
    mat(v, a, 'a33a2e', 'f0d9a8', lambda x, y: 'f0d9a8' if x % 9 == 0 else '7a2622' if x % 9 in (4, 5) or y == 47 else None)
    i = a.get('pile'); hop = 1 if i is not None and i < 12 and i % 2 else 0
    high = (3, 5, 8, 9, 10)[v.stage]
    for y in range(high):
        w = (7 if high < 6 else 5) + y
        for x in range(w): v.r(7 - w / 2 + x, 51 - high + y - hop, 1, 1, ((GREENS + TURN + Y), (TURN + Y + O), (O + Y + Rd), (O + Y + Rd), (O + Rd + ['8a5a34'] * 3))[v.stage][int(rnd(x, y, 5) * 9)])
    if i is not None:
        for k in range(26):
            q = i - k % 3
            if 0 <= q < 14: v.r(6 + (rnd(k, 2) - .5) * (4 + q * 1.5), 43 - 3.4 * q * (1 - q / 14) * (.5 + rnd(k, 4)) + (q * .4), 2, 1, (O[1], Rd[1], Y[1])[k % 3])
    i = a.get('pumpkin'); hop = at(HOP, i)
    pumpkin(v, 59, 40, 12, 10, hop, sq=0 if hop or i is None or i > 8 else .8, green=v.stage == 0)
    if lit:                                               # a park lamp
        v.r(50, 7, 1, 20, '2f3238'); v.level = LIT; v.r(48, 4, 5, 4, 'ffe9a8'); v.level = OUT; v.r(47, 3, 7, 1, '2f3238'); v.glow(50, 6, 26)
    else: v.r(50, 7, 1, 20, '2f3238'); v.r(48, 4, 5, 4, 'e6e0cc'); v.r(47, 3, 7, 1, '2f3238')

def farm(v, f, a, lit):                                  # the pumpkin patch
    n = v.stage; v.level = OUT; ground(v, '7a5230', 'a3713f')
    outside(v, [(33, ('8fa04a', 'a98a3f', '8f7a4a')[n])]); hills(v, (36, 40, 34, ('a9b356', 'c2a04c', 'a89060')[n], 9))
    for y in (35, 38, 41): [v.r(x, y, 3, 1, '8f7434') for x in range(6 + y % 2 * 3, 66, 7)]
    i = a.get('corn'); s = at(SWAY, i)
    for k, x in enumerate(range(52, 71, 4)):
        o = s * (.8 if k % 2 else .5) + (.6 * wave(1, f, k)); h = 22 + (k * 5) % 6
        for j in range(h): v.r(x + 1 + o * j / h, 46 - j, 1, 1, ('5f9a3a', '6f8f3a', 'a88a4a')[n])
        for j in range(4, h - 4, 5): v.r(x - 1 + o * j / h, 45 - j, 2, 1, ('82bd52', '8fae4e', 'cbb070')[n]); v.r(x + 2 + o * j / h, 43 - j, 2, 1, ('82bd52', '8fae4e', 'cbb070')[n])
        v.r(x + 2 + o * .5, 46 - h // 2 - 4, 2, 5, ('a9c45a', 'ffd257', 'b9803a')[n]); v.r(x + o, 45 - h, 3, 2, ('c9cf7a', 'd9b25a', '8f7040')[n])
    i = a.get('barn'); op = 0 if i is None else [1, 2, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 3, 2, 1, 0, 0, 0][i]
    v.r(1, 26, 20, 22, 'b23a30'); v.r(1, 26, 1, 22, 'cf5145'); [v.r(x, 27, 1, 21, '95302a') for x in range(5, 21, 4)]
    for k, w in enumerate((8, 12, 16, 18, 20, 22, 22)): v.r(11 - w / 2, 17 + k * 1.3, w, 2, '6b4a42' if k < 6 else '55393a')
    v.r(9, 21, 4, 4, 'ffffff'); v.r(10, 22, 2, 2, '4a2c2a')
    v.r(5, 33, 12, 15, 'ffffff'); v.level = LIT if lit and op else OUT; v.r(6, 34, 10, 14, 'ffcf7a' if lit and op else '3a2222'); v.level = OUT
    if op > 1: v.rows(8, 35, ['h....h', 'wwbbww', '.wwbb.', '.kwwk.', '.wwww.', '.pppp.', '.pkkp.'], {'h': 'd9c7a8', 'w': 'ffffff', 'b': '3a2a2a', 'k': '14151a', 'p': 'f5aebc'}); v.r(9, 42, 4, 6, 'ffffff'); v.r(10, 43, 2, 3, '3a2a2a')
    for x, w in ((6, 5 - op), (11 + op, 5 - op)):
        if w > 0: v.r(x, 34, w, 14, 'b23a30'); [v.r(x + min(j * w // 14, w - 1), 34 + j, 1, 1, 'ffffff') for j in range(14)]
    i = a.get('scarecrow'); s = at(SWAY, i) * .5; crow = i is not None and 3 < i < 17
    v.r(27, 20, 1, 14, '7a4e30'); v.r(22, 21 + (0 if s <= 0 else 1), 5, 2, '4a78a8'); v.r(29, 21 + (0 if s >= 0 else 1), 5, 2, '4a78a8'); v.r(20, 21 + (s > 0), 2, 1, 'e8c860'); v.r(34, 21 + (s < 0), 2, 1, 'e8c860'); v.r(25, 20, 5, 9, 'c8553d'); v.r(26, 20, 1, 9, 'e07a5a'); v.r(25, 25, 5, 1, 'e8c860')
    v.r(25 + s, 14, 5, 6, 'e8cf9a'); v.r(26 + s, 16, 1, 1, '2a2320'); v.r(28 + s, 16, 1, 1, '2a2320'); v.r(26 + s, 18, 3, 1, '8a3a28'); v.r(23 + s, 13, 9, 1, '8a5a34'); v.r(25 + s, 10, 5, 3, 'a06a3c'); v.r(25 + s, 12, 5, 1, RED)
    if crow: v.rows(29 + s, 6 - (i % 3 == 0), ['.kk..', 'okkk.', '.kkkk', '.k.k.'], {'k': '22242e', 'o': F2})
    mat(v, a, 'c9a468', 'e6cf9a', lambda x, y: 'a8834c' if (x * 3 + y * 5) % 7 == 0 else 'dcbf86' if (x + y) % 3 == 0 else None)
    i = a.get('pumpkins'); h = lambda k: at(HOP, i - k) if i is not None and i >= k else 0
    if n == 0: pumpkin(v, 59, 43, 7, 6, h(0), green=True); pumpkin(v, 66, 46, 5, 4, h(3), green=True); pumpkin(v, 1, 45, 7, 5, h(2), green=True)
    else: pumpkin(v, 58, 41, 9, 8, h(0)); pumpkin(v, 65, 44, 7, 6, h(3)); pumpkin(v, 0, 43, 9, 7, h(2))
    if n > 1: pumpkin(v, 63, 38, 7, 6, h(1)); pumpkin(v, 5, 45, 6, 5, h(4))                                      # the harvest is in
    if lit: v.glow(11, 38, 17)

def nook(v, f, a, lit):                                  # reading by the window
    ground(v, '6a452c', '8f6242')
    panel(v, [(5, '4f6f5c'), (39, '3a5344')]); v.r(5, 38, 62, 1, '6f927c')
    for x in range(8, 66, 5): v.r(x, 8 + x % 3, 1, 1, '5f8270'); v.r(x + 2, 40, 1, 10, '31473a')
    n = v.stage; C = ((GREENS, GREENS), (TURN, Y), (O, Rd), (None, Rd), (None, None))[n]; cols = ((TURN[1], Y[1]), (TURN[1], Y[1]), (O[1], Rd[1], Y[1]), (O[1], Rd[1], Y[1]), (O[2], Rd[2]))[n]
    def view():
        land(v, lambda: v.r(21, 27, 36, 8, ('8aa04a', 'a39a44', 'b98b3e', 'b98b3e', '9a8456')[n])); hills(v, (38, 32, 24, ('9db254', 'b5a850', 'c99a48', 'c4924a', 'ab9464')[n], 6)); patches(v, cols, (0, 4, 12, 30, 36)[n], 21, 26, 35, 7, 6, 2)
        far_tree(v, 20, 12, 12, 13, C[0], 3); far_tree(v, 48, 10, 11, 14, C[1], 5); n == 3 and tufts(v, [(22, 17), (26, 13), (30, 17)], [O[0], Y[1]], 0, 3, 6, 5, 4); fall(v, f, cols, (1, 4, 7, 14, 2)[n], 21, 9, 36, 24, 1, 2, 4)
    window(v, 19, 6, 40, 29, '8a5a34', view, bars=(1, 0), sill='a87248')
    i = a.get('books'); pull = 0 if i is None else [1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2, 1, 0, 0, 0, 0, 0, 0][i]      # one slides out
    v.r(0, 9, 17, 41, '6a4128'); v.r(0, 9, 17, 1, '8a5a34'); cols = ['c8553d', 'e0b04a', '4a78a8', '7a9a55', '8f5a8f', 'f0d9a8', '3f7f7a']
    for r0, y in enumerate((11, 21, 31, 41)):
        v.r(1, y, 15, 8, '3a2418'); x = 1; k = r0 * 3
        while x < 15:
            w = 2 + (k * 7) % 2; h = 6 + (k * 5) % 3
            if x + w > 16: break
            o = pull if (r0, x) in ((1, 6), (2, 9), (0, 9), (1, 5), (2, 8), (0, 8)) else 0
            v.r(x, y + 8 - h - (o and 1), w, h, cols[k % 7]); v.r(x, y + 9 - h - (o and 1), w, 1, 'f4e8d2')
            if o: v.r(x, y + 8, w, o - 1, cols[k % 7])
            x += w; k += 1
    if pull > 2 and i is not None: [v.r(3 + (k * 5 + i) % 12, 20 - (i - 2 + k * 3) % 12, 1, 1, 'fff1b0') for k in range(5)]
    i = a.get('picture'); s = at(SWAY, i) / 3            # a crooked picture of a fish
    for y in range(9): v.r(60 + s * (y - 4) / 3, 12 + y, 8, 1, GOLD if y in (0, 8) else 'bfe0ea'); v.r(60 + s * (y - 4) / 3, 12 + y, 1, 1, GOLD); v.r(67 + s * (y - 4) / 3, 12 + y, 1, 1, GOLD)
    v.rows(62, 15, ['.ff.f', 'fkfff', '.ff.f'] if i is None or i % 2 else ['.ff..', 'fkfff', '.ff..'], {'f': F2, 'k': '14151a'})
    i = a.get('lamp'); flick = i is not None and (i < 2 or 8 <= i < 16); on = lit != flick; s = 0 if i is None else round(at(SWAY, i) * .6)
    v.r(39, 5, 1, 2, '2f3238'); v.level = LIT if on else IN
    for k in range(4): v.r(38 - k + s, 6 + k, 3 + 2 * k, 1, 'ffd87a' if on else 'c8a868')
    if on: v.r(38 + s, 10, 3, 1, 'fff1b0')
    v.level = IN
    mat(v, a, 'b5673a', 'f0d9a8', lambda x, y: 'f0d9a8' if (x + 2 * abs(y - 47)) % 8 == 0 else '8f4a2a' if (x + 2 * abs(y - 47)) % 8 == 4 else None)
    i = a.get('tea'); hop = at(HOP, i)
    v.r(58, 45, 14, 2, '8a5a34'); v.r(59, 47, 1, 4, '6a4128'); v.r(70, 47, 1, 4, '6a4128')
    v.disc(63, 41 - hop, 4, 'e8eef0', 4); v.r(66, 39 - hop, 3, 1, 'e8eef0'); v.r(68, 38 - hop, 2, 1, 'e8eef0'); v.r(62, 36 - hop, 2, 1, '4a78a8'); v.r(60, 41 - hop, 6, 1, '4a78a8'); v.r(58, 39 - hop, 1, 4, 'e8eef0'); v.r(68, 42, 4, 3, 'ffffff'); v.r(69, 42, 2, 1, 'a8552a')
    steam(v, f, 68, 37 - hop, 3, more=0 if i is None else 5)
    if on: v.glow(39, 9, 34, False)

# ---------------------------------------------------------------- one more for each season
def pond(v, f, a, lit):                                  # by a frozen pond: thin ice, thick ice, thaw
    n = v.stage; v.level = OUT; ground(v, 'b9cbdc', 'eef5fb')
    outside(v, [(25, ('d6e0dd', 'dfe9f2', 'd0dbce')[n])]); hills(v, (14, 27, 16, ('cbd8d2', 'e9f1f8', 'c6d3bf')[n], 6), (56, 27, 20, ('dbe5e0', 'f3f8fc', 'd3dfcc')[n], 6)); patches(v, ['a3ad86', '8f9c70'], (26, 0, 48)[n], 5, 22, 62, 24, 4, 3); patches(v, ['8f9c70', '7d8a5e'], (8, 0, 16)[n], 3, 51, 64, 2, 6)
    i = a.get('firs'); s = at(SWAY, i) / 2; snow = ('dbe8ea', 'f4f8ff', None)[n]
    for x, y, h in ((10, 25, 11), (16, 24, 15), (22, 24, 10), (57, 24, 14), (63, 26, 20)): fir(v, x, y, h, o=s, snow=snow)
    shed(v, i, ['ffffff', 'e3edf6'], 34, 6, 10, 60, 16, 12, 16)
    v.disc(33, 33, 28, 'a9bfcd', 7.4); v.disc(33, 32.6, 27, ('a8d4e6', 'c4e4f0', 'b4dae8')[n], 6.8)                       # the ice
    if n != 1:                                            # open water
        for x, y, r, h in (((20, 34, 7, 2), (47, 30, 6, 1.6)) if n == 0 else ((18, 33, 8, 2.6), (46, 30, 8, 2), (31, 29, 5, 1.2))): v.disc(x, y, r, '5f9fc0', h); q = (f // 5 + int(x)) % 8; v.r(x - 4 + q, y, 2, 1, 'bfe2f0')
    for x, y, w in ((12, 30, 6), (24, 27, 8), (38, 28, 5), (53, 32, 5), (28, 31, 4)): v.r(x, y, w, 1, 'e6f5fb')
    i = a.get('ice')                                      # a crack runs across, and mends; a fish goes by underneath
    if i is not None:
        m = min(i * 3, 40) if i < 13 else 40 - (i - 12) * 6; pts = [(14 + k, 30 + round(1.5 * math.sin(k * .9) + math.sin(k * .37))) for k in range(max(0, m))]
        for x, y in pts: v.r(x, y, 1, 1, 'ffffff')
        if 2 < i < 18: v.rows(8 + i * 1.7, 32, ['..ff.f', 'fkffff', '..ff.f'] if i % 2 else ['..ff..', 'fkffff', '..ff..'], {'f': 'f0913a', 'k': '14151a'})
    i = a.get('duck'); t = 0 if i is None else i / 19; x = 24 + (0 if i is None else 9 * math.sin(2 * math.pi * t)); turn = i is not None and .25 < t < .75; flap = i is not None and i % 4 < 2
    art = ['.gg....', 'ogk....', '.ww...b', '.bbbbbb', '..bbbb.'] if not flap else ['.gg..b.', 'ogk.bb.', '.wwbb.b', '.bbbbbb', '..bbbb.']; y = 24 + (1 if i is None and wave(2, f) > .6 else 0)
    pet(v, 1); v.rows(x, y, [l[::-1] for l in art] if turn else art, {'g': '2f7d4f', 'k': '14151a', 'o': F2, 'w': 'ffffff', 'b': '8a6a50'}); v.r(x + 2, 29, 1, 1, F2); v.r(x + 4, 29, 1, 1, F2); pet(v, 0)
    if i is not None: [v.r(x + (7 if turn else -2) * -1 + 3 - k, 29 + k % 2, 1, 1, 'ffffff') for k in range(3)]
    i = a.get('tree'); s = at(SWAY, i) / 2; B, Bk = 'e9e6de', '4a4440'                                                     # a birch
    for x0, y0, x1, y1 in ((5, 22, 0, 12), (6, 18, 13, 9), (5, 14, 2, 4), (6, 12, 10, 3), (6, 24, 14, 17), (11, 12, 16, 11)): twig(v, x0, y0, x1, y1, '8a8078', s)
    v.r(4, 4, 4, 45, B); v.r(4, 4, 1, 45, 'ffffff'); v.r(7, 4, 1, 45, 'c4beb4'); [v.r(4 + (y * 3) % 3, y, 2, 1, Bk) for y in (8, 13, 19, 23, 30, 36, 41)]
    if n == 2: [v.r(x + s, y, 1, 1, '9fc46a') for x, y in ((0, 11), (2, 3), (10, 2), (13, 8), (14, 16), (16, 10), (9, 5), (1, 8))]
    if i is not None: shed(v, i, ['ffffff'] if n < 2 else ['9fc46a', 'ffffff'], 18, 0, 8, 16, 34, 3, 15)
    mat(v, a, '4d6f9c', 'f4e8d2', lambda x, y: 'f4e8d2' if (x + (y - 45)) % 9 == 0 else 'c23a3a' if (x - (y - 45)) % 9 == 4 else None)
    i = a.get('skates'); s = at(SWAY, i) * .7            # a signpost with a pair of skates on it
    v.r(64, 26, 3, 24, '7a4e30'); v.r(64, 26, 1, 24, '96684a'); v.r(57, 25, 15, 8, 'a06a42'); v.r(57, 25, 15, 1, ('c98a5c', 'ffffff', 'c98a5c')[n]); [v.rows(59 + k * 4, 27, FONT[ch], {'x': 'fff6dc'}) for k, ch in enumerate('ICE')]
    for k, x in enumerate((59, 66)): o = s * (1 if k else .8); v.r(x + 2 + o / 2, 33, 1, 4, 'f4e8d2'); v.r(x + o, 37, 3, 5, 'ffffff' if k == 0 else 'f58aa8'); v.r(x + o, 40, 5, 3, 'ffffff' if k == 0 else 'f58aa8'); v.r(x + o, 43, 5, 1, '5a3a28'); v.r(x - 1 + o, 44, 7, 1, 'c9d2da'); v.r(x + 1 + o, 38, 1, 2, 'c23a3a')
    i = a.get('lantern'); on = lit != (i is not None and 1 < i < 16)
    v.r(55, 42, 1, 2, '3b3e48') if False else None; v.r(0, 40, 8, 1, '3b3e48'); v.r(1, 38, 6, 2, '3b3e48'); v.r(3, 36, 2, 2, '3b3e48'); v.r(0, 49, 8, 2, '3b3e48'); v.level = LIT if on else OUT; v.r(1, 41, 6, 8, 'ffd87a' if on else 'b8ccd6'); v.r(3, 44 - (1 if on and wave(9, f) > 0 else 0), 2, 4, 'fff1b0' if on else 'f4e8d2'); v.level = OUT; v.r(0, 41, 1, 8, '3b3e48'); v.r(7, 41, 1, 8, '3b3e48')
    if n == 2: [v.rows(x, 46, ['.w.', 'www', '.g.', '.g.', 'gg.'], {'w': 'ffffff', 'g': '5da24a'}) for x in (9, 56)]
    if on: v.glow(4, 44, 16)

def greenhouse(v, f, a, lit):                            # glass all round, and everything growing
    n = v.stage; ground(v, '8f8678', 'b5ab9d'); v.level = OUT; outside(v, [(31, ('a4b162', '8cc860', '78bb50')[n])], y=3); hills(v, (18, 36, 20, ('b3be74', '9ccc6e', '8cc85e')[n], 8), (54, 36, 20, ('98a85a', '86c05c', '6fb14a')[n], 7))
    far_tree(v, 42, 19, 9, 10, (None, PINK, LEAF)[n], 5); v.level = IN; W0, W1 = 'f4f6f2', 'cfd6d2'
    v.r(5, 38, 62, 13, 'b5674a'); [v.r(x + (y // 3 % 2) * 3, y, 1, 2, '954f38') for y in range(38, 50, 3) for x in range(7, 66, 6)]; [v.r(5, y, 62, 1, '954f38') for y in (40, 43, 46, 49)]; v.r(5, 37, 62, 2, W0); v.r(5, 38, 62, 1, W1)
    for x in (5, 20, 35, 50, 65): v.r(x, 8, 2, 30, W0); v.r(x + 1, 8, 1, 30, W1)
    v.r(5, 24, 62, 1, W0)
    for x in range(4, 68): y = round(3 + 6 * (abs(x - 35.5) / 32) ** 2); v.g[:y, x] = 0; v.r(x, y, 1, 2, W0); v.r(x, y + 5, 1, 1, W1)
    for x in (20, 35, 50): v.r(x, 3, 2, 7, W0)
    i = a.get('vent'); up = at([1, 2, 3, 4, 4, 4, 4, 4, 4, 4, 4, 3, 2, 1, 0], i)                                         # a pane in the roof swings open
    for k in range(13): v.r(37 + k, 3 - round(up * k / 12), 1, 2, 'ffffff' if up else W0)
    G = ['4f9a45', '79c25f', '37763a']
    i = a.get('fern'); s = at(SWAY, i) * .8 + .5 * wave(1, f)              # a fern in a hanging pot
    v.r(27 + s * .2, 9, 1, 6, 'c9b48a'); v.r(24 + s * .7, 15, 7, 4, 'd9774a'); v.r(24 + s * .7, 15, 7, 1, 'eb9468')
    for k, (dx, ln) in enumerate(((-6, 5), (-4, 8), (-1, 6), (2, 9), (4, 7), (6, 5))):
        for j in range(ln - (2 if n == 0 else 0) + (2 if n > 1 else 0)): q = j / 9; v.r(27 + s * (.7 + q * .6) + dx * min(1, .35 + q * 1.4), 14 + (j * 1.2 if j > 1 else -j), 2, 1, G[(j + k) % 3])
    if i is not None: shed(v, i, ['bfe3f2'], 16, 21, 20, 13, 20, 4, 12)
    i = a.get('sprinkler')                                # the pipe under the roof rains on everything
    v.r(6, 11, 60, 1, '8a97a0'); [v.r(x, 12, 1, 1, '5f6b75') for x in range(11, 66, 9)]
    if i is not None and i < 18:
        for k in range(48):
            q = (i * 2 + k * 3) % 26
            if i * 2 > q - 2: v.r(8 + (k * 11) % 56 + (q % 3 == 0), 13 + q, 1, 2, c('bfe3f2', 200))
    mat(v, a, 'd9b25a', 'fff3df', lambda x, y: 'fff3df' if (x // 2 + y) % 6 == 0 else 'c99a3e' if (x // 2 - y) % 6 == 0 else None)
    i = a.get('shelf'); hp = lambda k: 0 if i is None or i < k else at(HOP, i - k)                                       # pots on a rack: sprouts, leaves, flowers
    v.r(0, 34, 15, 1, 'a87248'); v.r(0, 35, 15, 1, '7a5236'); v.r(0, 49, 15, 2, '7a5236'); v.r(0, 34, 1, 16, '7a5236'); v.r(14, 34, 1, 16, '7a5236')
    for k, (x, y) in enumerate(((1, 34), (6, 34), (11, 34), (2, 49), (8, 49))):
        y -= hp(k); w = 4; h = ((1, 2, 1, 2, 1), (4, 5, 3, 4, 3), (6, 7, 5, 5, 4))[n][k]; o = (1 if wave(1, f, k * 2) > .5 else 0) * (h > 3); v.r(x, y - 4, w, 4, ('d9774a', 'c9604a', 'e08a5a')[k % 3]); v.r(x, y - 4, w, 1, 'f0a070')
        for j in range(h): v.r(x + 1 + (o if j > 2 else 0), y - 5 - j, 1, 1, G[0]); j % 2 == 1 and v.r(x + (j // 2 % 2) * 2 + (o if j > 2 else 0), y - 5 - j, 2, 1, G[1])
        if n > 0 and (n > 1 or k % 2 == 0): v.rows(x + o, y - 7 - h, ['.p.', 'pyp', '.p.'], {'p': ('ff7a59', 'ffffff', 'e06bb0', 'ffc845', '9a7ae0')[k], 'y': 'ffd257' if k != 3 else 'd9722b'})
    i = a.get('tomatoes'); s = at(SWAY, i) * .7           # tomatoes up a cane
    v.r(59, 44, 12, 6, '8a5a34'); v.r(59, 44, 12, 1, 'a87248'); v.r(60, 43, 10, 1, '4a3020')
    for k, x in enumerate((61, 65, 69)):
        h = (5, 15, 23)[n] - k % 2 * 2; [v.r(x + s * j / 24, 42 - j, 1, 1, 'c9a46a') for j in range(23)]
        for j in range(h):
            o = s * j / 24; v.r(x + o + (1 if j % 4 < 2 else 0), 42 - j, 1, 1, G[0])
            if j % 3 == 1: v.r(x - 1 + o - (j % 2), 42 - j, 3 + j % 2, 2, G[1 + (j + k) % 2])
        for q, y in enumerate(range(39, 43 - h, -5)): n and v.disc(x + s * (42 - y) / 24 + (1 if q % 2 else -.5), y + .5 + (1 if i is not None and (i + q) % 3 == 0 and i < 14 else 0), 1.4, ('7cb84a', '8cc060', ('e0402f', 'f06a3a', 'e0402f')[q % 3])[n])
    i = a.get('butterfly'); butterfly(v, f, i, 57, 17)
    i = a.get('lamp'); on = lit != (i is not None and 1 < i < 16); v.r(13, 9, 1, 4, '4a5058'); v.level = LIT if on else IN; v.r(11, 13, 5, 1, '4a5058'); v.r(10, 14, 7, 2, 'ffd87a' if on else 'd8d2bc'); v.level = IN
    if on: v.glow(13, 16, 34, False)

def rooftop(v, f, a, lit):                               # up on the roof, the city all round
    n = v.stage; v.level = OUT; v.r(2, 51, 68, 3, '7d6f68'); v.r(2, 51, 68, 1, 'a39389'); outside(v, []); far = '8fa3b8'
    for x, w, h in ((5, 6, 15), (11, 5, 21), (16, 4, 13), (26, 6, 24), (32, 4, 17), (36, 6, 20), (42, 5, 26), (55, 5, 22), (60, 7, 17)): v.r(x, 45 - h, w, h, far)
    v.r(28, 18, 2, 3, far); v.r(29, 14, 1, 4, far); v.r(44, 16, 1, 3, far)
    i = a.get('city')
    for x, w, h in ((11, 5, 21), (26, 6, 24), (36, 6, 20), (42, 5, 26), (55, 5, 22), (60, 7, 17)):                      # far off, windows only show when they are lit
        for y in range(47 - h, 34, 3):
            for xx in range(x + 1, x + w - 1, 2):
                if (lit and rnd(xx, y, 3) > .7) if i is None or i > 18 else (xx // 2 + y // 3 + i) % 3 == 0: v.level = LIT; v.r(xx, y, 1, 1, 'ffe9b0'); v.level = OUT
    for k, (x, w, h, col) in enumerate(((5, 5, 11, '6f7f96'), (20, 7, 17, '7a6a80'), (31, 6, 13, '64788f'), (47, 8, 16, '7d6d74'), (58, 9, 13, '66788c'))):
        v.r(x, 45 - h, w, h, col); v.r(x, 45 - h, w, 1, 'a3b0c0')
        for y in range(47 - h, 40, 3):
            for xx in range(x + 1, x + w - 1, 2):
                on = (lit and rnd(xx, y) > .35) if i is None or i > 18 else (xx // 2 + y // 3 + i) % 3 == 0; v.level = LIT if on else OUT; v.r(xx, y, 1, 1, 'ffd98a' if on else '4f5d72')
    v.level = OUT
    if i is not None and 0 < i < 19:                      # and a little plane goes over
        x = -3 + i * 3.6; pet(v, 1); [v.r(x + dx, 13 + dy, 1, 1, col) for dy, l in enumerate(['w...r...', 'ww..rw..', 'wwwwwwbw', '...rr...']) for dx, ch in enumerate(l) if ch != '.' and 5 <= round(x + dx) <= 66 for col in [{'w': 'ffffff', 'r': 'd8503f', 'b': '4a78a8'}[ch]]]; pet(v, 0)
    i = a.get('tower')                                    # a water tower; it burps
    s = 0 if i is None or i > 12 else i % 2; v.r(12, 26, 1, 13, '5a4636'); v.r(20, 26, 1, 13, '5a4636'); v.r(16, 26, 1, 13, '4a392c'); [v.r(12 + k, 28 + k, 1, 1, '5a4636') for k in range(9)]; [v.r(20 - k, 28 + k, 1, 1, '5a4636') for k in range(9)]
    v.r(11 - s, 14, 11 + s, 12, 'a06a48'); [v.r(x - s, 14, 1, 12, '84523a') for x in (13, 16, 19)]; v.r(11 - s, 17, 11 + s, 1, '5f6670'); v.r(11 - s, 23, 11 + s, 1, '5f6670'); [v.r(16 - k * 1.2 - s, 9 + k, 1 + k * 2.4, 1, '6b7480') for k in range(5)]; v.r(10 - s, 26, 13, 1, '5a4636')
    if i is not None: [v.r(21 + q % 3, 24 + (q * 2 + i * 2) % 16, 1, 2, '9fd6ee') for q in range(6) if i > 1]
    v.r(5, 38, 62, 13, 'a8604a')                          # the parapet
    for y in range(39, 51, 3): v.r(5, y + 2, 62, 1, '8c4b3a'); [v.r(x + (y // 3 % 2) * 3, y, 1, 2, '8c4b3a') for x in range(6, 65, 6)]
    v.r(4, 36, 64, 2, 'd8ccbc'); v.r(4, 37, 64, 1, 'b5a898')
    i = a.get('pigeon'); hop = 0 if i is None else 0 if i in (0, 19) else 12 * math.sin(math.pi * i / 19); x = 29 - (0 if i is None else 6 * math.sin(2 * math.pi * i / 19)); fl = i is not None and i % 2
    pet(v, 1); v.rows(x, 31 - hop + (1 if i is None and wave(5, f) > .6 else 0), (['..gg.', '.ogkw', '..pwww', '..wwwd', '...ww.'] if not fl else ['w.gg.w', 'wogk.w', '.wpww.', '..wwdd', '......']), {'g': '5f6f80', 'k': 'f07a2a', 'p': 'a98ac8', 'w': 'dfe5ea', 'o': 'f2c12e', 'd': '8a94a0'})
    if hop < 1: v.r(x + 2, 35 + 0, 1, 1, 'e0708a'); v.r(x + 4, 35, 1, 1, 'e0708a')
    pet(v, 0)
    k0 = a.get('lights')                                  # bulbs from pole to pole
    v.r(1, 6, 1, 44, '4a5058'); v.r(70, 6, 1, 44, '4a5058')
    for x in range(1, 71):
        y = 6 + 5 * abs(math.sin((x - 1) / 69 * math.pi * 2)) + (0 if k0 is None else 1.5 * math.sin(k0 * 1.1 + x * .12) * max(0, 1 - k0 / 20)); v.r(x, y, 1, 1, '3a3f48')
        if x % 7 == 4: k = x // 7; on = lit if k0 is None or k0 > 17 else (k0 - k) % 4 < 2; v.level = LIT if on else OUT; v.r(x, y + 1, 2, 2, 'ffd87a' if on else 'eee6cf'); v.level = OUT
    mat(v, a, '3f8f8a', 'fff3df', lambda x, y: 'fff3df' if (x + y // 2 * 3) % 9 < 1 else 'f2a65a' if (x + y // 2 * 3) % 9 == 5 else None)
    i = a.get('sunflowers'); s = at(SWAY, i)              # they come up, open, and hang their heads
    v.r(0, 43, 13, 8, '8a5a34'); v.r(0, 43, 13, 1, 'a87248'); v.r(0, 47, 13, 1, '6d4427')
    for k, (x, h) in enumerate(((2, 12), (6, 17), (10, 10))):
        h = round(h * (.4, .85, 1)[n]); o = s * .6 + (1 if wave(1, f, k * 2) > .6 else 0)
        for j in range(h): v.r(x + o * j / h, 42 - j, 1, 1, '4f9a45'); j % 4 == 2 and v.r(x + o * j / h + (1 if j % 8 == 2 else -2), 42 - j, 2, 1, '79c25f')
        if n == 0: v.r(x + o - 1, 41 - h, 3, 2, '79c25f')
        else: v.rows(x + o - 2, 38 - h + (2 if n > 1 else 0), ['.yyy.', 'ybbby', 'ybbby', 'ybbby', '.yyy.'], {'y': ('ffd23f', 'e8b030')[n - 1], 'b': '6b4020'})
    if i is not None: shed(v, i, ['ffd23f'] if n else ['79c25f'], 16, 0, 24, 13, 22, 3, 14)
    i = a.get('radio'); hop = 0 if i is None or i > 17 else (i // 2) % 2                                               # a radio on a crate
    v.r(59, 44, 13, 6, 'b9854f'); v.r(59, 46, 13, 1, '8f6238'); v.r(59, 48, 13, 1, '8f6238'); v.r(60, 36 - hop, 11, 8, 'd8503f'); v.r(60, 36 - hop, 11, 1, 'f07a68'); v.disc(63.4, 40.5 - hop, 2.4, '3a3438'); v.disc(63.4, 40.5 - hop, 1.2, '6b6068' if not hop else 'a89aa4'); v.r(67, 38 - hop, 3, 2, 'fff1b0'); v.r(67, 41 - hop, 1, 1, 'f4e8d2'); v.r(69, 41 - hop, 1, 1, 'f4e8d2'); [v.r(68 + k * .4, 35 - k - hop, 1, 1, 'c9d2da') for k in range(8)]
    if i is not None:
        for k in range(4):
            q = i - k * 4
            if 0 <= q < 11: v.rows(62 + (k * 3) % 7 + (q // 2) % 2, 33 - q * 1.7, ['.nn', '.n.', 'nn.'], {'n': ('ffffff', 'ffd257', '9ce8b0', '9ccaff')[k]})
    if lit: v.glow(37, 38, 34, top=36)

def train(v, f, a, lit):                                 # a window seat, the country going by
    n = v.stage; ground(v, '4a2f26', '6b4636'); panel(v, [(5, '6f3f34'), (36, '5a3029')]); q0 = f / N
    LANDS = (('9db254', '8aa04a', '7c9142'), ('c9a04e', 'b98b3e', 'a37a34'), ('ab9464', '9a8456', '857049'))[n]; CR = ((GREENS, TURN, GREENS), (O, Rd, Y), (None, Rd, None))[n]
    def view():
        roll = lambda speed, x, span: (x - q0 * speed) % span + 9 - 14                                                  # every layer goes round a whole number of times in the loop
        land(v, lambda: [v.r(x, 27 - 2.5 * math.sin((x + q0 * 40) / 40 * 2 * math.pi) - 1.2 * math.sin((x + q0 * 40) / 20 * 2 * math.pi), 1, 12, LANDS[0]) for x in range(9, 62)])
        for k in range(4): x = roll(80, k * 20, 80); far_tree(v, round(x), 19 + k % 3, 8 + k % 2, 8, CR[k % 3], k) if x < 62 else None
        x = roll(80, 68, 80); v.r(x, 26, 6, 4, 'f4eee0'); [v.r(x + k, 23 + 2 - k, 6 - 2 * k, 1, 'a8483a') for k in range(3)]; v.level = LIT if lit else OUT; v.r(x + 2, 27, 1, 2, 'ffd87a' if lit else '6f8a9a'); v.level = OUT
        land(v, lambda: v.r(9, 30, 53, 6, LANDS[1])); land(v, lambda: [v.r(roll(160, k * 11, 88) if False else (k * 16 - q0 * 160) % 80 + 2, 32, 7, 1, LANDS[2]) for k in range(5)])
        for k in range(2): x = (k * 80 + 40 - q0 * 160) % 160 - 20; v.r(x, 9, 1, 26, '5a4636'); v.r(x - 2, 12, 5, 1, '5a4636'); v.r(x - 2, 15, 5, 1, '5a4636')
    window(v, 9, 6, 53, 29, 'c9924e', view, bars=(0, 0), sill='e0b070')
    for x, y in ((11, 8), (12, 8), (11, 9), (59, 8), (58, 8), (59, 9), (11, 32), (12, 32), (11, 31), (59, 32), (58, 32), (59, 31)): v.r(x, y, 1, 1, 'c9924e')
    v.r(9, 6, 53, 1, 'e0b070'); v.r(5, 36, 62, 1, '8a5646'); [v.r(x, 38, 1, 8, '4c2822') for x in range(8, 66, 6)]
    i = a.get('view')                                     # a tunnel
    if i is not None:
        x0, x1 = max(11, 62 - i * 13), min(60, 60 - max(0, i - 15) * 13)
        if x1 > x0: v.r(x0, 8, x1 - x0, 25, '1b181c'); [v.r(x, 8 + (x * 7) % 5, 1, 20, '26222a') for x in range(x0, x1) if (x + i * 5) % 9 == 0]; [v.r(x, 17, 4, 2, 'ffd87a') for k in range(3) for x in [(k * 24 - i * 9) % 72] if x0 <= x < x1 - 4]
    for x in (4, 63):                                     # curtains
        i = a.get('curtains'); s = at(SWAY, i) * .7
        for y in range(6, 35): o = round(s * (y - 6) / 28); [v.r(x + k, y, 1, 1, ('3f6f5f', '4f8a76', '3a6456', '4f8a76', '35594d')[(k + o) % 5]) for k in range(5)]
        v.r(x, 26, 5, 1, GOLD)
    v.r(3, 4, 66, 2, 'c9924e'); v.r(3, 4, 66, 1, 'e0b070'); v.r(6, 1, 60, 1, 'c9924e'); [v.r(x, 1, 1, 3, 'c9924e') for x in (6, 26, 46, 65)]          # the rack
    i = a.get('rack'); hop = at(HOP, i) * .5; v.r(12, 3 - hop, 11, 1, '6b4a34'); v.r(14, 0 - hop, 7, 3, '8a6248'); v.r(14, 2 - hop, 7, 1, 'c23a34'); v.r(50, 0 - hop, 11, 4, '4a78a8'); v.r(50, 1 - hop, 11, 1, '6f9ac8')
    mat(v, a, '7a2f3a', 'e0b070', lambda x, y: 'a8485a' if (x + (y - 45) * 2) % 8 == 0 or (x - (y - 45) * 2) % 8 == 0 else None)
    i = a.get('case'); up = at([1, 2, 3, 4, 5, 5, 5, 5, 5, 5, 5, 5, 4, 3, 1, 0], i)                                      # a suitcase; what has he packed?
    v.r(0, 40, 13, 10, '9a6434'); v.r(0, 45, 13, 1, '6d4427'); v.r(2, 40, 1, 10, 'c98a50'); v.r(10, 40, 1, 10, 'c98a50')
    if up > 1: v.rows(2, 40 - up, ['.f...f...', 'ffo.fff.m', 'fkfoffwmm', '.f...f.mm', '.........'][:up], {'f': F2, 'k': '14151a', 'o': 'f2b93b', 'w': 'c9ced6', 'm': 'f58aa8'}); v.r(1, 37 - up, 12, 2, 'b87a44')
    v.r(0, 38 - up, 13, 2, 'b87a44'); v.r(0, 38 - up, 13, 1, 'd09a62'); v.r(5, 36 - up, 3, 1, '5a3a28'); v.r(4, 37 - up, 1, 1, '5a3a28'); v.r(8, 37 - up, 1, 1, '5a3a28'); v.r(4, 47, 4, 2, 'e8dcc0'); v.r(5, 47, 2, 1, 'c23a34')
    i = a.get('lamp'); on = lit != (i is not None and (i < 2 or 6 <= i < 16)); jig = 1 if wave(20, f) > .2 else 0
    v.r(58, 44, 14, 2, '8a5a34'); v.r(58, 44, 14, 1, 'b87a44'); v.r(70, 46, 1, 5, '5a3a28'); v.r(59, 46, 1, 5, '5a3a28')
    v.r(68, 39, 1, 5, GOLD); v.r(67, 43, 3, 1, GOLD); v.level = LIT if on else IN; [v.r(67 - k * .7, 33 + k, 3 + k * 1.4, 1, 'ffd87a' if on else 'c8a868') for k in range(6)]; v.level = IN
    i = a.get('cup'); hop = at(HOP, i); v.r(59, 43, 8, 1, 'f4e8d2'); v.r(60, 39 - hop - jig, 5, 4, 'f4e8d2'); v.r(65, 40 - hop - jig, 2, 2, 'f4e8d2'); v.r(60, 39 - hop - jig, 5, 1, '8a4a2a'); v.r(60, 41 - hop - jig, 5, 1, '3f6f5f'); steam(v, f, 60, 37 - hop, 2, more=0 if i is None else 5)
    if on: v.glow(68, 36, 26, False)

# ---------------------------------------------------------------- the list. where: 'out' in the open (he gets an umbrella), 'in' under a roof or indoors. moves: as MOVING in rooms.py. windy: things a gust moves.
LENS = dict(ball=21, pumpkin=12, mug=20, lemonade=14, tea=14, cup=14)
# stages: how many the season has here. moon: which of its two places in the sky is clear of the room (see sky.py).
def S(title, season, where, draw, hat, moves, windy, stages=3, moon=0, **areas): return dict(title=title, season=season, stages=stages, moon=moon, where=where, draw=draw, hat=hat, areas=areas, moves=moves, windy=windy, len={k: LENS.get(k, 20) for k in areas})
MAT = [(0, 45, 72, 9)]
SEASONS = dict(
    winter=S('Snowy window', 'winter', 'in', winter, 'scarf', dict(mug=None), (), curtains=[(5, 0, 62, 51)], snowman=[(18, 14, 11, 17)], lamp=[(2, 18, 11, 32)], mat=MAT, mug=[(58, 31, 14, 20)]),
    cabin=S('Log cabin', 'winter', 'out', cabin, 'scarf', dict(cabin=(14, 0, 9, 13)), ('firs',), firs=[(5, 0, 67, 51)], fox=[(22, 20, 8, 12)], cabin=[(0, 10, 22, 39)], mat=MAT, sled=[(55, 32, 17, 19)]),
    stove=S('Wood stove', 'winter', 'in', stove, 'scarf', dict(stove=None, kettle=(2, 6, 14, 17), lights=None), (), lights=[(5, 0, 62, 51)], logs=[(56, 35, 16, 16)], skis=[(58, 9, 10, 26)], mat=MAT, stove=[(0, 23, 17, 28)], kettle=[(0, 9, 16, 14)]),
    pond=S('Frozen pond', 'winter', 'out', pond, 'scarf', dict(duck=None, lantern=None), ('tree', 'firs'), firs=[(5, 0, 67, 51)], ice=[(5, 26, 58, 14)], tree=[(0, 2, 15, 34)], duck=[(21, 22, 12, 9)], mat=MAT, skates=[(56, 25, 16, 21)], lantern=[(0, 36, 9, 15)]),
    spring=S('Cherry tree', 'spring', 'out', spring, None, dict(tulips=None, butterfly=(56, 17, 16, 18), bird=None), ('tree', 'tulips'), 5, moon=1, fence=[(0, 30, 70, 16)], tree=[(0, 0, 31, 23), (6, 20, 9, 28)], bird=[(25, 24, 8, 7)], butterfly=[(56, 17, 16, 18)], mat=MAT, tulips=[(58, 34, 14, 17)]),
    porch=S('Front porch', 'spring', 'in', porch, None, dict(chime=None, basket=None, bird=None), ('chime', 'basket'), bird=[(0, 0, 72, 51)], chime=[(51, 9, 12, 13)], basket=[(10, 9, 17, 14)], mat=MAT, boots=[(0, 36, 14, 15)], can=[(54, 36, 18, 15)]),
    sill=S('Windowsill', 'spring', 'in', sill, None, dict(jar=None, curtains=(6, 5, 60, 20), sprouts=None, daisies=None), (), moon=1, curtains=[(5, 0, 62, 51)], sprouts=[(0, 28, 14, 23)], jar=[(58, 25, 13, 7)], daisies=[(58, 31, 14, 20)], mat=[(13, 45, 46, 9), (0, 51, 72, 3)]),
    greenhouse=S('Greenhouse', 'spring', 'in', greenhouse, None, dict(butterfly=(47, 8, 20, 18), fern=None), (), moon=1, sprinkler=[(0, 0, 72, 51)], vent=[(36, 0, 16, 9)], lamp=[(9, 10, 9, 7)], fern=[(19, 9, 17, 19)], butterfly=[(51, 11, 13, 12)], mat=MAT, shelf=[(0, 20, 16, 31)], tomatoes=[(58, 19, 14, 32)]),
    summer=S('Beach', 'summer', 'out', summer, None, dict(boat=None, palm=(0, 0, 23, 47), castle=None, ball=None), ('palm',), moon=1, sea=[(5, 25, 62, 26)], boat=[(23, 18, 12, 9)], palm=[(0, 0, 17, 47), (13, 4, 12, 15)], mat=MAT, castle=[(0, 31, 13, 20)], ball=[(59, 38, 13, 13)]),
    camp=S('Campsite', 'summer', 'out', camp, None, dict(fire=None), ('pines',), lake=[(0, 15, 72, 36)], pines=[(49, 8, 23, 30)], tent=[(0, 17, 23, 34)], mat=MAT, fire=[(55, 32, 17, 19)]),
    hammock=S('Hammock', 'summer', 'out', hammock, None, dict(), ('treeL', 'treeR', 'mat'), grass=[(0, 18, 72, 33)], lights=[(15, 7, 42, 12)], treeL=[(0, 0, 23, 48)], treeR=[(52, 0, 20, 45)], mat=[(8, 36, 56, 18), (0, 51, 72, 3)], lemonade=[(60, 34, 12, 17)]),
    rooftop=S('City rooftop', 'summer', 'out', rooftop, None, dict(pigeon=None), ('sunflowers',), city=[(5, 0, 62, 51)], lights=[(0, 4, 72, 11), (0, 4, 3, 40), (68, 4, 4, 40)], tower=[(9, 8, 15, 31)], pigeon=[(27, 29, 10, 8)], mat=MAT, sunflowers=[(0, 19, 14, 32)], radio=[(58, 26, 14, 25)]),
    autumn=S('Park', 'autumn', 'out', autumn, None, dict(), ('treeL', 'treeR', 'pile'), 5, pile=[(5, 0, 62, 51), (0, 41, 14, 10)], treeR=[(54, 0, 18, 48)], treeL=[(0, 0, 25, 41)], squirrel=[(14, 20, 15, 11)], mat=[(14, 45, 58, 9), (0, 51, 72, 3)], pumpkin=[(58, 36, 14, 15)]),
    farm=S('Pumpkin patch', 'autumn', 'out', farm, None, dict(corn=None), ('corn', 'scarecrow'), moon=1, corn=[(5, 14, 67, 37)], scarecrow=[(19, 9, 18, 26)], barn=[(0, 15, 22, 35)], mat=MAT, pumpkins=[(57, 39, 15, 12), (0, 41, 10, 10)]),
    nook=S('Reading nook', 'autumn', 'in', nook, None, dict(tea=None), (), 5, moon=1, lamp=[(5, 0, 62, 51)], books=[(0, 8, 18, 43)], picture=[(59, 11, 10, 11)], mat=[(16, 45, 56, 9), (0, 51, 72, 3)], tea=[(56, 30, 16, 21)]),
    train=S('Train window', 'autumn', 'in', train, None, dict(cup=None), (), curtains=[(3, 4, 66, 47)], view=[(9, 19, 53, 16)], rack=[(3, 0, 66, 6)], mat=MAT, case=[(0, 34, 14, 17)], lamp=[(65, 31, 7, 13)], cup=[(57, 33, 9, 14)]),
)

def season_room(key, f, a={}, lit=False, stage=None):
    v = Canvas(stage=SEASONS[key]['stages'] // 2 if stage is None else stage); SEASONS[key]['draw'](v, f % N, a, lit); return v.g
