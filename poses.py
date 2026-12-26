# The other ways he sits and sleeps. Same head, same fur, same places on the grid as cat.py; f is the drawing in the 10 s loop,
# a what he is doing (see react in cat.py), hat what he wears that day.
from cat import *
import numpy as np
SAME = 'lie loaf'.split()                                 # drawn in cat.py
BOX, BOXD, BOXL, BOXIN = 'c99c66', 'a67a48', 'dfb981', '5a4028'

def sit(v, f, a, hat):                                    # upright: narrow shoulders, wide hips, front legs straight down between his hind feet
    b = breath(f); u = swish(f, a); washing = 'wash' in a; k = a.get('wash', 0) % 8
    hx, hy = 36 + a.get('hx', 0), 16 + a.get('hy', -1 if wave(4, f, -.9) > .55 else 0)
    if washing: hx += (0, 0, 1, 1, 1, 1, 0, 0)[k]; hy += (1, 1, 1, 0, 0, 0, 1, 1)[k]
    q = 30 + (36 - a['rub']) * .9 if 'rub' in a else -99  # a hand down his side
    n = max(0, u - 1); over(v, lambda g: limb(g, [(40, 48), (33, 48), (29.5, 46), (28.6, 42 - n * .5), (29.2 + n * .2, 38 - u * .5 - n * .7), (30.6 - n * .3, 35.5 - u * .6 - n * .9)], 3, 3))      # tail, round and up
    def torso(g):
        r, _ = tools(g)
        for y in range(28, 50): w = np.interp(y, (28, 30, 33, 38, 40, 42, 45, 49), (5.8, 6.8, 8.5 + .3 * b, 8.8 + .4 * b, 10.2, 11.8, 13, 13)); s = 1.8 * math.exp(-((y - q) / 4) ** 2) * min(1, max(0, (47 - y) / 8)); x0 = round(47 - w); r(x0, y, round(47 + w + s) - x0, 1, FUR)
    over(v, torso)
    rim(v); foot(v, 33, 47, 5, 3, 1); foot(v, 56, 47, 5, 3, 1)                                                             # hind feet, out to the sides
    def leg(g, x, n):                                     # straight down; n: how far he has picked the paw up, 0 to 10
        limb(g, [(x + 2.5, 38), (x + 2.5, 42 - n * .4), (x + 2.5, 46 - n)], 4.4, 4.4) if n <= 5 else None; paw(g, x, 45 - n, 5, 5, 0 if n > 5 else 2)
        if n > 5: beans(g, x, 45 - n)
    n = {s: round(min(10, 2.6 * a.get(s, 0))) for s in ('pawL', 'pawR')}
    for s, x in (('pawR', 48), ('pawL', 41)):
        if n[s] < 1 and not (washing and s == 'pawR'): over(v, lambda g: leg(g, x, 0)); foot(v, x, 46, 5)
    crease(v, [(40, 41), (40, 45)], [(53, 41), (53, 45)], [(46, 42), (46, 45)], [(47, 42), (47, 45)])      # his front legs
    if not any(n.values()): crease(v, [(46, 46), (46, 49)], [(47, 46), (47, 49)], col=SHADE)
    over(v, lambda g: (head(g, hx, hy, look(f, a), a.get('earL', 0), a.get('earR', 1 if f in (44, 46, 47, 49) else 0), a.get('yawn', 0)), wear(*tools(g), hat, hx, hy) if hat else 0), True)
    for s, x in (('pawR', 48), ('pawL', 41)):
        if n[s] >= 1: over(v, lambda g: leg(g, x, n[s]), True, (x + 2.5, 36.5, 3) if n[s] < 5 else None)
    if washing:                                           # licks his wrist, then wipes it over his cheek and eye, elbow out
        x, y = hx + (10, 11, 13, 15, 16, 16, 14, 12)[k], hy + (12, 11, 10, 8, 6, 7, 9, 11)[k]
        over(v, lambda g: (limb(g, [(50.5, 37), (54.6 + (x - hx - 13) * .3, 38), (x + 2.6, y + 2.5)], 4.4, 3.8), oval(g, x + 2.5, y + 2, 2.8, 2.4)), True, (50.5, 37.5, 2.6))
        for row in v.g[26:36]:                            # no daylight between his arm and his neck
            on = np.nonzero(row[45:, 3])[0]; gap = np.arange(W) >= 45; gap[45 + on.max():] = False; row[gap & (row[:, 3] == 0)] = SOFT
        if k in (7, 0, 1): tools(v)[0](x - 1, y, 2, 2, TONGUE)
    hearts(v, a, 14, -13)

def curl(v, f, a, hat):                                   # curled up tight, chin on the floor, tail round the front of him, fast asleep
    b = breath(f, 2); u = a.get('tail', 0); hx, hy = 19 + a.get('hx', 0), 35 + min(a.get('hy', 0), 0); push = stroke(a, lambda q: q + 21, 8)
    back = [(27, 41), (31, 36), (38, 32.8), (46, 31.8), (54, 33.4), (60, 38), (63.4, 43.5), (65, 48)]
    over(v, lambda g: hill(g, smooth(back, 27, 64, lambda x: push(x) - 1.1 * b * math.exp(-((x - 42) / 10) ** 2)), 64)); tools(v)[0](63, 49, 1, 1, NONE)
    over(v, lambda g: limb(g, [(60, 47), (57, 48), (50, 48 - u * .15), (46.5 - u * .1, 48 - u * .65), (45 + u * .2, 48 - u * 1.2)], 3, 3), True, (61, 47, 4)); crease(v, [(55, 38.5), (51.6, 39.6), (49, 42), (48.4, 45)])      # tail; thigh
    rim(v); over(v, lambda g: head(g, hx, hy, look(f, a, True), a.get('earL', 0), a.get('earR', 1 if f in (50, 52) else 0), a.get('yawn', 0)), True)
    asleep(v, hat, hx, hy)
    if not a:                                             # z z
        for k in range(2):
            p = (f / N * 2 + k / 2) % 1; x, y = 20 - 5 * p + 1.5 * wave(2, f, k), 25 - 15 * p
            if .05 < p < .92: v.rows(x - 2, y, ['zzzz', '..z.', '.z..', 'zzzz'] if p > .3 else ['zz'], {'z': c('dfe6f2')})
    hearts(v, a, -3, 4)

def carton(v, dx=0, up_=0, front=True):                  # the box itself, dx blocks along: its open top, or what is in front of him
    r_, rows_ = tools(v); r = lambda x, *q: r_(x + dx, *q); rows = lambda x, *q: rows_(x + dx, *q)
    if not front: rows(24, 32, ['..lllllllllllllllllllllllllllllllllllll..', '.diiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiid.', 'diiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiid', 'iiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiiii'], {'l': BOXL, 'd': BOXD, 'i': BOXIN}); return
    r(24, 36, 41, 14, BOX); r(24, 36, 41, 1, BOXL); r(24, 49, 41, 1, BOXD); r(64, 36, 1, 14, BOXD); r(24, 36, 1, 14, BOXL); r(43, 37, 3, 12, 'e6cfa2'); r(43, 43, 3, 1, 'd3b987')
    rows(28, 42, ['x.x.x', '.....', '.xxx.', 'xxxxx', '.x.x.'], {'x': BOXD}); rows(55, 41, ['..x..', '.xxx.', 'xxxxx', '..x..', '..x..', '..x..'], {'x': BOXD})      # a paw mark, this way up
    for j in range(7): r(23 - j, 35 + (j // 2 if not up_ else -(j // 2)), 1, 3, BOXL if j % 6 else BOXD); r(65 + j, 35 + (j // 2 if not up_ else -(j // 2)), 1, 3, BOX if j % 6 else BOXD)

def box(v, f, a, hat):                                    # if it fits, he sits. a['in']: how far down in it he is, 0 to 24
    r, rows = tools(v); down = a.get('in', 0); sway = a.get('hx', 0); carton(v, 0, 0, False)
    hx, hy = 34 + sway, 21 - (1 if wave(4, f, -.9) > .55 else 0) + (a.get('hy', 0)) + down
    g = Canvas(); oval(g, 45 + sway, hy + 24, 9.2, 14, 2.4, 60); head(g, hx, hy, look(f, a), a.get('earL', 0), a.get('earR', 1 if f in (44, 46, 47, 49) else 0), a.get('yawn', 0)); v.eyes = g.eyes if down < 8 else None
    if hat and hat != 'scarf': wear(*tools(g), hat, hx, hy - 2 * (hat == 'bow'))
    if hat == 'scarf':
        g.r(hx + 3, hy + 12, 16, 1, 'dd5a52'); g.r(hx + 3, hy + 13, 16, 12, 'c23a3a'); [g.r(hx + x, hy + 12, 1, 12, 'f4e8d2') for x in (5, 9, 13, 17)]        # his scarf, as much as shows over the edge
    m = g.g[..., 3] > 0; m[34:] = False; v.g[m] = g.g[m]
    carton(v, 0, 1 if a.get('flap', 0) else 0)
    if down < 5:
        for x, u in ((37, a.get('pawL', 0)), (48, a.get('pawR', 0))): r(x, 40 - u, 5, 1, BOXD); over(v, lambda g: limb(g, [(x + 2.5, 36.4), (x + 2.5, 37.5 - u)], 4.4, 4.4), True, (x + 2.5, 34, 2)); foot(v, x, 35 - u, 5, 5)
    if 'hearts' in a: hearts(v, a, 12, -9)

def stretch(v, i, hat):                                   # between two naps: hips up, chest down, front paws right out, and a big yawn. i 0..23, once
    s = [0, .15, .4, .7, .9, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, .95, .8, .6, .4, .22, .1, .03, 0][i]; sh = i % 2 if 7 < i < 13 else 0; v.eyes = None
    up = lambda p, q: p + (q - p) * s; hx, hy = 36, round(up(26, 31)) + sh
    tail = [(17, up(36, 26))]                             # swings round from down behind him to straight up
    for k in range(5): q = math.radians(up(-58, 62) + up(-5, 7) * k); tail.append((tail[-1][0] - 3.1 * math.cos(q), min(47.6, tail[-1][1] - 3.1 * math.sin(q))))
    over(v, lambda g: limb(g, tail, 3, 3))
    far = Canvas(); over(far, lambda g: (limb(g, [(27, up(38, 31)), (30.5, up(42, 40)), (29, 47)], 4.4, 3.6), paw(g, 27, 47, 6, 3), limb(g, [(up(46, 47), up(42, 43)), (up(50, 58), up(46, 46.4)), (up(52, 65), 47.6)], 4.2, 3.6), paw(g, round(up(50, 63)), 47, 6, 3)))
    far.g[(far.g == FUR).all(-1)] = SOFT; m = far.g[..., 3] > 0; v.g[m] = far.g[m]                                   # his far legs, in his own shade
    back = [(15, up(40.4, 28.4)), (17, up(35.6, 24.2)), (22, up(33, 22)), (31, up(34, 27)), (42, up(33, 37.4)), (52, up(35.6, 41))]
    def trunk(g):
        r, _ = tools(g)
        for x, y in even(smooth(back, 15, 52)): low = np.interp(x, (14, 20, 30, 40, 52), (up(42.4, 33.4), up(44.4, 35.4), up(43.4, 37.6), up(44.4, 45.8), up(43.4, 47))); r(x, y, 1, max(1, round(low) - y), FUR)
    over(v, trunk)
    over(v, lambda g: (oval(g, 20.4, up(41, 32), 5.9, up(6, 7.4)), limb(g, [(up(20, 20.6), up(43, 36)), (up(17, 17.6), up(44.6, 41.6)), (18.4, 47.4)], 5, 3.6), paw(g, 17, 47, 7, 3)))      # near hind leg: thigh, hock, foot
    over(v, lambda g: (limb(g, [(41, up(40, 42)), (up(42, 47), up(45, 46.6)), (up(43, 52), 47.6)], 4.8, 3.8), paw(g, round(up(41, 52)), 47, 6, 3)))      # near front leg
    crease(v, [(up(24, 25), up(36, 28)), (up(27, 28), up(39, 32)), (up(27, 27), up(43, 37))], [(up(39, 38), up(41, 38)), (up(39, 40), up(45, 44))])      # thigh, elbow
    rim(v); y = [0, 0, 0, 0, 0, 1, 2, 3, 3, 3, 3, 3, 3, 2, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0][i]; flat = 1 if 5 < i < 14 else 0
    over(v, lambda g: (head(g, hx, hy, 2 if 4 <= i < 17 else 1 if i in (2, 3, 17, 18) else 0, flat, flat, y), wear(*tools(g), hat, hx, hy) if hat else 0, g.r(0, 48, W, 6, NONE)), True)

DRAW = dict(sit=sit, curl=curl, box=box)
OWN = dict(lie=20, loaf=20, sit=34, curl=22, box=34)       # how long the thing he does by himself now and then lasts

def react_in(pose, name, i):
    if name == 'own':
        n = OWN[pose]
        if pose == 'sit': return dict(wash=i - 2, eyes=2) if 1 < i < n - 3 else dict(eyes=1)          # washes his face
        if pose == 'box': k = [0, 1, 4, 9, 15, 20, 23, 24, 24, 24, 23, 20, 18, 17, 17, 17, 17, 17, 19, 22, 24, 24, 24, 19, 12, 5, 0, -2, -2, -1, 0, 0, 0, 0]; return dict(**{'in': k[i]}, eyes=3 if 22 < i < 31 else 0, flap=1 if 4 < i < 23 else 0)      # hides, peeks, pops back out
        y = ([0, 0, 1, 2, 3, 3, 3, 3, 3, 3, 2, 1] + [0] * 12)[i]; return dict(yawn=y, eyes=2 if 1 < i < 15 or pose == 'curl' else 1, hy=-2 if 3 < i < 9 else -1 if 1 < i < 12 else 0, earL=1 if y > 1 else 0, earR=1 if y > 1 else 0)     # yawns
    if pose == 'box' and name in ('back', 'tail'): return react_in(pose, 'own', min(i, OWN['box'] - 1)) if name == 'back' else dict(eyes=0, flap=(i // 2) % 2, hx=(i // 2) % 2)
    if name in ('held', 'shake'):
        d = (held if name == 'held' else shake)(i)
        if pose == 'curl' and (name == 'held' or i in (0, 13, 14)): d['eyes'] = 1 if name == 'held' or i < 14 else 2      # woken up, and not impressed
        if pose == 'box' and name == 'shake': d['flap'] = (i // 2) % 2 if 1 < i < 11 else 0
        return d
    d = react(name, i)
    if pose == 'curl':                                    # hard to wake
        if name in ('pet', 'back'): d['eyes'] = 2
        elif name in ('nose', 'paws', 'tail', 'ears') : d['eyes'] = d['eyes'] if name == 'nose' and i < 9 else 1 if name in ('tail', 'paws') and 3 < i < 14 else 2
        d.pop('rub', None) if name != 'back' else None
    return d

def drawn(pose, f, a={}, hat=None):                       # his picture, and where his eyes are if they are open
    v = Canvas(); v.eyes = None
    if pose in SAME: draw_cat(v, f % N, a, hat, pose == 'loaf')
    else: DRAW[pose](v, f % N, a, hat)
    return v.g, v.eyes

def leap(v, hx, hy, hat, eyes=0, stretch=0):               # in the air, facing us, paws tucked up; stretch: legs reaching down for the floor
    over(v, lambda g: limb(g, [(40, hy + 25), (34, hy + 27 - stretch), (30, hy + 25 - stretch), (28.4, hy + 21 - stretch)], 3, 3))
    over(v, lambda g: oval(g, hx + 11, hy + 19.5, 8.6, 9.4)); rim(v)
    for x in (hx + 3, hx + 14): foot(v, x, hy + 26 + stretch, 5, 3)
    for x in (hx + 5, hx + 12): foot(v, x, hy + 18 + stretch, 5, 4)
    over(v, lambda g: (head(g, hx, hy, eyes, 1 if stretch else 0, 1 if stretch else 0), wear(*tools(g), hat, hx, hy) if hat else 0), True)

TALL = ('cone', 'tophat', 'leprechaun', 'bunny', 'starhat', 'witch')            # with one of these on he jumps just high enough, so it stays in the picture
SLIDE = [48, 44, 40, 37, 37, 30, 19, 9, 3, 0]
def hop_in(hat):                                          # here comes a box. He looks, goes straight up in the air while it slides in under him, and that is him in it
    import moves; out = []
    for i in range(20):
        v = Canvas(); v.eyes = None; dx = SLIDE[i] if i < 10 else 0
        if i < 3: sit(v, START + i, dict(eyes=3 if i else 0, tail=1 + i, hy=-1 if i else 0), hat)
        elif i < 5: moves.between(v, 'front', 'sit', (.5, .12)[i - 3], hat, eyes=3, dip=(1, 3)[i - 3], qs=dict(tail=(.4, .1)[i - 3]))
        if i < 5: carton(v, dx); out.append(v.g); continue
        if i < 11:
            hy = max((17, 10, 7, 7, 10, 18)[i - 5], 10 if hat in TALL else 0); g = Canvas(); g.eyes = None; leap(g, (36, 35, 35, 34, 34, 34)[i - 5], hy, hat, 3, 1 if i in (5, 10) else 0); carton(v, dx, 1, False); m = g.g[..., 3] > 0; v.g[m] = g.g[m]; carton(v, dx, 1); out.append(v.g); continue
        k = [9, 15, 14, 12, 8, 3, -1, -2, -1][i - 11]; box(v, START + i, {'in': k, 'eyes': 3 if i > 13 and i < 18 else 0, 'flap': 1 if i < 15 else 0}, hat); out.append(v.g)
    return out

def hop_out(hat):                                         # enough of that: up, and it slides off again before he comes down
    import moves; out = []
    for i in range(13):
        v = Canvas(); v.eyes = None
        if i < 2: box(v, START + i, {'in': (3, 6)[i], 'eyes': 0, 'flap': i}, hat)
        elif i < 8:
            dx = (0, 2, 9, 20, 31, 40)[i - 2]; g = Canvas(); g.eyes = None; leap(g, (34, 34, 35, 35, 36, 36)[i - 2], max((16, 9, 7, 8, 11, 17)[i - 2], 10 if hat in TALL else 0), hat, 0, 1 if i in (2, 7) else 0); carton(v, dx, 1, False); m = g.g[..., 3] > 0; v.g[m] = g.g[m]; carton(v, dx, 1)
        else:
            q = i - 8; moves.between(v, 'front', 'sit', (.1, .4, .66, .88, 1)[q], hat, eyes=1 if q < 2 else 0, dip=(3, 1, 0, 0, 0)[q], qs=dict(tail=(.05, .2, .6, .88, 1)[q])); carton(v, 46) if q == 0 else None
        out.append(v.g)
    return out

# ---------------------------------------------------------------- for the packer
CLIPS = list(LEN) + ['own']                               # reactions 1 to 9, the same for every pose
PARTS = dict(                                             # which part of him a click lands on; anything not listed is his back (or the box)
    lie=((0, 28, 12, 21, 'tail'), (25, 44, 8, 5, 'paws'), (39, 39, 21, 10, 'paws'), (36, 22, 23, 15, 'pet'), (37, 16, 9, 7, 'ears'), (47, 16, 9, 7, 'ears'), (42, 31, 10, 6, 'nose')),
    loaf=((14, 44, 36, 5, 'tail'), (40, 39, 17, 5, 'paws'), (36, 24, 23, 15, 'pet'), (37, 18, 9, 7, 'ears'), (47, 18, 9, 7, 'ears'), (42, 33, 10, 6, 'nose')),
    sit=((32, 14, 26, 14, 'pet'), (35, 7, 9, 7, 'ears'), (46, 7, 9, 7, 'ears'), (40, 22, 10, 6, 'nose'), (38, 36, 14, 13, 'paws'), (32, 44, 26, 5, 'paws'), (24, 24, 8, 25, 'tail')),
    curl=((15, 33, 25, 15, 'pet'), (18, 26, 9, 7, 'ears'), (29, 26, 9, 7, 'ears'), (23, 41, 11, 6, 'nose'), (42, 44, 20, 5, 'tail')),
    box=((14, 30, 9, 9, 'tail'), (63, 30, 9, 9, 'tail'), (28, 17, 32, 15, 'pet'), (29, 11, 10, 8, 'ears'), (47, 11, 10, 8, 'ears'), (39, 27, 11, 5, 'nose'), (32, 32, 24, 7, 'paws')))
POSES = ('lie', 'loaf', 'sit', 'curl', 'box')

def length(pose, name): return HELD if name == 'held' else SHAKE if name == 'shake' else OWN[pose] if name == 'own' or (pose == 'box' and name == 'back') else LEN[name]

def awake(f): return {24: 1, 25: 1, 26: 2, 27: 2, 28: 2, 29: 2, 30: 2, 31: 1, 32: 1, 60: 2, 61: 1}.get(f, 0)

def parts(pose, hat):                                     # 0 where he isn't
    him = np.any([drawn(pose, f, {}, hat)[0][..., 3] > 0 for f in range(0, N, 2)], 0); num = lambda n: 1 + list(LEN).index(n)
    m = np.full((H, W), num('back'), np.uint8)
    for x, y, w, h, n in PARTS[pose]: m[y:y + h, x:x + w] = num(n)
    if pose == 'curl': him[:28] = False                   # not the z's
    m[~him] = 0; return m
