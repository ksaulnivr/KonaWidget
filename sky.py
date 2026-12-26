# The sky behind the everyday rooms, and the weather in front of them. Seven weathers at five times of day; f is the drawing in the 10 s loop,
# i how many drawings ago the sky was clicked.
import math
from rooms import *
TIMES, WEATHERS = ('dawn', 'morning', 'noon', 'dusk', 'night'), ('clear', 'cloudy', 'rain', 'storm', 'snow', 'fog', 'wind')
BANDS = dict(
    clear=(['7f8cc4', 'bda3cb', 'f4bcbd', 'ffe0c4'], ['86c6ec', 'a8d9f0', 'cfeaee', 'fdf0cd'], ['6cc5f0', '8fd6f5', 'b8e8f7', 'dcf3f4'], ['55508f', 'a5629b', 'f0906c', 'ffc985'], ['0f1433', '172049', '243060', '364478']),
    cloudy=(['7a80a8', 'a797b8', 'd3b0b8', 'ecccc0'], ['a9c4d4', 'bed2dc', 'd3e0e2', 'eee8d6'], ['9fbfd3', 'b3cddc', 'c8dbe4', 'dae6ea'], ['5b5680', '8f6a8f', 'c98882', 'e3ab8c'], ['151a33', '1d2442', '293252', '374164']),
    rain=(['5f6684', '7d7a96', '9d8f9f', 'b8a5a6'], ['6f8494', '8597a4', '9eadb4', 'b9bfb8'], ['64798b', '788c9c', '8fa1af', 'a6b5c0'], ['4d4a68', '6f607c', '92747f', 'ad8a86'], ['12172a', '1a2137', '252d45', '313a54']),
    storm=(['454861', '5a5870', '726a7e', '8c7e88'], ['525c6e', '667080', '7d8590', '989c9c'], ['4d5669', '5f697c', '737d8e', '8a93a1'], ['3a3550', '514761', '6e5a70', '8a6f78'], ['0d1020', '141829', '1d2235', '282e44']),
    snow=(['8087ab', 'a39fbd', 'c4b4c6', 'dfcad0'], ['93a9c0', 'a9bccf', 'c0cfdb', 'dbe1e2'], ['8aa1b8', '9db2c6', 'b3c5d5', 'c9d6e1'], ['6a6488', '8f7c99', 'b597a4', 'd3b3ae'], ['1c2340', '262f50', '333e62', '434f74']),
    fog=(['a7a5b8', 'bcb3c0', 'd2c3c8', 'e4d5d0'], ['c6ced2', 'd1d7d8', 'dedfd9', 'ece8da'], ['c4ccd1', 'ccd4d8', 'd5dbde', 'dde2e4'], ['8f8494', 'a8949b', 'c2a8a2', 'd3bba9'], ['2c3345', '343c4f', '3e475a', '495266']))
BANDS['wind'] = BANDS['clear']
CLOUD = dict(clear=(('ffe6e0', 'd9a9bd'), ('ffffff', 'e3e6e4'), ('ffffff', 'd6ecf7'), ('ffd9b8', 'd98f8f'), ('4a5788', '35406b')), cloudy=(('ecd2d6', 'a893ae'), ('f4f5f2', 'cfd6d8'), ('f4f7f9', 'cfdbe2'), ('f0b9a0', 'b0808f'), ('4a5578', '363f5f')), rain=(('a9a0ae', '777389'), ('b9c3c9', '8c99a3'), ('b4c0ca', '8797a5'), ('a58d98', '776a80'), ('3f4964', '2c344c')),
    storm=(('6c677c', '42415a'), ('727a88', '444b5a'), ('6b7486', '3f4657'), ('6b5b74', '3d364d'), ('2f3650', '1b2036')), snow=(('e4d6de', 'ab9fb8'), ('f0f3f4', 'c9d3da'), ('eef3f7', 'c6d3de'), ('d9c0c4', 'a68f9f'), ('56617f', '3f4866')))
CLOUD['wind'] = CLOUD['clear']; CLOUD['fog'] = CLOUD['snow']
BIG = ['.....wwww.......', '...wwwwwwww.ww..', '.wwwwwwwwwwwwww.', 'wwwwwwwwwwwwwwww', 'wwwwwwwwwwwwwwww', '.ssssssssssssss.', '...sssss..sss...']
MID = ['....www.....', '..wwwwwwww..', '.wwwwwwwwww.', 'wwwwwwwwwwww', '.ssssssssss.']
LEN = 20
OPEN = LAND                                               # in these pictures: nothing here but sky, so the widget may put the moon, a meteor or a rainbow there
MOON = ((28, 12), (46, 11))                               # the two places it can stand, whichever is clear of the room (also in KonaWidget.cs)

SUN = dict(dawn=(29, 27), morning=(29, 14), noon=(46, 11), dusk=(29, 25))                  # where it stands (also in KonaWidget.cs)
PARTS = ('stars', 'mist', 'clouds')                         # the sun is drawn by the widget itself while it moves
def sky(time, weather, f, i=None, only=None):             # only: just that one of the parts, on nothing, so the widget can move them about while the sky changes
    v = Canvas(OPEN); t = TIMES.index(time); w = weather; do = lambda part: only in (None, part)
    if not only: [v.r(0, y, W, H - y, col) for y, col in zip((0, 13, 21, 29), BANDS[w][t])]
    cw, cs = CLOUD[w][t]; put = lambda x, y, art: v.rows(x, y, art, {'w': cw, 's': cs}); open_ = w in ('clear', 'wind')
    if do('stars') and time == 'night' and w in ('clear', 'wind', 'cloudy'):
        for k in range(34 if open_ else 12):
            x, y = 6 + rnd(k, 2) * 60, 6 + rnd(k, 2, 5) * 21
            if min(math.hypot(x - mx, y - my) for mx, my in MOON) > 6.6: v.r(x, y, 1, 1, 'fff6d0' if wave(1 + k % 3, f, k * 1.7) > -.5 else '7f86b8')
    v.level = IN
    if do('mist') and w == 'fog' and (time == 'night' or i is not None and time != 'dusk'): show = 0 if i is None else math.sin(math.pi * i / 19); v.disc(46, 12, 4.5, c('f7f3e0', int(60 + 170 * show)))          # a pale disc through the fog
    if do('sun') and time in ('morning', 'noon') and open_:             # the sun, still low in the morning; click and it puts its shades on
        sx, sy = (46, 11) if time == 'noon' else (29, 14)
        if time == 'morning': v.disc(sx, sy, 7.5, 'fbeec2')
        for k in range(8):
            q = k * math.pi / 4 + (f / N * math.pi / 2) + (0 if i is None else i * math.pi / 20); n = 7 + (1 if (f // 4 + k) % 2 else 0) + at([1, 2, 3, 3, 2, 3, 3, 2, 3, 3, 2, 2, 1, 1], i)
            for d in range(6, n): v.r(sx - .5 + math.cos(q) * d, sy - .5 + math.sin(q) * d, 1, 1, 'ffe27a')
        v.disc(sx, sy, 4.5, 'ffd23f'); v.r(sx - 3, sy - 3, 3, 1, 'fff0a0')
        if i is not None and 1 < i < 18: v.r(sx - 4, sy - 1, 9, 1, '14151a'); v.r(sx - 3, sy, 3, 1, '14151a'); v.r(sx + 1, sy, 3, 1, '14151a'); v.r(sx - 1, sy + 2, 3, 1, 'd98a1f')
    if do('sun') and time == 'dawn' and w in ('clear', 'wind', 'cloudy'):  # barely up, behind the mist
        up = 0 if i is None else 5 * math.sin(math.pi * i / 19); v.disc(29, 27 - up, 7, 'ffd3bd'); v.disc(29, 27 - up, 5, 'fff3d0')
    if do('mist') and time == 'dawn' and w not in ('rain', 'storm'):
        for x in range(W):
            for y, k, p in ((22, .16, 0), (25, .11, 2), (28, .14, 4)):
                if math.sin(x * k + p + 2 * math.pi * f / N) > -.2: v.r(x, y, 1, 1 + (y > 24), c('fff1ea', 150))
    if do('sun') and time == 'dusk' and w in ('clear', 'wind', 'cloudy'):
        v.disc(29, 25, 8, 'f7a873'); v.disc(29, 25, 6, 'ffe39a')
    if not do('clouds'): return v.g
    if w == 'clear': o = 2 * wave(1, f); put((40 if time == 'morning' else 7 if time == 'night' else 20) + o, 17 if time == 'night' else 8, MID); cloud(v, 57 - o, 15, cw, cs, 0)
    if w == 'wind':
        for x, y, art in ((0, 8, MID), (32, 14, MID[1:]), (62, 10, MID)): put((x + f / N * 90 + (0 if i is None else 0)) % 90 - 14, y, art)
    if w in ('cloudy', 'rain', 'storm', 'snow'):
        rumble = 0 if i is None or w == 'storm' else (i % 2) * 2 - 1 if i < 14 else 0
        for x, y, art, p in ((4, 13, MID, 0), (56, 14, MID, 1.5), (2, 5, BIG, 3), (52, 4, BIG, 4.2), (17, 9, BIG, 2.2)): put(x + 2.4 * wave(1, f, p), y, art)
        if w != 'cloudy': [put(x + 2 * wave(1, f, x), 2, BIG) for x in (10, 26, 41)]
        x = 34 + 2.4 * wave(1, f) + rumble; y = 7; put(x, y, BIG)
        if i is not None and w != 'storm' and i < 17:       # it grumbles back
            v.r(x + 4, y + 2, 1, 1, '3a4252'); v.r(x + 10, y + 2, 1, 1, '3a4252'); v.r(x + 3, y + 1, 2, 1, '3a4252'); v.r(x + 10, y + 1, 2, 1, '3a4252'); v.r(x + 6, y + 4 - i % 2, 3, 1 + i % 2, '3a4252')
            for k in range(5 if w == 'cloudy' else 0): q = i - 3 - k; 0 <= q < 9 and v.r(x + 3 + k * 2, y + 7 + q * 2, 1, 2, '6fb0e0')
    if w == 'storm' and i is not None and i < 7:           # one flash, and a bolt
        if i == 1: v.g[..., :3] = np.uint8(v.g[..., :3] * .55 + np.array([225, 228, 245]) * .45)
        if 1 <= i < 5:
            x = 24
            for y in range(9, 32): x += (1, -1, -1, 1, 1, -1, 0)[(y * 5 + y // 4) % 7] + (2 if y == 18 else 0); v.r(x, y, 2 if i < 3 else 1, 1, 'fff9d6' if i < 4 else 'c9c2e8')
            for k in range(5): v.r(27 + k, 19 + k, 1, 1, 'fff9d6')
    if i is not None and time == 'dawn' and w not in ('rain', 'storm', 'snow'):          # the first birds
        for k in range(7): v.rows(64 - i * 3.6 + k * 5, 8 + (k * 5) % 9 + 1.5 * math.sin(i * .7 + k), ['b.b', '.b.'] if (i + k) % 2 else ['...', 'bbb'], {'b': '5a5478'})
    if i is not None and time == 'dusk' and w not in ('rain', 'storm', 'snow'):          # geese going home
        for k, (dx, dy) in enumerate(((0, 0), (-4, -2), (-4, 2), (-8, -4), (-8, 4), (-12, -6), (-12, 6))): v.rows(i * 4.6 - 4 + dx, 13 + dy, ['g.g', '.g.'] if (i + k) % 2 else ['.g.', 'g.g'], {'g': '3f3448'})
    if i is not None and time == 'night' and open_:        # shooting stars
        for s, x, y in ((0, 18, 7), (6, 34, 5), (11, 24, 12)):
            for k in range(6): q = i - s; 0 <= q < 7 and v.r(x + q * 4 - k * 2, y + q * 1.5 - k * .75, 2, 1, 'ffffff' if k < 2 else 'b9c4f0' if k < 4 else '5a6598')
    if i is not None and time in ('morning', 'noon') and w == 'wind':    # a kite
        x, y = -6 + i * 4.4, 15 + 4 * math.sin(i * .8); v.rows(x, y, ['..r..', '.rrr.', 'yyyyy', '.bbb.', '..b..'], {'r': 'e0364f', 'y': 'ffd257', 'b': '3f8fe0'}); [v.r(x - 1 - k, y + 5 + round(math.sin(i + k)) + k // 2, 1, 1, 'e0364f' if k % 3 else 'ffd257') for k in range(8)]
    return v.g

# ---------------------------------------------------------------- in front of the room. Clear = nothing there.
KINDS = ('rain', 'storm', 'snow', 'fog', 'wind', 'fireflies')
PUDDLES = ((3, 10), (27, 9), (57, 12))

def streaks(v, f, n, turns, slant, seed, col, life=None):
    for k in range(n):
        if life is None: p = (f / N * turns + k * .56984) % 1                     # evenly scattered, never in clumps
        else:
            p = (life - k % 6) / 9
            if not 0 <= p < 1: continue
        x = (k * .754878 + seed * .1) % 1 * (W + 16) - 4 - slant * p * 14; y = -4 + p * 58
        for j in range(4): v.r(x - slant * j * .3, y + j, 1, 1, col)

def flakes(v, f, n, seed, life=None):
    for k in range(n):
        p = (f / N * (1 + k % 2) + k * .56984) % 1 if life is None else (life - k % 7) / 14
        if 0 <= p < 1: v.r((k * .754878 + seed * .1) % 1 * W + 3 * wave(1 + k % 3, f, k), p * 53, 1 + (k % 5 == 0), 1, 'ffffff')

def leaves(v, f, n, seed, life=None):
    for k in range(n):
        p = (f / N * (3 + k % 2) + rnd(k, seed)) % 1 if life is None else (life - k % 6) / 11
        if 0 <= p < 1: v.r(-4 + p * 82, 10 + rnd(k, seed, 1) * 36 + 4 * math.sin(p * 9 + k), 1 + (f + k) % 2, 1, ('9bbf5a', 'e0a02c', 'd9722b')[k % 3])

SOME = dict(rain=(7, 24), storm=(10, 36), snow=(6, 20), wind=((1, 3), (3, 8)), fireflies=(3, 7))      # how many are out at first, and a little later; the same ones are still there when it is in full swing
def few(kind, f, n):                                      # it is starting, or nearly over. n: 0 a few, 1 some
    v = Canvas(); m = SOME[kind][n]
    if kind in ('rain', 'storm'): streaks(v, f, m, 8 if kind == 'rain' else 12, .5 if kind == 'rain' else 1.6, 3, c('e3f2fd', 225))
    if kind == 'snow': flakes(v, f, m, 1)
    if kind == 'wind': gusts(v, f, m[0]); leaves(v, f, m[1], 4)
    if kind == 'fireflies': fireflies(v, f, m)
    return v.g

def gusts(v, f, n):
    for k in range(n):
        p = (f / N * (4 + k % 3) + k * .37) % 1; x = -14 + p * 100; y = 9 + (k * 17) % 34
        for j in range(11): v.r(x + j, y + round(math.sin((x + j) * .12 + k)), 1, 1, c('ffffff', 150 if 2 < j < 9 else 90))

def fireflies(v, f, n):
    for k in range(n):
        if wave(2 + k % 3, f, k * 1.9) > .1: v.r(6 + rnd(k, 6) * 60 + 3 * wave(1, f, k), 22 + rnd(k, 6, 1) * 25 + 2 * wave(2, f, k * 2), 1, 1, 'eaff8a' if wave(2 + k % 3, f, k * 1.9) > .5 else 'b5cf5a')

def weather(kind, f):
    v = Canvas()
    if kind in ('rain', 'storm'):
        streaks(v, f, 54 if kind == 'rain' else 84, 8 if kind == 'rain' else 12, .5 if kind == 'rain' else 1.6, 3, c('e3f2fd', 225))
        for k, (x, w) in enumerate(PUDDLES):                                          # rings on the puddles
            q = (f // 3 + k * 4) % 9
            if q < 4: v.r(x + w // 2 - q, 51, 1, 1, 'e6f4fc'); v.r(x + w // 2 + q, 51, 1, 1, 'e6f4fc')
    if kind == 'snow': flakes(v, f, 46, 1)
    if kind == 'fog':
        for y in range(8, 54):
            for x in range(W):
                d = math.sin(x * .13 + y * .5 + 2 * math.pi * f / N) + math.sin(x * .07 - y * .33 - 2 * math.pi * f / N + 2) + (y - 26) * .02
                v.r(x, y, 1, 1, c('e6ebee', 150 if d > 1 else 105 if d > .1 else 60))
    if kind == 'wind':
        gusts(v, f, 6); leaves(v, f, 14, 4)
    if kind == 'fireflies': fireflies(v, f, 12)
    return v.g

def burst(kind, i):                                      # laid over that for a moment when the sky is clicked
    v = Canvas()
    if kind in ('rain', 'storm'): streaks(v, 0, 70, 1, .5 if kind == 'rain' else 1.6, 8, c('e3f2fc', 220), i)
    if kind == 'snow': flakes(v, i * 2, 110, 7, i)
    if kind == 'wind': leaves(v, i, 46, 9, i)
    if kind == 'fireflies': [v.r(36 + (rnd(k, 3) - .5) * 5 * min(i, 12), 34 + (rnd(k, 4) - .7) * 2.8 * min(i, 12), 1, 1, 'eaff8a') for k in range(26) if (i + k) % 5 < 3 and i < 18]
    if kind == 'fog': [v.r(36 + ((k % 2) * 2 - 1) * (i * 2.2 + k), 14 + k * 3, 14 - i // 2, 2, c('ffffff', 130 - i * 6)) for k in range(11)]
    return v.g

def splash(i):                                           # a puddle, stamped in
    v = Canvas()
    for x, w in PUDDLES:
        for k in range(18):
            q = i - k % 3
            if 0 <= q < 11: v.r(x + w / 2 + (rnd(k, x) - .5) * 1.8 * q, 51 - 3.8 * q * (1 - q / 10) * (.5 + rnd(k, x, 2)), 1, 1, '9cc6e2' if k % 2 else 'e6f4fc')
    return v.g

DRY = (0, 0, 3, 0)
OPENING = ((34, .06), (22, .08), (11, .1), (5, .14), (5, .42), (5, .84), (5, 1.06), (5, 1))
def umbrella(i=None, at_=None):                                    # goes up over him when it falls from the sky; DRY is the shelter under it
    v = Canvas(); top, wide = at_ or (5, 1); cx, bottom = 47, top + 11; v.g[bottom:51, max(0, round(47.5 - 19.5 * wide)):round(47.5 + 19.5 * wide)] = DRY; turn = 0 if i is None else i * .35
    v.r(cx, top + 9, 1, 41 - top, 'c9ced6'); v.r(cx, top - 3, 1, 3, 'c9ced6')
    for y in range(top, bottom + 1):
        half = 21 * wide * math.sqrt(1 - ((bottom + 1 - y) / 12.5) ** 2)
        for x in range(round(cx - half), round(cx + half) + 1):
            q = (math.asin(max(-1, min(1, (x - cx) / (half + .5)))) / math.pi + .5) * 6 + turn; k = q % 1
            if y == bottom and .12 < k < .88: continue
            v.r(x, y, 1, 1, ('f2c12e' if y > top + 1 or x > cx - 4 else 'ffe27a') if int(q) % 2 else ('fff6dc' if k < .85 else 'e6d9b0'))
    if i is not None: [v.r(cx + (1 if k % 2 else -1) * (20 + (i - k % 4) * 1.6), 14 + (i - k % 4 - 2) ** 2 * .35 + k % 3, 1, 1, 'd3e8f8') for k in range(12) if 0 <= i - k % 4 < 9]
    return v.g

def puddles(cut, f):                                      # what is left on the ground after the rain; cut: how far they have dried up from each end, 0 to 5
    v = Canvas()
    for k, (x, w) in enumerate(PUDDLES):
        w -= cut * 2; x += cut
        if w < 2: continue
        v.r(x, 51, w, 1, '9cc6e2'); v.r(x + 1, 52, w - 2, 1, '7fb2d6') if cut < 4 else None
        q = (f // 4 + k * 5) % 20; v.r(x + q % w, 51, 1, 1, 'e6f4fc') if q < w else None                                     # the light on it
    return v.g

METEORS = ((58, 6, -3.4, 1.5), (10, 7, 3.6, 1.3), (44, 5, -3., 1.9), (22, 6, 3.2, 1.8), (63, 13, -3.8, 1.))
def meteor(k, i):                                         # one shooting star, 9 drawings long
    v = Canvas(); x, y, dx, dy = METEORS[k]
    for j in range(9):
        q = i - j * .45
        if 0 <= q and i - j * .45 < 6.5: v.r(x + dx * q, y + dy * q, 2 if j < 3 else 1, 1, 'ffffff' if j < 2 else 'c9d2f6' if j < 4 else '8a94cc' if j < 7 else '5a6598')
    return v.g

def birds(i):                                             # a few birds, for a click on the sky while it is changing
    v = Canvas(); [v.rows(64 - i * 3.8 + k * 5, 9 + (k * 5) % 9 + 1.5 * math.sin(i * .7 + k), ['b.b', '.b.'] if (i + k) % 2 else ['...', 'bbb'], {'b': '5a5478'}) for k in range(5)]; return v.g
