# The holiday rooms, and the drawing tools (the everyday rooms are in seasons.py). Each scene is a function that draws its room on a 72x54 grid of flat colour blocks for drawing f (0..79, a 10 s loop
# that only uses whole cycles, so it repeats exactly). In a: the things in the room that were clicked, name -> how many drawings ago.
# The cat is a separate layer (cat.py) laid on top. He covers x 12-50, y 29-48 and, with his head, x 32-63, y 17-39.
import math
import numpy as np
W, H, N = 72, 54, 80

def c(h, al=255): return tuple(int(h[i:i + 2], 16) * al // 255 for i in (0, 2, 4)) + (al,)
BRICK, BRICK2, MORTAR, SOOT = c('9c4a35'), c('843b2b'), c('6b2f24'), c('35160f')
WOOD, WOODL = c('6e3f22'), c('8f5630')
PINE, PINEL = c('2c6b3c'), c('3d8a4e')
RED, REDD, CREAM, GOLD = c('cf3434'), c('a32529'), c('f4e8d2'), c('f2b93b')
GREEN, GREEND = c('2f7d4f'), c('1f5b39')
STONE, STONEL = c('8f867b'), c('b5ab9d')
F1, F2, F3, F4 = c('d8401f'), c('f5822a'), c('ffc53d'), c('fff1b0')
BULBS = [c('ff5b4d'), c('ffd257'), c('5fd97a'), c('62a8ff')]
wave = lambda k, f, p=0.: math.sin(2 * math.pi * (k * f / N) + p)
rnd = lambda *k: (math.sin(sum(v * m for v, m in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1

# Everyday rooms change with the weather and the hour, so each block's alpha says what it is: OUT is out in the weather, IN is under a roof, LIT glows
# by itself and never darkens; DIM_OUT and DIM_IN are at the edge of some lamplight and darken half as much. SKY (clear) is where the sky shows. Holiday rooms are all IN.
# LAND is out in the weather too, but bare ground: grass, fields, far hills. Snow gathers on it. LAND_DIM and LAND_LIT are the same by lamplight.
IN, LIT, OUT, DIM_OUT, DIM_IN, SKY = 255, 254, 253, 252, 251, (0, 0, 2, 0)
LAND, LAND_DIM, LAND_LIT = 249, 248, 247
# PET is OUT, but alive (or a snowman): no snow settles on it, or you could not tell what it is.
PET = 250
def pet(v, on): v.level = PET if on and v.level == OUT else OUT if not on and v.level == PET else v.level

class Canvas:
    def __init__(self, level=IN, stage=1): self.g = np.zeros((H, W, 4), np.uint8); self.level = level; self.stage = stage      # stage: how far on in its season an everyday room is
    def sky(self, x, y, w, h): self.g[y:y + h, x:x + w] = SKY
    def glow(self, cx, cy, rad, out=True, top=0):                         # lamplight: what it falls on keeps its daytime colour
        for y in range(top, H):
            for x in range(W):
                d = math.hypot(x - cx, y - cy) / rad
                q = self.g[y, x, 3]
                if d < 1 and (q == IN or (out and q in (OUT, PET))): self.g[y, x, 3] = LIT if d < .68 else DIM_IN if q == IN else DIM_OUT
                if d < 1 and out and q == LAND: self.g[y, x, 3] = LAND_LIT if d < .68 else LAND_DIM
    def r(self, x, y, w, h, col):
        x, y, w, h = (int(round(v)) for v in (x, y, w, h))
        col = c(col) if isinstance(col, str) else col; at = self.g[max(y, 0):max(y + h, 0), max(x, 0):max(x + w, 0)]
        if col[3] == 255: at[...] = col[:3] + (self.level,)
        elif col[3] == 0: at[...] = col
        else:                                             # thin colours (steam, smoke) let what is behind show; against the sky they are there or not
            thin = np.uint8(np.array(col) + at.astype(int) * (255 - col[3]) // 255); solid = at[..., 3] >= LAND_LIT; thin[solid, 3] = at[solid, 3]; s = (at == SKY).all(-1)
            thin[s] = tuple(v * 255 // col[3] for v in col[:3]) + (self.level,) if col[3] > 110 else SKY; at[...] = thin
    def rows(self, x, y, art, pal):
        x, y = int(round(x)), int(round(y))
        for j, line in enumerate(art):
            for i, ch in enumerate(line):
                if ch in pal and 0 <= y + j < H and 0 <= x + i < W: self.g[y + j, x + i] = (c(pal[ch]) if isinstance(pal[ch], str) else pal[ch])[:3] + (self.level,)
    def disc(self, cx, cy, rad, col, ry=None):
        ry = ry or rad
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            k = 1 - ((y - cy) / ry) ** 2
            if k > 0:
                x0, x1 = round(cx - rad * math.sqrt(k)), round(cx + rad * math.sqrt(k))
                self.r(x0, y, x1 - x0, 1, col)
    def inside(self, x, y, w, h, was, col):              # a dot that only shows against one of the colours in was
        x, y = int(round(x)), int(round(y))
        for j in range(y, y + h):
            for i in range(x, x + w):
                if 0 <= i < W and 0 <= j < H and tuple(self.g[j, i]) in was: self.g[j, i] = c(col) if isinstance(col, str) else col

# ---------------------------------------------------------------- shared pieces
HOP = [2, 4, 4, 2, 0, 1, 2, 1, 0, 1, 0]
SWAY = [2, 3, 3, 1, -1, -2, -2, -1, 1, 2, 2, 1, 0, -1, -1, 0, 1, 1, 0, 0]
CURL = [1, 2, 2, 1, 2, 1, 2, 2, 1, 2, 1, 1, 2, 1, 1, 0, 1, 0, 0, 0]
at = lambda lst, i: 0 if i is None or i >= len(lst) else lst[i]

def land(v, draw):                                        # whatever this draws out of doors is bare ground
    was = v.level; v.level = LAND if was == OUT else was; draw(); v.level = was

def ground(v, col, light): land(v, lambda: (v.r(2, 51, 68, 3, col), v.r(2, 51, 68, 1, light)))

def panel(v, bands, x=5, y=5, w=62, h=46):               # the backdrop: flat bands of colour, stepped top corners
    for y0, col in bands: v.r(x, y0, w, y + h - y0, col)
    for j, k in enumerate((4, 2, 1, 1)): v.g[y + j, x:x + k] = 0; v.g[y + j, x + w - k:x + w] = 0

def mat(v, a, base, trim, spot):                          # what he lies on; its right corner lifts when clicked
    v.r(5, 45, 62, 6, base); v.r(5, 50, 62, 1, trim)
    for y in range(45, 50):
        for x in range(5, 67):
            s = spot(x, y)
            if s: v.r(x, y, 1, 1, s)
    k = at(CURL, a.get('mat'))
    if k: v.r(65, 45 - k, 4, 3 + k, base); v.r(66, 45 - 2 * k, 4, 1 + k, base); v.r(66, 44 - 2 * k, 4, 1, trim)

def fall(v, f, cols, n, x0, y0, w, h, turns=1, sway=2., seed=0, size=1):       # drifting snow, petals, leaves, confetti
    for i in range(n):
        p = (f / N * (turns + i % 2) + rnd(i, seed)) % 1
        x = x0 + rnd(i, seed, 1) * w + sway * wave(1 + i % 3, f, i); y = y0 + p * h
        if x0 <= x <= x0 + w - size: v.r(int(x), int(y), size, 1, cols[i % len(cols)])

def shed(v, i, cols, n, x0, y0, w, h, seed=9, life=14):  # a one-off shower of the same, i drawings after a click
    if i is None: return
    for k in range(n):
        q = i - k % 5
        if 0 <= q < life:
            y = y0 + rnd(k, seed) * 5 + q * h / life
            if y < y0 + h: v.r(int(x0 + rnd(k, seed, 2) * w + (1 if (q + k) % 4 > 1 else 0)), int(y), 1, 1, cols[k % len(cols)])

def cloud(v, x, y, col, low, big=1):
    art = ['...www....', '.wwwwwww..', 'wwwwwwwwww', '.ssssssss.'] if big else ['..ww..', 'wwwwww', '.ssss.']
    v.rows(x, y, art, {'w': col, 's': low})

def firework(v, cx, cy, p, cols, rad, y1=44):            # p 0..1: up it goes, opens, fades
    if p < 0 or p >= 1: return
    if p < .28:
        y = y1 + (cy - y1) * (p / .28); v.r(cx, y, 1, 2, F3); v.r(cx, y + 2, 1, 1, F1); return
    q = (p - .28) / .72; out = rad * (1 - (1 - q) ** 2.2)
    if q < .12: v.r(cx - 1, cy - 1, 3, 3, F4)
    for k in range(12):
        s, co = math.sin(k * math.pi / 6), math.cos(k * math.pi / 6)
        for t, on in ((1., q < .92), (.68, q < .72), (.36, q < .45)):
            if on and not (q > .7 and (k + int(q * 30)) % 2): v.r(cx + co * out * t, cy + s * out * t + q * q * 2, 1, 1, cols[k % len(cols)] if t == 1. else cols[(k + 1) % len(cols)])

def leafball(v, x, y, w, h, cols, seed=0, dx=0.):       # a tree crown: overlapping blobs with lighter and darker clumps
    v.disc(x + w / 2 + dx, y + h / 2, w / 2, cols[0], h / 2)
    for k in range(int(w * h / 14)):
        ang, d = rnd(k, seed) * 6.28, rnd(k, seed, 3) ** .6 * .82
        v.r(x + w / 2 + math.cos(ang) * d * w / 2 + dx - 1, y + h / 2 + math.sin(ang) * d * h / 2, 2 + k % 2, 1, cols[1] if math.sin(ang) < .1 else cols[2])

def steam(v, f, x, y, n=3, col='e9eef2', more=0):
    for k in range(n + more):
        p = (f / N * 4 + k / (n + more)) % 1
        v.r(x + (1 if (int(p * 8) + k) % 4 > 1 else 0) + k % 2 * 2, y - p * (6 + more), 1, 1, c(col, int(210 * (1 - p))))

def tulip(v, x, y, h, col, dark, lean=0):
    for k in range(h): v.r(x + 1 + lean * k / h, y - k, 1, 1, GREEN)
    v.r(x + 2, y - 2, 1, 2, GREEN); v.rows(x + lean, y - h - 3, ['c.c', 'ccc', 'ccc', '.d.'], {'c': col, 'd': dark})

O = ['d9722b', 'f09a3e', 'b4501f']; Y = ['e0a02c', 'f6c654', 'b97a1c']; Rd = ['b8402a', 'd9603a', '8f2c22']; FAR = ['eebb78', 'f6cc90', 'e2a662']

def pumpkin(v, x, y, w, h, hop=0, face=None, lit='ffd257', sq=0, green=False):
    A, B, C = ('7f9a3c', 'a3b856', '5f7a2c') if green else ('e0731f', 'f28d33', 'b9560f'); v.disc(x + w / 2, y + h / 2 - hop, w / 2 + sq, A, h / 2); v.disc(x + w / 2, y + h / 2 - hop, w / 5, B, h / 2)
    for k in (.27, .73): v.r(x + w * k - .5, y + 1 - hop, 1, h - 2, C)
    v.r(x + w / 2 - 1, y - 2 - hop, 2, 3, '5f7a34')
    if face:
        v.disc(x + w / 2, y + h / 2 - hop, w / 2 - 1, 'c4540e', h / 2 - 1); v.rows(x + w / 2 - 5, y + h / 2 - 4 - hop, face, {'l': lit, 'm': 'ffffff', 'd': '6b2408'})

# ---------------------------------------------------------------- the holidays
FONT = dict(H=['x.x', 'x.x', 'xxx', 'x.x', 'x.x'], A=['.x.', 'x.x', 'xxx', 'x.x', 'x.x'], P=['xx.', 'x.x', 'xx.', 'x..', 'x..'], Y=['x.x', 'x.x', '.x.', '.x.', '.x.'], B=['xx.', 'x.x', 'xx.', 'x.x', 'xx.'],
            I=['xxx', '.x.', '.x.', '.x.', 'xxx'], R=['xx.', 'x.x', 'xx.', 'x.x', 'x.x'], T=['xxx', '.x.', '.x.', '.x.', '.x.'], D=['xx.', 'x.x', 'x.x', 'x.x', 'xx.'],
            W=['x...x', 'x...x', 'x.x.x', 'xx.xx', 'x...x'], E=['xxx', 'x..', 'xx.', 'x..', 'xxx'], L=['x..', 'x..', 'x..', 'x..', 'xxx'], C=['.xx', 'x..', 'x..', 'x..', '.xx'], O=['xxx', 'x.x', 'x.x', 'x.x', 'xxx'], M=['x.x', 'xxx', 'xxx', 'x.x', 'x.x'])
CONF = ['ff5b4d', 'ffd257', '5fd97a', '62a8ff', 'e87bd0', 'ffffff']

def balloon(v, x, y, col, light, dark, to, pop=None):
    n = int(to[1] - y - 9)
    for k in range(max(n, 0)): v.r(x + 3 + (to[0] - x - 3) * k / max(n, 1), y + 9 + k, 1, 1, 'e8e2d8')
    if pop is not None and pop < 12:
        if pop < 2: v.rows(x - 1, y, ['x...x...x', '..x...x..', '.........', 'x.......x', '.........', '..x...x..', 'x...x...x'], {'x': light})
        return
    v.rows(x, y, ['..ccc..', '.cclcc.', 'cclcccc', 'ccccccc', 'ccccccd', 'ccccccd', '.ccccd.', '..ccd..', '...d...'], {'c': col, 'l': light, 'd': dark})

def birthday(v, f, a):
    ground(v, '9a6a42', 'c08a58')
    panel(v, [(5, '7ccbd0'), (39, 'f3e6cf')]); v.r(5, 38, 62, 1, 'ffffff')
    for y in range(8, 37, 6):
        for x in range(8 + (y // 6) % 2 * 4, 66, 8): v.r(x, y, 1, 1, 'b4e6e6')
    i = a.get('wall')
    fall(v, f, CONF, 14, 6, 10, 59, 38, 1, 2, 3); shed(v, i, CONF, 70, 6, 8, 58, 38, 5, 17)
    for x in range(5, 67):                                # streamers
        y = 13 + 3 * math.sin(x * .25); v.r(x, y, 1, 1, 'ff8fa8'); v.r(x, 15 + 3 * math.sin(x * .25 + 1.8), 1, 1, 'ffe08a')
    L, Rr, j, k = a.get('balloonsL'), a.get('balloonsR'), 0, 0
    b = lambda q, p: 1.4 * wave(1, f, p) - (0 if q is None else 5 * math.sin(math.pi * q / 19))
    balloon(v, 21, 17 + b(L, 0), 'ffc53d', 'fff0b0', 'd99a22', (13, 46)); balloon(v, 1, 15 + b(L, 1), 'e8503f', 'ff9a8a', 'b83428', (9, 46), L); balloon(v, 11, 13 + b(L, 2), '3f8fe0', '9ccaff', '2a66ab', (10, 46))
    balloon(v, 63, 14 + b(Rr, 3), '9a5fd0', 'd0a8f0', '7240a5', (66, 42)); balloon(v, 57, 17 + b(Rr, 4.5), '45b96a', '9ce8b0', '2f8a4c', (64, 42), None if Rr is None else Rr - 3)
    i = a.get('banner')                                   # HAPPY BIRTHDAY
    v.r(3, 1, 66, 1, 'f4e8d2')
    for k, ch in enumerate('HAPPY BIRTHDAY'):
        if ch == ' ': continue
        o = 0 if i is None else -1 if (i - k // 2) in (0, 1) else 1 if (i - k // 2) == 2 else 0; o += 1 if wave(1, f, k * .5) > .5 else 0
        x = 6 + k * 4.35; v.r(x - .5, 2 + o, 5 if k % 2 else 4, 7, ('d83a3a', '2f7fd0', '2f9a55', 'd8861f')[k % 4]); v.rows(x + .5, 3 + o, FONT[ch], {'x': 'ffffff'})
    mat(v, a, '8c5fc0', 'ffe08a', lambda x, y: (None if (x * 7 + y * 5) % 11 else CONF[(x + y) % 6]))
    i = a.get('present'); hop = at(HOP, i); lid = 0 if i is None else [1, 3, 5, 6, 6, 6, 6, 6, 6, 6, 6, 5, 4, 2, 1, 0, 0, 0, 0, 0][i]
    v.r(2, 41, 11, 9, '2f7fd0'); v.r(6, 41, 3, 9, 'ffd257'); v.r(3, 44, 1, 1, 'ffffff'); v.r(11, 46, 1, 1, 'ffffff'); v.r(4, 47, 1, 1, 'ffffff'); v.r(10, 42, 1, 1, 'ffffff')
    if i is not None:
        for k in range(24):
            q = i - 1 - k % 4
            if 0 <= q < 13: v.r(7 + (rnd(k, 7) - .5) * 1.7 * q, 40 - 3.6 * q * (1 - q / 13) * (.6 + rnd(k, 8)), 1, 1, CONF[k % 6])
    v.r(1, 38 - lid, 13, 3, '4a98e8'); v.r(6, 38 - lid, 3, 3, 'ffd257'); v.r(3, 36 - lid, 3, 2, 'ffd257'); v.r(9, 36 - lid, 3, 2, 'ffd257'); v.r(6, 37 - lid, 3, 1, 'd99a22')
    i = a.get('cake')                                     # the candles blow out, smoke, and come back
    v.r(58, 49, 14, 1, 'dfe6ea'); v.r(59, 43, 12, 6, 'f7c3d2'); v.r(59, 46, 12, 1, 'c9586f'); v.r(61, 38, 8, 5, 'fff3e4'); v.r(61, 38, 8, 1, 'ffffff')
    for k, x in enumerate(range(59, 71, 2)): v.r(x, 43, 1, 2 + k % 2, 'ffffff')
    for x in (62, 65, 67): v.r(x, 39, 1, 1 + x % 2, 'f58aa8')
    for x in range(60, 71, 3): v.r(x, 48, 1, 1, CONF[x % 5])
    for k, x in enumerate((62, 64, 67)):
        v.r(x, 34, 1, 4, ('62a8ff', 'ff5b4d', '5fd97a')[k]); lit = i is None or i < k or i >= 21 + 2 * k
        if lit: v.r(x, 33, 1, 1, F3); v.r(x + (1 if wave(6 + 3 * k, f, k) > .5 else 0), 32, 1, 1, F2)
        elif i < 20:
            for m in range(4):
                p = i - k - 1 - 2 * m
                if p >= 0: v.r(x + (1 if (p + i // 2) % 4 > 1 else 0), 33 - p % 7, 1, 1, c('f2f0ee', 200 - 26 * (p % 7)))

NIGHT = ['ff6a5e', 'ffd257', '7fe0ff', 'e59cff', '9cf09c', 'ffffff']
CLOCK = (12, 12)                                          # the middle of the clock's face, 5 blocks each way (also in KonaWidget.cs)

def stars(v, f, n, x0, y0, w, h, seed=0):
    for k in range(n):
        on = wave(1 + k % 3, f, k * 1.7) > -.5; v.r(x0 + rnd(k, seed) * w, y0 + rnd(k, seed, 5) * h, 1, 1, 'fff6d0' if on else '7f86b8')

def newyear(v, f, a, party=False):                       # the last night of the year over the city. party: it is midnight
    ground(v, '2c3050', '4a5080')
    panel(v, [(5, '10142e'), (15, '1a2047'), (23, '3a3f88'), (30, '6a56a8'), (37, 'a86aa8')]); stars(v, f, 24, 6, 6, 59, 22, 2)
    i = a.get('sky')
    if party:                                             # eight at a time, all over the sky, whole rounds of the loop
        for k, (x, y, s, R) in enumerate(((27, 15, 0., 9), (59, 13, .13, 9), (43, 10, .27, 9), (34, 20, .4, 8), (63, 21, .52, 7), (24, 9, .63, 8), (52, 17, .76, 9), (38, 9, .88, 8))):
            firework(v, x, y, ((f / N * 4 + s) % 1) * 1.15, NIGHT[k % 4:k % 4 + 3], R, 34)
    else: firework(v, 60, 13, ((f / N) % 1) * 3, NIGHT[2:5], 6, 32); firework(v, 27, 13, ((f / N + .55) % 1) * 3, NIGHT[:3], 6, 32)      # a few people can't wait
    if i is not None:
        for k, (x, y, s, R) in enumerate(((26, 13, 0, 9), (32, 19, 3, 7), (50, 10, 2, 8), (63, 19, 5, 7), (40, 9, 6, 8))): firework(v, x, y, (i - s) / 17, NIGHT[k % 3:k % 3 + 3], R, 32)
    i = a.get('city')
    for k, (x, w, h) in enumerate(((21, 5, 21), (26, 5, 17), (31, 5, 25), (36, 5, 19), (52, 6, 22), (58, 5, 27), (63, 4, 19))):
        v.r(x, 45 - h, w, h, '151a38' if k % 2 else '1d2348')
        for yy in range(47 - h, 44, 3):
            for xx in range(x + 1, x + w - 1, 2): on = (rnd(xx, yy) > .45 if not party else (xx + yy + f // 5) % 3 > 0) if i is None or i > 18 else (xx // 2 + yy // 3 + i) % 3 == 0; v.r(xx, yy, 1, 1, 'ffd98a' if on else '2f3866')
    fall(v, f, [GOLD, 'e8edf5', 'ff8fa8'], 13, 5, 8, 60, 36, 1, 2, 6)
    if party: fall(v, f, CONF, 34, 5, 6, 60, 40, 2, 3, 9)
    i = a.get('clock')                                    # the clock tower; its hands belong to the widget. Click and they race round to midnight
    v.r(7, 22, 12, 28, '6b5a4c'); v.r(7, 22, 1, 28, '86725f'); v.r(18, 22, 1, 28, '54463a'); v.r(4, 20, 18, 2, '86725f'); v.r(4, 21, 18, 1, '54463a')
    v.r(5, 5, 16, 15, '7d6a59'); v.r(5, 5, 1, 15, '9a8570'); v.r(20, 5, 1, 15, '5e4f42'); v.r(4, 4, 18, 1, '9a8570'); v.r(6, 3, 14, 1, '3d5a56'); v.r(8, 2, 10, 1, '4d706b'); v.r(10, 1, 6, 1, '3d5a56'); v.r(12, 0, 2, 1, GOLD)
    ring = (i is not None and i > 9 and i % 2 == 1) or (party and i is None and f % 8 < 4); v.disc(CLOCK[0] + .5, CLOCK[1] + .5, 6.6, 'c9a24a'); v.disc(CLOCK[0] + .5, CLOCK[1] + .5, 5.7, 'fff3cf' if not ring else 'ffffff')
    for x, y in ((0, -5), (0, 5), (-5, 0), (5, 0)): v.r(CLOCK[0] + x, CLOCK[1] + y, 1, 1, '8a6a3a')
    for y in (25, 31, 37): v.r(11, y, 4, 4, 'ffd98a' if not ring else 'ffffff'); v.r(12, y, 1, 4, 'c98f4a'); v.r(11, y - 1, 4, 1, '54463a')
    if ring: v.r(2, 9, 1, 3, GOLD); v.r(23, 9, 1, 3, GOLD); v.r(1, 14, 1, 2, GOLD); v.r(24, 14, 1, 2, GOLD)
    mat(v, a, '1d2348', GOLD, lambda x, y: (GOLD if (x + y) % 2 else 'e8edf5') if (x * 5 + y * 3) % 13 == 0 else None)
    i = a.get('gift'); hop = at(HOP, i)                   # a present
    v.r(2, 40 - hop, 9, 10, 'b8323e'); v.r(2, 40 - hop, 9, 2, GOLD); v.r(6, 40 - hop, 1, 10, GOLD); v.r(3, 37 - hop, 3, 3, GOLD); v.r(7, 37 - hop, 3, 3, GOLD); v.r(6, 38 - hop, 1, 2, 'c78f22')
    i = a.get('bottle')                                   # pop
    v.r(60, 37, 5, 13, '2e6b45'); v.r(60, 37, 1, 13, '4d9467'); v.r(61, 33, 3, 4, '2e6b45'); v.r(60, 41, 5, 5, CREAM); v.r(61, 43, 3, 1, GOLD); v.r(61, 30, 3, 4, GOLD)
    if i is None or i > 17: v.r(61, 28, 3, 2, 'c9a06a')
    else:
        if i < 7: v.r(61 + i * .6, 26 - i * 4, 3, 2, 'c9a06a')
        for k in range(26):
            q = i - k % 5
            if 0 <= q < 12: v.r(62 + (rnd(k, 3) - .5) * 1.3 * q, 29 - 2.7 * q * (1 - q / 11) * (.5 + rnd(k, 6)), 1, 1, 'fff6d8' if k % 2 else 'ffe39a')
    j = a.get('glass'); s = 0 if j is None else [0, -1, 0, 0][j % 4] if j < 10 else 0
    v.r(67 + s, 38, 4, 6, 'dce8f2'); v.r(67 + s, 40, 4, 4, 'ffd98a'); v.r(68 + s, 44, 2, 5, 'dce8f2'); v.r(67 + s, 49, 4, 1, 'dce8f2')
    for k in range(3): v.r(67 + s + (k * 3 + 1) % 4, 43 - int((f / N * (6 if j is None else 12) + k / 3) % 1 * 4), 1, 1, 'ffffff')

HEART = ['.xx.xx.', 'xlxxxxx', 'xxxxxxx', '.xxxxx.', '..xxx..', '...x...']
def heart(v, x, y, col, light): v.rows(x, y, HEART, {'x': col, 'l': light})

def rose(v, x, y, h, lean, col='d8293f'):
    for k in range(h): v.r(x + 1 + lean * k / h, y - k, 1, 1, '3a7a45')
    v.r(x + 2 + lean * .4, y - h // 2, 2, 1, '4f9a58'); v.rows(x + lean - .5, y - h - 3, ['.rr.', 'rdrr', 'rrdr', '.rr.'], {'r': col, 'd': '9c1a30'})

def valentine(v, f, a):
    ground(v, '9c5a4a', 'c47a66')
    panel(v, [(5, 'f7b4c2'), (39, 'fbe3e0')]); v.r(5, 38, 62, 1, 'ffffff')
    for x in range(7, 66, 6): v.r(x, 9, 2, 29, 'f9c2cd')
    i = a.get('wall')
    for k in range(7):
        p = (f / N * (1 + k % 2) + k * .37) % 1; x = 8 + rnd(k, 4) * 54 + 2 * wave(2, f, k); y = 37 - p * 28
        v.rows(x, y, ['h.h', 'hhh', '.h.'], {'h': 'ee7f97'})
    if i is not None:
        for k in range(16):
            q = i - k % 5
            if 0 <= q < 15: v.rows(7 + rnd(k, 5) * 54 + (q + k) % 4 // 2, 36 - q * 2.1, ['h.h', 'hhh', '.h.'], {'h': ('e0364f', 'ffffff', 'ff7a96')[k % 3]})
    i = a.get('heart'); b = 1 if (i is None and wave(8, f) > .75) or (i is not None and i % 4 < 2) else 0          # a big balloon, beating like a heart
    y0 = 9 + round(.9 * wave(1, f)) - (0 if i is None else round(2 * math.sin(math.pi * i / 19)))
    for y in range(-8, 10):
        for x in range(-10, 11):
            X, Yy = x / (8.6 + b), -(y - .5) / (8.2 + b)
            if (X * X + Yy * Yy - .62) ** 3 - 1.25 * X * X * Yy ** 3 < 0: v.r(24 + x, y0 + 8 + y, 1, 1, 'e0364f' if x + y < 5 else 'b8263f')
    v.r(18, y0 + 4, 3, 1, 'ff9aac'); v.r(17, y0 + 5, 2, 2, 'ff9aac')
    for k in range(14): v.r(24 + round(.7 * math.sin(k * .7)), y0 + 16 + k, 1, 1, 'ffffff')
    i = a.get('garland')
    for x in range(4, 68): v.r(x, 4 + 3 * abs(math.sin((x - 4) / 64 * math.pi * 3)), 1, 1, 'ffffff')
    for k in range(9):
        x = 4 + k * 7.2; y = 4 + 3 * abs(math.sin((x + 3 - 4) / 64 * math.pi * 3)); on = i is not None and (i // 1 - k) in (0, 1, 2, 11, 12)
        heart(v, x, y + (1 if wave(1, f, k) > .5 else 0) - (1 if on else 0), 'ffffff' if on else ('d8293f', 'ff6f8f', 'c22a6a')[k % 3], 'ffd0da')
    mat(v, a, 'd8405a', 'ffe3e8', lambda x, y: 'ffb3c1' if (x % 8, y) in ((1, 46), (3, 46), (1, 47), (2, 47), (3, 47), (2, 48), (5, 47), (7, 47), (5, 48), (6, 48), (7, 48), (6, 49)) else None)
    i = a.get('roses'); s = at(SWAY, i)
    rose(v, 5, 41, 11, -1 - s * .5); rose(v, 9, 41, 12, 1 + s * .5, 'f05a78'); rose(v, 7, 41, 15, s, 'd8293f')
    v.r(3, 40, 10, 10, 'e9f2f7'); v.r(4, 39, 8, 1, 'ffffff'); v.r(3, 40, 1, 10, 'ffffff'); v.r(12, 41, 1, 9, 'bcd2de'); v.r(3, 44, 10, 2, 'e0364f'); v.r(6, 43, 3, 4, 'e0364f')
    shed(v, i, ['d8293f', 'f05a78'], 14, 2, 27, 12, 22, 3, 14)
    i = a.get('chocolates'); lid = 0 if i is None else [1, 3, 5, 6, 6, 6, 6, 6, 6, 6, 6, 6, 5, 4, 2, 1, 0, 0, 0, 0][i]
    v.r(58, 44, 14, 6, 'a81f38'); v.r(58, 49, 14, 1, '841630')
    if lid > 1:
        for k in range(4): v.r(59 + k * 3, 42, 3, 2, ('5a3020', '7a4530', '3f2016', 'f0dcc0')[k]); v.r(60 + k * 3, 42, 1, 1, 'c98a60')
    v.r(58, 42 - lid, 14, 3, 'd8293f'); v.r(58, 42 - lid, 14, 1, 'f0566c'); v.rows(62, 38 - lid, ['gg.gg', 'gdgdg', '.ggg.'], {'g': GOLD, 'd': 'c78f22'}); v.r(64, 41 - lid, 2, 4, GOLD)

def shamrock(v, x, y, col, vein, s=0): v.rows(x + s, y, ['.cc.cc.', '.cvcvc.', '.cccccc', 'ccvcvcc', 'ccccccc', '.cc.cc.'], {'c': col, 'v': vein}); v.r(x + 3, y + 5, 1, 4, '2c6b34')

def stpatrick(v, f, a):
    ground(v, '4a7a34', '6fae4a')
    panel(v, [(5, '9fd3ec'), (20, 'c4e8f2'), (32, '57a548')])
    i = a.get('rainbow'); BOW = ['e8504a', 'f59a3c', 'ffdf5a', '5cc46a', '4a9ae8', '9a6ad0']
    for x in range(5, 67):
        for y in range(5, 46):
            d = math.hypot((x - 38) / 1.0, (y - 40) / .98); k = int(math.floor((35 - d) / 1.7))
            if 0 <= k < 6:
                q = k if i is None or i > 18 else (k + i // 2) % 6; spark = i is not None and (int(math.degrees(math.atan2(40 - y, 38 - x))) // 12 == 2 * (i % 9))
                if v.g[y, x, 3]: v.r(x, y, 1, 1, 'ffffff' if spark else BOW[q])
    v.disc(20, 41, 20, '4c9a40', 10); v.disc(56, 41, 20, 'a9dd86', 10)
    i = a.get('cottage'); v.r(22, 23, 10, 8, 'f4eee0'); v.r(22, 30, 10, 3, 'f4eee0')
    for k in range(4): v.r(23 - k, 19 + k, 8 + 2 * k, 1, 'c99a4a' if k % 2 else 'b5853a')
    v.r(28, 16, 2, 4, '8a7a70'); lit = i is not None and i < 18; v.r(24, 25, 2, 2, 'ffd257' if lit else '5a86a5'); v.r(28, 26, 2, 5, 'c23a34')
    for k in range(3 if i is None else 7):
        p = (f / N * 3 + k / (3 if i is None else 7)) % 1; v.r(28 + 3 * p + (k % 2), 15 - p * 9, 2 if p > .5 else 1, 1, c('ffffff', int(230 * (1 - p))))
    i = a.get('clouds'); d = 0 if i is None else 3 * math.sin(math.pi * i / 19)
    cloud(v, 55 + wave(1, f) - d, 30, 'ffffff', 'dcebf2'); cloud(v, 41 + 1.5 * wave(1, f) + d, 1, 'ffffff', 'dcebf2')
    mat(v, a, '2f8a45', 'f5e6b0', lambda x, y: '57b565' if (x // 4 + y // 2) % 2 else None)
    i = a.get('pot')                                      # coins fly
    if i is not None:
        for k in range(18):
            q = i - k % 6
            if 0 <= q < 12: v.r(6 + (rnd(k, 3) - .5) * 1.5 * q, 38 - 4.2 * q * (1 - q / 12) * (.6 + rnd(k, 5)), 2, 1 + (q + k) % 2, 'ffd23f' if k % 3 else 'fff0a0')
    for k, (x, y) in enumerate(((2, 38), (4, 37), (7, 37), (9, 38), (5, 36), (3, 39), (6, 39), (8, 39))): v.r(x, y, 3, 2, 'ffd23f' if (k + (f // 10)) % 4 else 'fff3b0'); v.r(x + 2, y + 1, 1, 1, 'd99a22')
    v.r(1, 40, 12, 2, '3a3d4a'); v.disc(7, 45, 6.4, '2a2d38', 5.4); v.r(3, 43, 1, 4, '565b6e'); v.r(2, 49, 3, 2, '1c1e27'); v.r(9, 49, 3, 2, '1c1e27')
    i = a.get('clover'); s = at(SWAY, i) + (1 if wave(1, f) > .5 else 0)
    shamrock(v, 64, 33, '2f8a45', '57b565', s * .8); shamrock(v, 58, 38, '1f6e38', '3f9a55', -s * .5); shamrock(v, 65, 42, '257a3e', '4cae62', s * .4)

EGGS = [('f58aa8', 'ffffff'), ('ffd257', 'e8703f'), ('8ad0f0', 'ffffff'), ('b48ae0', 'ffe08a'), ('8fdc9a', 'ffffff')]
def egg(v, x, y, k, w=5, h=6, hop=0):
    col, st = EGGS[k % 5]; v.disc(x + w / 2, y + h * .55 - hop, w / 2, col, h * .55); v.r(x + 1, y + h // 2 - hop, w - 2, 1, st); v.r(x + 1, y + 1 - hop, 1, 1, 'ffffff')

def easter(v, f, a):
    ground(v, '6b9f48', '93cf62')
    panel(v, [(5, 'b9e2f7'), (20, 'd7f0f6'), (32, '7cc45c')])
    i = a.get('sky'); d = 0 if i is None else 7 * math.sin(math.pi * i / 19)
    cloud(v, 40 + 2 * wave(1, f) + d, 6, 'ffffff', 'dbeef8'); cloud(v, 8 - wave(1, f) - d, 9, 'ffffff', 'dbeef8'); cloud(v, 59 + wave(1, f, 2) + d, 13, 'ffffff', 'dbeef8', 0)
    i = a.get('bunny')                                    # peeks over the hill; click and it hops right up
    y = 17 + (1 if wave(2, f) > .5 else 0) - at([2, 5, 7, 7, 5, 2, 0, 2, 5, 7, 7, 5, 2, 0, 1, 2, 1, 0, 0, 0], i); w = 1 if (wave(3, f) > .85 or (i is not None and i % 4 == 1)) else 0
    WH, PK = 'fbf4ee', 'f5aebc'
    v.r(20, y - 5 + w, 3, 7, WH); v.r(21, y - 4 + w, 1, 6, PK); v.r(25, y - 5, 3, 7, WH); v.r(26, y - 4, 1, 6, PK); v.disc(24, y + 5, 5.6, WH, 4.6); v.r(21, y + 4, 1, 2, '3a2a30'); v.r(26, y + 4, 1, 2, '3a2a30'); v.r(23, y + 6, 2, 1, PK); v.r(19, y + 9, 10, 14, WH); v.r(21, y + 11, 6, 9, 'ffffff')
    v.disc(20, 40, 21, '8bd169', 11); v.disc(56, 40, 19, '9bdc78', 10)
    i = a.get('hill')
    for k, (x, y) in enumerate(((7, 33), (12, 31), (31, 31), (34, 34), (64, 32), (62, 35), (17, 33), (9, 36), (66, 36))):
        up = 0 if i is None else at([1, 2, 1, 0], i - k) if i >= k else 0
        v.r(x, y + 1 - up, 1, 2 + up, '4f9a45'); v.rows(x - 1, y - 1 - up, ['.p.', 'pcp', '.p.'], {'p': ('ffffff', 'ffd257', 'f58aa8')[k % 3], 'c': F2})
    i = a.get('eggs')
    for k, (x, y) in enumerate(((28, 26), (14, 25), (6, 27))): egg(v, x, y, k + 2, 4, 5, at(HOP, None if i is None else max(i - k * 2, 0) if i >= k * 2 else None) * .7)
    mat(v, a, 'ffe58f', 'ffffff', lambda x, y: ('f58aa8', '8ad0f0', '8fdc9a')[(x // 6) % 3] if y in (46, 48) and (x + y // 2) % 2 else None)
    i = a.get('basket'); hop = at(HOP, i)                 # basket of eggs
    for t in range(0, 181, 9): v.r(6.5 - 6 * math.cos(math.radians(t)), 40 - 10 * math.sin(math.radians(t)) - hop * .5, 1, 1, 'b07a40')
    for k, x in enumerate((1, 4, 8)): egg(v, x, 36, k, 5, 7, 0 if i is None else at(HOP, i - k) if i >= k else 0)
    v.r(1, 41, 12, 9, 'c98f4e')
    for yy in range(41, 50):
        for x in range(1, 13):
            if (x // 2 + yy // 2) % 2: v.r(x, yy, 1, 1, 'a86f34')
    v.r(0, 41, 14, 1, 'e0ab68')
    i = a.get('chick')                                    # the big egg cracks open
    k = 0 if i is None else [0, 0, 0, 0, 0, 0, 4, 7, 8, 8, 8, 8, 8, 8, 8, 8, 8, 8, 6, 3, 1, 0, 0, 0][i]; s = 0 if i is None or i > 5 else (i % 2) * 2 - 1
    if k:
        v.disc(65.5, 41, 3.6, 'ffdc4a', 4); v.r(64, 39, 1, 2, '2a2320'); v.r(67, 39, 1, 2, '2a2320'); v.r(65, 41, 2, 1, F2); fl = i % 2; v.r(61, 41 - fl, 2, 2, 'f2b92b'); v.r(69, 41 - fl, 2, 2, 'f2b92b')
    top = Canvas(); top.disc(65.5 + s, 42.5, 5.4, 'f58aa8', 7); q = top.g[..., 3] > 0
    for yy in range(H):
        for x in range(W):
            if not q[yy, x]: continue
            col = 'ffffff' if yy in (40, 47) and (x + yy) % 2 else 'ffd257' if yy in (43, 44) else 'f58aa8'
            cut = 43 + (x % 2)
            if yy < cut and k: v.r(x + k * .25, yy - k, 1, 1, col)
            else: v.r(x, yy, 1, 1, col)
    v.r(63 + s, 37 - k, 1, 2, 'ffd0dc')

US = ['ff5a52', 'ffffff', '6fa8ff']
def july4(v, f, a):
    ground(v, '3f6a35', '5c9448')
    panel(v, [(5, '1a2350'), (14, '283271'), (22, '4b478c'), (29, '8a5a8f'), (34, '2f5a34')]); stars(v, f, 16, 6, 7, 59, 17, 5)
    i = a.get('sky')
    for k, (x, y, s, cols, R) in enumerate(((31, 15, .1, [US[0], US[1], US[0]], 8), (58, 15, .45, [US[2], US[1], US[2]], 7), (42, 12, .75, US, 7))): firework(v, x, y, ((f / N * 2 + s) % 1) * 1.5, cols, R, 33)
    if i is not None:
        for k, (x, y, s, R) in enumerate(((27, 16, 0, 9), (36, 11, 3, 8), (52, 11, 2, 8), (63, 20, 5, 7), (19, 24, 6, 6))): firework(v, x, y, (i - s) / 17, [US[k % 3], US[1], US[(k + 1) % 3]], R, 33)
    v.disc(24, 41, 22, '37683a', 10); v.disc(58, 41, 18, '417a43', 10)
    i = a.get('flag'); big = 1 if i is None else 2.2      # the flag
    v.r(5, 7, 1, 41, 'd8dbe2'); v.r(4, 5, 3, 2, GOLD)
    for x in range(19):
        o = round(big * .8 * math.sin(x * .55 - (f / N * 2 * math.pi * 6 if i is None else i * 1.5)) * min(x / 6, 1))
        for y in range(13): v.r(6 + x, 9 + y + o, 1, 1, ('2b3f8f' if (x % 2 or y % 2) else 'ffffff') if x < 8 and y < 7 else ('d23a3a' if y % 2 == 0 else 'ffffff'))
    i = a.get('bunting'); v.r(3, 1, 66, 1, 'f4f4f4')
    for k in range(9):
        x = 4 + k * 7.1; o = 0 if i is None else round(1.5 * math.sin(i * 1.3 - k * .8)) if i < 18 else 0
        for j, w in enumerate((7, 7, 5, 3, 1)): v.r(x + (7 - w) / 2 + round(o * j / 4), 2 + j, w, 1, ('d23a3a', 'ffffff', '3a5fc0')[k % 3] if j != 1 else ('ffffff', '3a5fc0', 'ffffff')[k % 3])
    mat(v, a, 'ffffff', 'd23a3a', lambda x, y: 'd23a3a' if (x // 2) % 2 and ((y - 45) // 2) % 2 else 'ee8f8a' if (x // 2) % 2 or ((y - 45) // 2) % 2 else None)
    i = a.get('melon'); hop = at(HOP, i)                  # watermelon
    for y in range(9): v.r(7 - (y * .75), 40 + y - hop, 1 + 1.5 * y, 1, 'e8434a')
    v.r(0, 48 - hop, 14, 1, 'e8f5d8'); v.r(0, 49 - hop, 14, 1, '2f8a45')
    for x, y in ((6, 43), (4, 46), (8, 46), (6, 47), (10, 47), (2, 47)): v.r(x, y - hop, 1, 1, '2a2320')
    if i is not None:
        for k in range(8):
            q = i - k % 3
            if 0 <= q < 9: v.r(7 + (rnd(k, 3) - .5) * 1.8 * q, 40 - 3 * q * (1 - q / 9), 1, 1, '2a2320')
    i = a.get('grill'); hot = i is not None and i < 18    # grill
    for x in range(60, 71):
        h = (3 + 2 * wave(9, f, x) + 1.5 * wave(13, f, x * 2)) * (2.4 if hot else 1) * (1 - ((x - 65) / 7) ** 2)
        if h > 0: v.r(x, 39 - h, 1, h, F1); v.r(x, 39 - h * .7, 1, h * .7, F2); v.r(x, 39 - h * .4, 1, h * .4, F3)
    steam(v, f, 64, 30 if hot else 34, 3, 'c8c8d0', 3 if hot else 0)
    v.r(59, 38, 13, 1, '9aa0ac'); hp = 0 if i is None else at([2, 4, 4, 2, 0], i % 7) if i < 14 else 0
    v.r(61, 37 - hp, 4, 1, 'b5482f'); v.r(66, 37 - at([0, 0, 0, 2, 4, 4, 2], i % 7) * (1 if i is not None and i < 14 else 0) if i is not None else 37, 4, 1, 'b5482f')
    v.r(59, 39, 13, 3, 'c23a34'); v.r(60, 42, 11, 2, 'a02c2a'); v.r(62, 44, 7, 1, '7a2020'); v.r(60, 44, 1, 6, '6a6f7a'); v.r(70, 44, 1, 6, '6a6f7a'); v.r(65, 45, 1, 5, '6a6f7a')

FACE = ['dld....dld', 'llld..dlll', '....dd....', '..........', 'ld.ld.ld.l', 'dlllllllld', '.dllddlld.']
FACE2 = ['lld....dll', '.lld..dll.', '....ll....', 'l........l', 'llllllllll', 'llmmmmmmll', '.llldlll..']
def halloween(v, f, a):
    ground(v, '2c2038', '4a3560')
    panel(v, [(5, '24123f'), (14, '34195a'), (23, '512573'), (31, '7a3a7a'), (36, '2a2140')]); stars(v, f, 12, 6, 6, 59, 16, 8)
    i = a.get('moon'); v.disc(27, 14, 7, 'f7e6a8'); v.disc(24.5, 12, 1.6, 'e3cd85'); v.disc(29, 17, 1.2, 'e3cd85'); v.r(29, 10, 2, 1, 'e3cd85')
    for k in range(3 if i is None else 9):                # bats
        if k < 3: t = (f / N + k / 3) % 1; x = -4 + 78 * t; y = 11 + 5 * math.sin(t * 9 + k * 2)
        else: x = 27 + (rnd(k, 2) - .5) * 5.2 * i; y = 15 - abs(rnd(k, 3) - .3) * 1.4 * i + math.sin(i + k)
        if 5 <= x < 62 and y > 4: v.rows(x, y, ['b...b', 'bbbbb', '.b.b.'] if (f // 2 + k if k < 3 else i + k) % 2 else ['.....', '.bbb.', 'bb.bb'], {'b': '150c22'})
    v.disc(22, 42, 24, '33284d', 9); v.disc(58, 42, 18, '3a2e58', 9)
    i = a.get('grave')                                    # someone looks out from behind the headstone
    if i is not None and i < 19:
        y = 24 - at([2, 5, 8, 10, 11, 11, 10, 11, 11, 10, 11, 11, 10, 11, 9, 7, 4, 2, 0], i); v.rows(24, y, ['..www..', '.wwwww.', 'wwkwkww', 'wwkwkww', 'wwwwwww', 'wwwkwww', 'wwwwwww', 'wwwwwww', 'w.ww.ww'], {'w': 'eef0ff', 'k': '2a1d3d'})
    v.r(23, 22, 9, 9, '7d7f92'); v.r(24, 21, 7, 1, '7d7f92'); v.r(23, 22, 1, 9, '9a9cb0'); v.r(25, 24, 5, 1, '565869'); v.r(26, 26, 3, 1, '565869')
    i = a.get('house')                                    # haunted house
    v.r(6, 20, 13, 28, '1c1230'); v.r(4, 27, 4, 21, '1c1230')
    for k in range(6): v.r(12 - k * 1.3, 13 + k * 1.2, 1 + k * 2.6, 2, '120a20')
    v.r(12, 9, 1, 5, '120a20'); v.r(3, 25, 6, 2, '120a20'); v.r(5, 23, 2, 2, '120a20'); v.r(16, 14, 2, 5, '120a20')
    for k, (x, y) in enumerate(((8, 23), (14, 23), (5, 30), (10, 31), (15, 31))):
        on = wave(2 + k, f, k * 2) > -.8 if i is None else (i + k) % 3 != 0
        v.r(x, y, 3 if x != 5 else 2, 4, ('ffb52e' if i is None else ('8dff6a', 'ffb52e', 'e870ff')[(i // 2 + k) % 3]) if on else '3a2a4a'); v.r(x + 1, y, 1, 4, '1c1230'); v.r(x, y + 2, 3, 1, '1c1230')
    v.r(10, 40, 5, 8, '5a2f2a'); v.r(13, 44, 1, 1, GOLD)
    i = a.get('tree'); s = at(SWAY, i) * .5               # bare tree with an owl
    B = '140c1e'; v.r(65, 16, 3, 34, B); v.r(68, 40, 1, 10, B)
    for k in range(9): v.r(65 - k + s * k / 9, 20 - k * .9, 2, 2, B); v.r(67 + min(k, 4) + s * k / 9, 17 - k, 1, 2, B)
    for k in range(6): v.r(64 - k, 27 - k * .4, 1, 1, B); v.r(60 - k * .5 + s, 15 - k * 1.2, 1, 1, B)
    ey = 1 if (i is None and wave(3, f) > .9) or (i is not None and i % 5 == 4) else 0; oy = 20 - (at([0, 1, 2, 1], i % 4) if i is not None and i < 16 else 0)
    v.rows(58, oy, ['b...b', 'bbbbb', 'bebeb', 'bbobb', 'bwwwb', '.bbb.'], {'b': '6b4a35', 'e': '2a1d1a' if ey else 'ffe25a', 'o': F2, 'w': 'a88060'})
    fall(v, f, ['c46a2a', '8a3f22'], 6, 5, 20, 60, 28, 1, 3, 4)
    mat(v, a, '4d2a6b', F2, lambda x, y: F2 if (x + (y - 45) * 2) % 12 < 2 else None)
    i = a.get('candy'); hop = at(HOP, i)                  # sweets
    if i is not None:
        for k in range(10):
            q = i - k % 4
            if 0 <= q < 11: v.rows(6 + (rnd(k, 3) - .5) * 1.5 * q, 38 - 4 * q * (1 - q / 11) * (.6 + rnd(k, 5) * .7), ['wcw'], {'w': 'ffffff', 'c': ('ff5b9a', '5fd97a', F2, '62a8ff')[k % 4]})
    for k, x in enumerate((2, 5, 8, 4, 7)): v.r(x, 40 - (k > 2) - (hop if k % 2 else 0) * .5, 3, 2, ('ff5b9a', '5fd97a', 'ffd257', '62a8ff', 'ffffff')[k])
    v.r(1, 42, 12, 8, 'f07a1f'); v.r(2, 50, 10, 0, 'f07a1f'); v.r(1, 42, 12, 1, 'ff9c45'); v.r(3, 44, 2, 2, '1c1230'); v.r(9, 44, 2, 2, '1c1230'); v.r(4, 47, 6, 1, '1c1230'); v.r(6, 48, 2, 1, '1c1230')
    i = a.get('jack'); hot = i is not None and i < 18     # jack-o'-lantern
    if hot: v.disc(65, 44, 8, c('ff9a2e', 110))
    pumpkin(v, 58, 38, 14, 12, 1 if hot and i % 4 < 2 else 0, FACE2 if hot else FACE, 'fff1b0' if hot and i % 2 else 'ffd257' if wave(9, f) + wave(13, f, 1) > -.6 else 'ffb52e')

def thanksgiving(v, f, a):
    ground(v, '7a4a2c', 'a3683f')
    panel(v, [(5, 'e9b872'), (38, '9c6136')]); v.r(5, 37, 62, 1, 'f6d79c')
    for x in range(8, 66, 5): v.r(x, 39, 1, 11, '84502b')
    i = a.get('wall'); shed(v, i, [O[1], Rd[1], Y[1]], 46, 6, 10, 58, 34, 5, 17)
    v.r(14, 9, 21, 22, 'f4ead8'); v.r(16, 11, 17, 18, 'bfe0ea'); v.r(16, 21, 17, 8, 'd6a24a')
    v.r(16, 19, 6, 3, 'e3b45c'); v.r(26, 20, 7, 2, 'e3b45c'); cloud(v, 17, 12, 'ffffff', 'e3f2f7', 0)
    i = a.get('turkey')                                   # a turkey at the window; click and it fans its tail
    fan = 7 if i is None else 7 + 4 * math.sin(math.pi * min(i, 19) / 19) ** .5; bob = (1 if wave(5, f) > .4 else 0) if i is None else i % 2
    for y in range(11, 29):
        for x in range(16, 33):
            X, Y_ = x - 24.5, 25 - y; d = math.hypot(X, Y_)
            if d < fan and Y_ > -2: v.r(x, y, 1, 1, 'fff1d0' if d > fan - 1.2 else F2 if d > fan - 2.4 else ('7a2f1a', 'b8502a')[int((math.atan2(Y_, X) + .4) / .42) % 2])
    v.disc(25, 26, 3.2, '6b3a22', 3); v.r(23, 19 - bob, 4, 5, '8a4a2c'); v.r(23, 21 - bob, 1, 1, '14151a'); v.r(26, 21 - bob, 1, 1, '14151a'); v.r(24, 22 - bob, 2, 1, F2); v.r(24, 23 - bob, 1, 2, RED)
    v.r(14, 29, 21, 2, 'fff7ea'); v.r(13, 31, 23, 1, 'd9c7a8'); v.r(24, 9, 0, 0, CREAM)
    i = a.get('garland')
    for x in range(4, 68): v.r(x, 4 + 3 * abs(math.sin((x - 4) / 64 * math.pi * 3)), 1, 1, '7a4e30')
    for k in range(21):
        x = 4 + k * 3; y = 3 + 3 * abs(math.sin((x - 3) / 64 * math.pi * 3)); o = 0 if i is None else 1 if (i - k / 2) % 6 < 2 and i < 19 else 0; col = (O, Rd, Y)[k % 3]
        v.rows(x, y - o, ['.a.a', 'aaab', '.aab', '..b.'], {'a': col[1] if o else col[0], 'b': col[2]})
    mat(v, a, '6b7a3a', 'f0d9a8', lambda x, y: 'f0d9a8' if (x + y) % 10 == 0 else '8a9a4e' if (x - y) % 5 == 0 else None)
    i = a.get('harvest'); h = lambda k: 0 if i is None or i < k else at(HOP, i - k)               # pumpkin, corn and apples
    for k, x in enumerate((8, 11)): v.r(x, 33 - h(k), 3, 9, 'ffd257'); v.r(x + 1, 32 - h(k), 1, 1, 'ffd257'); [v.r(x + (y % 2), y - h(k), 1, 1, 'd99a22') for y in range(33, 42)]; v.r(x - 1, 38 - h(k), 1, 6, '7a9a45'); v.r(x + 3, 39 - h(k), 1, 5, '7a9a45')
    pumpkin(v, 0, 39, 11, 9, h(2)); v.disc(11, 47 - h(4), 2.6, 'c9302c', 2.6); v.r(11, 43 - h(4), 1, 2, WOOD); v.r(10, 45 - h(4), 1, 1, 'f08a80'); v.r(0, 49, 14, 2, 'a86f34')
    i = a.get('pie'); hop = at(HOP, i)                    # pumpkin pie on a stool
    v.r(59, 43, 13, 2, 'a3683f'); v.r(60, 45, 1, 6, '7a4a2c'); v.r(70, 45, 1, 6, '7a4a2c'); v.r(60, 47, 11, 1, '84502b')
    v.r(60, 41 - hop, 11, 2, 'c9d2da'); v.r(59, 39 - hop, 13, 2, 'e0a85a'); v.r(60, 38 - hop, 11, 1, 'c9692a')
    for x in range(59, 72, 2): v.r(x, 39 - hop, 1, 1, 'f6cf8a')
    v.r(63, 36 - hop, 5, 2, 'ffffff'); v.r(64, 35 - hop, 3, 1, 'ffffff')
    steam(v, f, 62, 34, 4, 'ffffff', 0 if i is None else 5)

LEN = dict(fire=20, candles=28, lights=22, tree=22, stockL=20, stockR=20, giftL=11, giftR=11, paper=20, mat=20)
def christmas_react(name, i):
    n = LEN[name]
    if name == 'fire':
        sp = []
        for k in range(16):
            p = i - 1 - k % 5
            if 0 <= p < 11: sp.append((29 + int(round((k * 37 % 19 - 9) * p / 9)), 37 - int(1.9 * p - .05 * p * p) - k % 3, F4 if (k + p) % 3 == 0 else F3))
        return dict(fire=[.4, .8, 1, 1, .9, 1, .9, 1, .8, .9, .7, .7, .5, .5, .4, .3, .2, .2, .1, 0][i], sparks=[q for q in sp if q[1] > 21 and 21 <= q[0] < 51])
    if name == 'candles':
        out = [k for k, on in enumerate((19, 21, 23)) if k <= i < on]; sm = []
        for k, (x, h, on) in enumerate(((11, 5, 19), (15, 7, 21), (19, 4, 23))):
            for j in range(5):
                p = i - k - 1 - j * 2
                y = 10 - h - (p % 6)
                if 0 <= p and i < 17 + k and y >= 0: sm.append((x + (1 if (y + i // 2) % 4 > 1 else 0), y, 200 - 26 * (p % 6)))
        return dict(out=out, smoke=sm)
    if name == 'lights': return dict(chase=abs((i * .95) % 20 - 10) if i < n - 1 else 4) if i < n - 1 else {}
    if name == 'tree': return dict(tip=[1, 1, 0, -1, -1, 0, 1, 0, -1, 0, 0][i] if i < 11 else 0, **({'twinkle': i} if i < n - 1 else {}),
        snow=[(49 + (k * 7) % 15 + (1 if (i + k) % 4 > 1 else 0), 1 + (k * 5) % 7 + (i - k % 4)) for k in range(12) if i >= k % 4 and 1 + (k * 5) % 7 + (i - k % 4) < 12])
    if name in ('stockL', 'stockR'): return {name: [2, 3, 3, 1, -1, -2, -2, -1, 1, 2, 2, 1, 0, -1, -1, 0, 1, 1, 0, 0][i]}
    if name in ('giftL', 'giftR'): return {name: [2, 4, 4, 2, 0, 1, 2, 1, 0, 1, 0][i]}
    return dict(curl=at(CURL, i), roll=[0, 1, 1, 0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0][i])

def christmas(v, f, a):
    r, rows = v.r, v.rows
    b = {}
    for name, i in a.items(): b.update(christmas_react(name, i))
    a = b; get = a.get
    # hearth, chimney breast, firebox
    r(2, 51, 68, 3, STONE); r(2, 51, 68, 1, STONEL)
    r(10, 16, 52, 34, MORTAR)
    for row in range(12):
        y = 16 + row * 3
        for k in range(-1, 9):
            x0, x1 = 10 + k * 7 + (row % 2) * 3, 16 + k * 7 + (row % 2) * 3
            x0, x1 = max(x0, 10), min(x1, 62)
            if x1 > x0 and y < 50: r(x0, y, x1 - x0, min(2, 50 - y), BRICK2 if (k * 5 + row * 3) % 4 == 0 else BRICK)
    r(19, 19, 34, 31, WOODL); r(18, 21, 36, 29, WOODL)
    r(21, 21, 30, 29, SOOT); r(20, 23, 32, 27, SOOT)
    glow = c('6b2a12') if get('fire') else c('54200f') if wave(9, f) + wave(13, f, 1) > 0 else c('4a1b0e')
    r(22, 23, 28, 27, glow)

    # fire: columns of flat colour whose heights flicker
    for x in range(21, 41):
        d = abs(x - 28) / 13
        h = 21.5 - 6 * d * d + 2.6 * wave(8, f, x * .55) + 2.2 * wave(13, f, -x * .8) + 1.8 * wave(21, f, x * 1.2) + 2.2 * math.cos(x * .95)
        h *= 1 + .42 * get('fire', 0)
        for k, col in ((1., F1), (.90, F2), (.80, F3), (.69, F4)):
            n = min(int(h * k - (0 if k == 1. else 3 * d)), 24 if get('fire') else 99)
            if n > 0: r(x, 46 - n, 1, n, col)
    for i in range(6):                                # sparks
        p = (f / N * (3 + i % 3) + i * .37) % 1
        y = int(30 - p * 9); x = 23 + (i * 7) % 18 + int(round(wave(3, f, i)))
        if y > 21 and p < .9: r(x, y, 1, 1, F3 if i % 2 else F2)
    for x, y, col in get('sparks', ()): r(x, y, 1, 1, col)

    # stockings with paw prints
    for x, sock, toe, sway in ((12, RED, REDD, get('stockL', 0)), (57, GREEN, GREEND, get('stockR', 0))):
        art = ['wwwww', 'wwwww', 'aaaaa', 'papap', 'apppa', 'apppa', 'aaaaa', 'aaaaaa', 'aaaaaa', '.bbbbb']
        for j, line in enumerate(art): rows(x + int(round(sway * j / 9)), 18 + j, [line], {'w': CREAM, 'a': sock, 'b': toe, 'p': CREAM})

    # mantel, garland, lights
    r(7, 12, 58, 3, WOOD); r(7, 12, 58, 1, WOODL)
    for x in range(6, 66):
        s = abs(math.sin((x - 6) / 60 * math.pi * 3)); y = 13 + int(round(2.6 * s))
        r(x, y, 1, 3, PINE)
        if (x * 7) % 5 < 2: r(x, y, 1, 1, PINEL)
        if (x * 3) % 7 == 0: r(x, y + 3, 1, 1, PINE)
    for i in range(10):
        x = 8 + i * 6; y = 14 + int(round(2.6 * abs(math.sin((x - 6) / 60 * math.pi * 3))))
        on = wave(2 + i % 3, f, i * 2.1) > -.45
        if 'chase' in a: on = abs(i - a['chase']) < 1.6
        col = BULBS[i % 4]; r(x, y, 2, 2, col if on else tuple(int(v * .55) for v in col[:3]) + (255,))
        if 'chase' in a and abs(i - a['chase']) < .8: r(x - 1, y, 4, 2, col); r(x, y - 1, 2, 4, col); r(x, y, 2, 2, F4)

    # candles and little tree
    for i, (x, h) in enumerate(((11, 5), (15, 7), (19, 4))):
        r(x, 12 - h, 2, h, CREAM); r(x + 1, 12 - h, 1, h, c('d9c8ab'))
        s = 1 if wave(7 + 4 * i, f, i) > 0 else 0
        if i not in get('out', ()): r(x + s, 10 - h, 1, 1, F2); r(x, 11 - h, 2, 1, F3)
    for x, y, al in get('smoke', ()): r(x, y, 1, 1, tuple(int(v * al / 255) for v in (190, 184, 180)) + (al,))
    for y, w in ((2, 2), (3, 4), (4, 6), (5, 4), (6, 6), (7, 8), (8, 6), (9, 8), (10, 10)):
        o = int(round(get('tip', 0) * (11 - y) / 8)); r(56 - w // 2 + o, y, w, 1, PINE); r(56 - w // 2 + o, y, max(w // 3, 1), 1, PINEL)
    r(55, 11, 2, 1, WOOD); r(55 + int(round(get('tip', 0) * 1.2)), 0, 2, 2, F4 if get('twinkle', 0) % 2 else GOLD)
    for i, (x, y) in enumerate(((55, 4), (57, 6), (53, 7), (56, 8), (53, 10), (59, 10))):
        if (i + a['twinkle']) % 2 if 'twinkle' in a else wave(2 + i % 4, f, i * 1.9) > -.4: r(x + int(round(get('tip', 0) * (11 - y) / 8)), y, 1, 1, F4 if 'twinkle' in a and i % 3 == 0 else BULBS[i % 4])
    for x, y in get('snow', ()): r(x, y, 1, 1, (244, 248, 255, 255))

    # presents
    gl, gr = get('giftL', 0), get('giftR', 0)
    r(6, 39 - gl, 11, 9, CREAM)
    for k in range(3): r(7 + k * 4, 39 - gl, 1, 9, GREEN)
    r(10, 39 - gl, 2, 9, RED); r(8, 37 - gl, 2, 2, RED); r(12, 37 - gl, 2, 2, RED); r(10, 38 - gl, 2, 1, REDD)
    r(59, 38 - gr, 10, 10, GREEND); r(59, 38 - gr, 10, 1, GREEN)
    for x, y in ((60, 40), (66, 40), (61, 43), (67, 43), (60, 46), (66, 46)): r(x, y - gr, 1, 1, CREAM)
    r(63, 38 - gr, 2, 10, GOLD); r(61, 36 - gr, 2, 2, GOLD); r(65, 36 - gr, 2, 2, GOLD); r(63, 37 - gr, 2, 1, c('c78f22'))

    # wrapping paper: flat sheet, curled corner, and the roll it came from
    r(6, 45, 60, 6, RED); r(5, 50, 60, 1, CREAM); k = get('curl', 0); r(64, 46, 4, 3, RED); r(66, 45 - k, 4, 2 + k, RED); r(65, 49, 2, 1, CREAM); r(67, 48, 1, 1, CREAM); r(68, 47, 2, 1, CREAM)
    if k: r(67, 45 - 2 * k, 4, 1 + k, RED); r(67, 44 - 2 * k, 4, 1, CREAM)
    for x in range(9, 66, 5): r(x, 48 + (x // 5) % 2, 2 if (x // 5) % 3 else 1, 1, GOLD if (x // 5) % 3 else CREAM)
    ro = get('roll', 0)
    r(3 + ro, 43, 9, 7, RED); r(3 + ro, 43, 9, 1, c('e2564f')); r(8 + 2 * ro, 45, 1, 1, GOLD); r(10 + ro, 47, 1, 1, CREAM)
    r(1 + ro, 43, 5, 7, CREAM); r(2 + ro, 44, 3, 5, REDD); r(3 + ro, 45, 1, 3, CREAM)

# ---------------------------------------------------------------- the list: title, what he wears, how long each thing reacts (in drawings, 8 a second), and where to click
# later areas lie on top of earlier ones; the cat's own areas go on last (cat.py). 'look': things that also make him look down.
LENS = dict(ball=21, cake=28, clock=28, chick=24, pumpkin=12, mug=20, melon=14, gift=12, present=20)
LITTLE = ['h.h', 'hhh', '.h.']
def adoption(v, f, a):                                    # the day he came home
    ground(v, '8f6040', 'bb8658')
    panel(v, [(5, 'f3c9a0'), (37, 'fbf0de')]); v.r(5, 36, 62, 1, 'ffffff')
    for y in range(12, 36, 6):
        for x in range(8 + (y // 6) % 2 * 4, 66, 8): v.r(x, y, 1, 1, 'e8b48a')
    for x in range(11, 66, 9): v.r(x, 39, 1, 6, 'e6d6bd')
    i = a.get('wall')                                     # hearts drift up the wall
    for k in range(0 if i is None else 14):
        q = i - k % 5
        if 0 <= q < 14: v.rows(7 + (k * 17) % 56, 38 - q * 2.3 - (k * 5) % 9, LITTLE, {'h': ('e8506a', 'ff8a9c', 'f2b93b')[k % 3]})
    i = a.get('photo'); o = 0 if i is None else round(1.4 * math.sin(i * 1.1) * (1 - i / 20))                  # him, the day he was picked
    v.r(24, 9, 1, 3, 'c9a07a'); v.r(16 + o, 12, 17, 15, '9a6434'); v.r(16 + o, 12, 17, 1, 'c98a50'); v.r(18 + o, 14, 13, 11, 'bfe3ea')
    v.rows(20 + o, 15, ['f.......f', 'ff.....ff', 'fffffffff', 'fddfffddf', 'fyyfffyyf' if i is None or not 4 < i < 9 else 'fyyffffff', 'fykfffkyf' if i is None or not 4 < i < 9 else 'fykfffkkf', 'fffflffff', '.fflnlff.', '..fffff..', '.fffffff.'], {'f': '5d6574', 'y': 'efdf78', 'k': '14151a', 'l': '8a93a3', 'n': '1c1d22', 'd': '2a2d36'})
    if i is not None and 2 < i < 16: v.rows(27 + o, 12 - (i - 2) * .6, LITTLE, {'h': 'e8506a'})
    i = a.get('calendar'); flip = 0 if i is None else [0, 2, 4, 6, 8, 9, 9, 7, 5, 3, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0][i]          # turned to the 22nd
    v.r(56, 10, 12, 13, 'ffffff'); v.r(56, 22, 12, 1, 'd9cbb8'); v.r(56, 9, 12, 3, 'd2353f'); v.r(58, 8, 1, 2, '6b5a50'); v.r(65, 8, 1, 2, '6b5a50')
    for x in (58, 62): v.rows(x, 13, ['xxx', '..x', 'xxx', 'x..', 'xxx'], {'x': '3a3338'})
    v.rows(60, 19, LITTLE, {'h': 'e8506a'})
    if flip: v.r(56, 12, 12, 11 - flip, 'fbf4ea'); v.r(56, 22 - flip, 12, 1, 'd9cbb8')
    i = a.get('banner')                                   # WELCOME HOME
    v.r(3, 1, 66, 1, 'f4e8d2')
    for k, ch in enumerate('WELCOME HOME'):
        o = 0 if i is None else -1 if (i - k // 2) in (0, 1) else 1 if (i - k // 2) == 2 else 0; o += 1 if wave(1, f, k * .5) > .5 else 0
        x = 6 + k * 5.05
        if ch == ' ': v.rows(x + .5, 3 + o, LITTLE, {'h': 'e8506a'}); continue
        wide = 2 if ch == 'W' else 0; v.r(x - .5 - wide, 2 + o, 5 + wide, 7, ('2f8f86', 'd86a3a', 'c94a66', '3f78b8')[k % 4]); v.rows(x + .5 - wide, 3 + o, FONT[ch], {'x': 'ffffff'})
    mat(v, a, 'b84a5e', 'f4d9c4', lambda x, y: 'f6b7bd' if (x % 8, y) in ((1, 46), (3, 46), (1, 47), (2, 47), (3, 47), (2, 48)) else 'd76a7c' if (x % 8, y) == (6, 48) else None)
    i = a.get('carrier'); d = 0 if i is None else [0, 1, 2, 3, 3, 2, 1, 1, 2, 3, 3, 2, 1, 0, 0, 0, 0, 0, 0, 0][i]             # the carrier he came in, door open
    v.r(0, 35, 14, 16, '6f9fb8'); v.r(1, 34, 12, 1, '8fbdd3'); v.r(0, 35, 14, 1, '8fbdd3'); v.r(0, 43, 14, 1, '4d7d98'); v.r(4, 32, 6, 1, 'e6edf0'); v.r(4, 33, 1, 1, 'e6edf0'); v.r(9, 33, 1, 1, 'e6edf0')
    v.r(2, 37, 9, 12, '2b3440'); v.r(2, 46, 9, 3, 'f4d9c4'); v.r(2, 46, 9, 1, 'ffffff')
    if i is not None and 1 < i < 17: q = min(i - 1, 16 - i, 5); v.rows(2 + q * .8, 39 - (i % 3 == 1), ['.gg...', 'gggggk', 'g.g.g.'], {'g': 'c9ced6', 'k': 'f58aa8'})          # a toy mouse in there
    for y in range(37, 49): v.r(11 + d // 2, y, 1, 1, 'e6edf0')
    for y in (37, 40, 43, 46, 48): v.r(11 + d // 2, y, 3 + d // 2, 1, 'e6edf0')
    v.r(13 + d, 37, 1, 12, 'e6edf0')
    i = a.get('post'); s = at(SWAY, i) + .8 * wave(2, f)       # his scratching post, a feather on a string
    v.r(62, 24, 5, 24, 'd9b48a'); [v.r(62, y, 5, 1, 'b98f62') for y in range(25, 48, 2)]; v.r(58, 22, 13, 3, 'c94a66'); v.r(58, 22, 13, 1, 'e8788e')
    for k in range(8): v.r(70 + s * k / 8, 25 + k, 1, 1, 'f4e8d2')
    v.rows(69 + s, 32, ['.t.', 'ttt', 'yty', '.y.'], {'t': '2f8f86', 'y': 'f2b93b'})
    i = a.get('bowl')                                     # dinner
    v.r(57, 45, 14, 5, 'd2353f'); v.r(56, 49, 16, 2, 'b02632'); v.r(57, 45, 14, 1, 'ef6a68'); v.rows(62, 46, LITTLE, {'h': 'ffffff'}); v.r(58, 44, 12, 1, 'a8703f')
    for k in range(9): v.r(58 + k * 1.3, 43 + (k * 2) % 2 - (k % 3 == 1), 2, 1, ('c98a50', '8a5a34')[k % 2])
    for k in range(0 if i is None else 16):
        q = i - 1 - k % 5
        if 0 <= q < 10: v.r(60 + (k * 3) % 9, 30 + q * 1.5, 1, 1, ('c98a50', '8a5a34', 'e0a860')[k % 3])

def S(title, draw, hat, **areas): return dict(title=title, draw=draw, hat=hat, areas=areas, len={k: LEN[k] if draw is christmas else LENS.get(k, 20) for k in areas})
SCENES = dict(
    newyear=S("New Year's Eve", newyear, 'tophat', sky=[(5, 0, 62, 51)], city=[(21, 19, 20, 32), (52, 18, 15, 32)], clock=[(3, 0, 20, 48)], mat=[(0, 45, 72, 9)], gift=[(0, 36, 12, 15)], bottle=[(58, 26, 8, 25)], glass=[(66, 36, 6, 15)]),
    birthday=S('Birthday', birthday, 'cone', wall=[(5, 0, 62, 51)], balloonsL=[(0, 11, 29, 20), (8, 24, 8, 14)], balloonsR=[(56, 11, 16, 20)], banner=[(0, 0, 72, 11)], mat=[(0, 45, 72, 9)], present=[(0, 35, 15, 16)], cake=[(57, 31, 15, 20)]),
    valentine=S("Valentine's Day", valentine, 'bow', wall=[(5, 0, 62, 51)], heart=[(14, 8, 21, 22)], garland=[(0, 0, 72, 13)], mat=[(0, 45, 72, 9)], roses=[(1, 22, 14, 29)], chocolates=[(57, 37, 15, 14)]),
    stpatrick=S("St. Patrick's Day", stpatrick, 'leprechaun', rainbow=[(4, 0, 64, 51)], clouds=[(40, 0, 14, 6), (55, 28, 13, 7)], cottage=[(19, 9, 15, 24)], mat=[(0, 45, 72, 9)], pot=[(0, 35, 14, 16)], clover=[(57, 32, 15, 19)]),
    easter=S('Easter', easter, 'bunny', sky=[(5, 0, 62, 51)], hill=[(5, 30, 62, 17)], eggs=[(5, 24, 14, 9), (28, 25, 6, 7)], bunny=[(18, 11, 12, 19)], mat=[(0, 45, 72, 9)], basket=[(0, 29, 14, 22)], chick=[(59, 34, 13, 17)]),
    july4=S('Fourth of July', july4, 'starhat', sky=[(5, 0, 62, 51)], bunting=[(0, 0, 72, 7)], flag=[(3, 7, 23, 41)], mat=[(0, 45, 72, 9)], melon=[(0, 39, 14, 12)], grill=[(58, 29, 14, 22)]),
    halloween=S('Halloween', halloween, 'witch', moon=[(5, 0, 62, 51)], house=[(2, 9, 18, 40)], grave=[(22, 21, 11, 11)], tree=[(55, 5, 17, 33)], mat=[(0, 45, 72, 9)], candy=[(0, 38, 14, 13)], jack=[(57, 35, 15, 16)]),
    adoption=S('Adoption Day', adoption, 'collar', wall=[(5, 0, 62, 51)], photo=[(15, 9, 19, 19)], calendar=[(55, 7, 14, 17)], banner=[(0, 0, 72, 10)], mat=[(0, 45, 72, 9)], carrier=[(0, 31, 17, 20)], post=[(57, 22, 15, 22)], bowl=[(56, 41, 16, 10)]),
    thanksgiving=S('Thanksgiving', thanksgiving, None, wall=[(5, 0, 62, 51)], turkey=[(13, 9, 23, 23)], garland=[(0, 0, 72, 9)], mat=[(0, 45, 72, 9)], harvest=[(0, 31, 15, 20)], pie=[(58, 27, 14, 24)]),
    christmas=S('Christmas', christmas, None, fire=[(9, 16, 54, 34)], lights=[(5, 11, 62, 8)], candles=[(9, 0, 14, 12)], tree=[(48, 0, 16, 12)], stockL=[(11, 18, 8, 11)], stockR=[(56, 18, 8, 11)], paper=[(0, 43, 72, 11)], giftL=[(5, 36, 13, 9)], giftR=[(57, 35, 13, 11)]),
)
LOOK = ('mat', 'paper')
# things that also move by themselves in the loop, and the part of the picture that movement covers (None: the click area). While one of these
# reacts it is swapped out whole, so its ordinary self doesn't show beside it; everything else only covers what differs at each moment.
MOVING = dict(
    newyear=dict(glass=None), birthday=dict(balloonsL=(0, 10, 30, 38), balloonsR=(55, 11, 17, 32), banner=None, cake=None), valentine=dict(heart=(13, 7, 23, 34), garland=None),
    stpatrick=dict(clouds=(38, 0, 32, 36), cottage=(19, 5, 15, 26), pot=None, clover=None), easter=dict(sky=(5, 4, 66, 15), bunny=(18, 8, 13, 24)), july4=dict(flag=None, grill=(58, 22, 14, 29)),
    halloween=dict(house=None, tree=None, jack=None), adoption=dict(post=None, banner=None), thanksgiving=dict(turkey=None, pie=None), christmas=dict(fire=None, candles=None, lights=None, tree=(47, 0, 18, 12)))

def room(key, f, a={}, party=False):
    v = Canvas(); SCENES[key]['draw'](v, f % N, a, *([True] if party else [])); return v.g
