# How he gets from one pose to the next: short moves, played once. The resting pictures at either end are the ones in cat.py and poses.py; here is what lies between.
# 'up' is him on his feet, low, the way the big stretch begins and ends. Same coat, same head, same places on the grid.
from cat import *
import numpy as np

def P(**k): return k
STATES = dict(                                            # line: his outline, left to right; low: where his belly is; near, far: his front paws (shoulder x y, paw x y w h); hind: his hind paws; fold: thigh
    sit=P(line=[(34, 48), (34.6, 44), (36, 41), (38.2, 38), (38.8, 33), (41, 29.4), (47, 28), (53, 29.4), (55.2, 33), (55.8, 38), (58, 41), (59.6, 45), (60, 48)], low=50, hx=36, hy=16,
          tail=[(40, 48), (33, 48), (29.5, 46), (28.6, 42), (29.2, 38), (30.6, 35.5)], near=(43.5, 38, 41, 46, 5, 4), far=(50.5, 38, 48, 46, 5, 4), hind=(33, 47, 5, 3), hind2=(56, 47, 5, 3), fold=[(37, 41), (36.6, 43), (36.6, 45), (37, 46)]),
    lie=P(line=[(12, 47), (12.8, 43), (14.4, 39.4), (18, 35.7), (24, 33.8), (32, 34.8), (46, 33.4), (50, 34.4), (53, 36), (55, 38), (56.4, 41), (57, 44), (57.4, 47)], low=50, hx=38, hy=25,
          tail=[(17, 46), (13, 48), (11, 48), (9, 48), (6.8, 47.9), (5.2, 47.3)], near=(43, 45, 46, 46, 6, 4), far=(50, 45, 55, 46, 6, 4), hind=(27, 47, 7, 3), hind2=(40, 47, 5, 3), fold=[(25, 40), (28, 41.4), (29.4, 44), (28.4, 46)]),
    loaf=P(line=[(15, 47), (15.6, 43), (17.4, 39.6), (22, 35.8), (30, 33.8), (40, 34.2), (46, 34.6), (50, 35.4), (53, 37), (55.4, 39.6), (56.6, 42), (57.2, 44.6), (57.5, 47)], low=50, hx=38, hy=27,
          tail=[(18, 46), (20, 48), (30, 48), (38, 48), (44, 48), (48.4, 48)], near=(43, 45, 43, 47, 5, 3), far=(50, 45, 49, 47, 5, 3), hind=(24, 47, 7, 3), hind2=(40, 47, 5, 3), fold=[(25, 40), (28, 41.4), (29.4, 44), (28.6, 45)]),
    front=P(line=[(37.6, 48), (38, 45.4), (38.6, 43), (39.6, 40), (40.8, 37), (43, 34), (47, 32.6), (51, 34), (53.2, 37), (54.4, 40), (55.4, 43), (56, 45.4), (56.4, 48)], low=50, hx=36, hy=26,
          tail=[(43, 47), (42, 47), (42, 46), (42, 44), (42, 42), (42, 40)], near=(43.5, 40, 41, 46, 5, 4), far=(50.5, 40, 48, 46, 5, 4), hind=(37, 47, 5, 3), hind2=(52.6, 47, 5, 3), fold=[(39, 43), (39, 44), (39, 45), (39, 46)]),
    up=P(line=[(15, 40.4), (15.6, 38), (17, 35.6), (19, 34), (22, 33), (31, 34), (42, 33), (46, 33.4), (49, 34.4), (52, 35.6), (52.4, 38), (52.7, 40), (53, 43)], low=44, hx=36, hy=26,
         tail=[(17, 36), (15.4, 38.6), (14, 41.4), (13, 44.2), (12.2, 46.6), (12, 47.6)], near=(41, 40, 41, 47, 6, 3), far=(47, 42, 50, 47, 6, 3), hind=(17, 47, 7, 3), hind2=(27, 47, 6, 3), fold=[(24, 36), (27, 39), (27, 43), (27, 44)]))

def mix(a, b, q):
    if isinstance(a, (int, float)): return a + (b - a) * q
    return type(a)(mix(x, y, q) for x, y in zip(a, b))
ease = lambda q: q * q * (3 - 2 * q)

def between(v, a, b, q, hat=None, eyes=0, dip=0, lift=(0, 0), ears=0, tip=0, qs={}, turn=(0, 0)):
    """From state a to state b, q of the way; qs: parts that run ahead or behind; lift: near and far front paw off the floor; dip: his head lower; tip: his tail's end off the floor."""
    A, B = STATES[a], STATES[b]; at = lambda k: mix(A[k], B[k], ease(min(1, max(0, qs.get(k, q))))); r, _ = tools(v); v.eyes = None
    line, low, tail = at('line'), at('low'), at('tail'); hx, hy = round(at('hx')) + turn[0], round(at('hy') + dip); near, far, hind, hind2, fold = (at(k) for k in ('near', 'far', 'hind', 'hind2', 'fold'))
    n = len(tail); tail = [(x, min(48, y - tip * (k / (n - 1)) ** 2)) for k, (x, y) in enumerate(tail)]; front = tail[-1][0] > tail[0][0] + 1
    standing = low < 48.5; legs = 'loaf' not in (a, b) or standing
    if not front: over(v, lambda g: limb(g, tail, 3, 3))
    def leg(g, sx, sy, x, y, w, h, up=0, thick=4.4): limb(g, [(sx, sy), ((sx + x + w / 2) / 2 + .6, (sy + y) / 2 + 1.6 - up * .4), (x + w / 2, y + 1.2 - up)], thick, 3.8); paw(g, round(x), round(y - up), round(w), round(h))
    if standing:                                          # legs on the far side, in his own shade
        d = Canvas(); over(d, lambda g: (leg(g, 27, low - 5, *hind2), leg(g, *far, lift[1]))); d.g[(d.g == FUR).all(-1)] = SOFT; m = d.g[..., 3] > 0; v.g[m] = d.g[m]
    def trunk(g):
        t, _ = tools(g); x0, x1 = math.ceil(line[0][0]), math.floor(line[-1][0])
        for x, y in even(smooth(line, x0, x1)):
            e = min(x - x0, x1 - x); b = 50 if not standing else low - (2 if e < 1 else 1 if e < 3 else 0); t(x, y, 1, max(1, round(b) - y), FUR)
    over(v, trunk)
    if standing:
        over(v, lambda g: (oval(g, line[0][0] + 5.6, low - 3, 6, 6), leg(g, line[0][0] + 5.4, low - 1, *hind, thick=5))); over(v, lambda g: leg(g, *near, lift[0], 4.8)); rim(v); crease(v, fold)
    else:
        rim(v); sat = 'sit' in (a, b); crease(v, fold) if not front or tail[-1][0] > 40 else None
        if sat and hind2[0] > far[0] + 4.7: foot(v, round(hind2[0]), 47, 5, 3, 1)
        for (sx, sy, x, y, w, h), up in ((far, lift[1]), (near, lift[0])):
            x, w, h = round(x), round(w), round(h)
            if sy < 44: over(v, lambda g: leg(g, sx, sy, x, y, w, h, up)); crease(v, [(sx - 2.4, sy + 3), (x - .6, y - 1)])
            else: over(v, lambda g: limb(g, [(sx, sy), ((sx + x + w / 2) / 2, 47.8 - up * .6), (x + w / 2, 47.8 - up)], 4, 4))
            foot(v, x, round(y - up), w, h)
        gap = round(far[2]) - round(near[2] + near[4])
        if 0 <= gap < 4 and not any(lift): crease(v, *[[(near[2] + near[4] + k, 47), (near[2] + near[4] + k, 49)] for k in range(gap)], col=SHADE)
        foot(v, round(hind[0]), 47, round(hind[2]), 3, 1 if sat and hind[2] < 6 else 2)
    if front: over(v, lambda g: limb(g, tail, 3, 3), True, (tail[0][0], tail[0][1], 4))
    over(v, lambda g: (head(g, hx, hy, eyes, ears, ears), wear(*tools(g), hat, hx, hy) if hat else 0, g.r(0, 48, W, 6, NONE)), True)

def walk(v, th, cx, u=0, hat=None, eyes=0, step=0, tilt=-75, bend=6, head_=(0, 0), low=0):
    """On his feet, seen from any side: th 0 facing right, 90 towards us, 180 left. cx: his middle; u: how far up on his legs; step: which feet are in the air; tilt, bend: his tail, up or down, and how it curves on the way to its tip."""
    q = math.radians(th); co, si = math.cos(q), math.sin(q); L = 11.8; v.eyes = None
    hip, sho = cx - L * co, cx + L * co; top = 33 - u; belly = min(50, 44.6 - u * .7 + low); near = 1 if co >= 0 else -1
    r, _ = tools(v)
    if abs(co) > .35:                                     # his tail, away from his head; behind him when he faces us
        e = math.radians(tilt); x, y = hip - 4.5 * co, top + 4; tail = [(x, y)]
        for k in range(5): a = e + math.radians(bend * k); x -= 2.8 * math.cos(a) * co; y = min(47.8, y - 2.8 * math.sin(a)); tail.append((x, y))
        over(v, lambda g: limb(g, tail, 3, 3))
    def leg(g, x0, side, d, up, back):                    # x0: hip or shoulder; side: +1 nearer to us when he faces right; d: how far ahead the foot is
        fx = x0 - side * 3.6 * si + d * co; k = -1.4 if back else .8
        limb(g, [(x0 - side * 3.2 * si, belly - 4), ((x0 - side * 3.4 * si + fx) / 2 + k * co, (belly + 47) / 2 - up * .4), (fx, 47.4 - up)], 4.8, 3.8)
        w = 6 if abs(co) > .5 else 5; paw(g, round(fx - w / 2 + .8 * co), round(47 - up), w, 3)
    lifts = {0: (0, 0, 0, 0), 1: (2, 0, 0, 1), 2: (0, 2, 1, 0)}[step]                                                # front a, front b, hind a, hind b
    st = {0: (-2, 3, -2, 3), 1: (2.6, -1, -1, 2), 2: (-1, 2.6, 2, -1)}[step]
    legs = [(sho, 1, st[0], lifts[0], False), (sho, -1, st[1], lifts[1], False), (hip, 1, st[2], lifts[2], True), (hip, -1, st[3], lifts[3], True)]
    away = lambda l: (l[1] * co if abs(co) > .35 else 0) + (si * (-1 if l[4] else 1)) * .8                            # below 0: on the far side of him
    d = Canvas(); [over(d, lambda g, l=l: leg(g, *l)) for l in legs if away(l) < -.05]; d.g[(d.g == FUR).all(-1)] = SOFT; m = d.g[..., 3] > 0; v.g[m] = d.g[m]
    a, b = min(hip, sho), max(hip, sho); w = 6.6 + 1.6 * si
    def trunk(g):                                         # hips to chest, a little lower and wider at whichever end is nearer to us
        t, _ = tools(g); x0, x1 = round(a - w), round(b + w)
        for x in range(x0, x1):
            e = min(x + .5 - x0, x1 - x - .5) / w; c0 = math.sqrt(max(0, 1 - max(0, 1 - e) ** 2.4)) if e < 1 else 1
            f = (x - a) / max(1, b - a); sag = .9 * math.sin(math.pi * min(1, max(0, f))) * abs(co)
            y0 = round(top + sag + (1 - c0) * 7); y1 = round(belly + 1.4 * si - (1 - c0) * 5); t(x, y0, 1, max(1, y1 - y0), FUR)
    over(v, trunk); [over(v, lambda g, l=l: leg(g, *l)) for l in legs if away(l) >= -.05]
    rim(v)
    if abs(co) > .55: s = 1 if co > 0 else -1; crease(v, [(hip + 3 * s, top + 3), (hip + 5.5 * s, top + 6), (hip + 5.5 * s, belly - 1)])
    elif abs(co) < .3: x, y = round(sho), round(belly); crease(v, [(x, y - 2), (x, y + 2)], col=SHADE)
    hx, hy = round(sho + 3 * co - 11) + head_[0], round(top - 7 + 2 * si) + head_[1]
    over(v, lambda g: (head(g, hx, hy, eyes), wear(*tools(g), hat, hx, hy) if hat else 0, g.r(0, 48, W, 6, NONE)), True)

def flop(v, q, hat=None, eyes=0, tail=None, head_=None):  # from low on his feet, facing left, down into a curl; tail: how far it has come round, head_: how far his chin is down
    p = ease(q); u = ease(q if tail is None else tail); d = ease(q if head_ is None else head_); v.eyes = None
    stood = [(26, 42), (28, 36.4), (35, 34), (44, 34.4), (54, 33.6), (60, 35.4), (63, 39), (64, 46)]; curled = [(27, 41), (31, 36), (38, 32.8), (46, 31.8), (54, 33.4), (60, 38), (63.4, 43.5), (65, 48)]
    line = mix(stood, curled, p); x0 = math.ceil(line[0][0]); sweep = mix([(62, 42), (65, 45), (67, 47.4), (69, 48), (71, 48)], [(60, 47), (57, 48), (50, 48), (46.5, 48), (45, 47)], u); front = u > .45
    if not front: over(v, lambda g: limb(g, sweep, 3, 3))
    over(v, lambda g: hill(g, smooth(line, x0, 64), 64)); tools(v)[0](63, 49, 1, 1, NONE) if front else None
    if front: over(v, lambda g: limb(g, sweep, 3, 3), True, (61, 46, 5))
    crease(v, [(55, 38.5), (51.6, 39.6), (49, 42), (48.4, 45)]); rim(v)
    if d < .8: [foot(v, x, 47, 6, 3) for x in (31, 25)]
    hx, hy = 19, round(27 + 8 * d); over(v, lambda g: (head(g, hx, hy, eyes), wear(*tools(g), hat, hx, hy) if hat and d < .85 else 0, g.r(0, 48, W, 6, NONE)), True)
    if hat and d >= .85: asleep(v, hat, hx, hy)

# ---------------------------------------------------------------- the moves, drawing by drawing, 8 a second
B, K, F = between, walk, flop
def pic(fn, *a, **k): return lambda v, hat: fn(v, *a, hat=hat, **k)
MOVES = {
    ('sit', 'lie'): [pic(B, 'sit', 'lie', .14, dip=1), pic(B, 'sit', 'lie', .28, lift=(1, 0)), pic(B, 'sit', 'lie', .42, eyes=1, qs=dict(near=.6), lift=(0, 1)), pic(B, 'sit', 'lie', .56, eyes=1, qs=dict(near=.8, far=.7)), pic(B, 'sit', 'lie', .7, eyes=1, qs=dict(near=1, far=.9)),
                     pic(B, 'sit', 'lie', .84, qs=dict(near=1, far=1), dip=1), pic(B, 'sit', 'lie', .94, qs=dict(near=1, far=1), dip=1), pic(B, 'sit', 'lie', 1)],
    ('lie', 'sit'): [pic(B, 'lie', 'sit', .1, dip=1), pic(B, 'lie', 'sit', .24, qs=dict(hy=.3), eyes=1), pic(B, 'lie', 'sit', .4, qs=dict(hy=.46, near=.3, far=.2), eyes=1), pic(B, 'lie', 'sit', .56, qs=dict(hy=.62, near=.6, far=.3), lift=(1, 0)), pic(B, 'lie', 'sit', .72, qs=dict(hy=.8, near=.9, far=.6), lift=(0, 1)),
                     pic(B, 'lie', 'sit', .86, qs=dict(hy=.94, near=1, far=.9)), pic(B, 'lie', 'sit', .96, qs=dict(hy=1, near=1, far=1))],
    ('lie', 'loaf'): [pic(B, 'lie', 'loaf', .12, lift=(0, 1)), pic(B, 'lie', 'loaf', .26, qs=dict(far=.5, tail=.2), lift=(0, 1), tip=1), pic(B, 'lie', 'loaf', .4, qs=dict(far=.8, near=.3, tail=.36), lift=(1, 0), eyes=1), pic(B, 'lie', 'loaf', .54, qs=dict(far=1, near=.7, tail=.52), lift=(1, 0), eyes=1),
                      pic(B, 'lie', 'loaf', .68, qs=dict(far=1, near=1, tail=.66), eyes=1), pic(B, 'lie', 'loaf', .84, qs=dict(far=1, near=1, tail=.84)), pic(B, 'lie', 'loaf', .96)],
    ('loaf', 'up'): [pic(B, 'lie', 'loaf', .8, qs=dict(far=1, near=1, tail=.8)), pic(B, 'lie', 'loaf', .55, qs=dict(far=.8, near=.9, tail=.55), lift=(0, 1)), pic(B, 'lie', 'loaf', .3, qs=dict(far=.4, near=.5, tail=.28), lift=(1, 0)),
                     pic(B, 'up', 'lie', .74, qs=dict(low=1), dip=1), pic(B, 'up', 'lie', .5, qs=dict(low=.75), dip=1), pic(B, 'up', 'lie', .24, qs=dict(low=.3))],
    ('up', 'lie'): [pic(B, 'up', 'lie', .2, qs=dict(low=.4)), pic(B, 'up', 'lie', .4, qs=dict(low=.75), eyes=1), pic(B, 'up', 'lie', .62, qs=dict(low=1), eyes=1, dip=1), pic(B, 'up', 'lie', .82, qs=dict(low=1), dip=1), pic(B, 'up', 'lie', .95, qs=dict(low=1))],
    ('up', 'sit'): [pic(K, 14, 35, 1, step=1, tilt=-60, bend=22), pic(K, 38, 39, 2, step=2, tilt=0, bend=20), pic(K, 66, 43.5, 2, step=1, tilt=20, bend=16), pic(K, 90, 47, 2), pic(B, 'front', 'sit', .28, qs=dict(tail=0), eyes=1), pic(B, 'front', 'sit', .5, qs=dict(tail=.2), eyes=1), pic(B, 'front', 'sit', .7, qs=dict(tail=.62)), pic(B, 'front', 'sit', .88), pic(B, 'front', 'sit', 1)],
    ('up', 'curl'): [pic(K, 0, 34, 1, step=1, tilt=-60, bend=22), pic(K, 16, 35, 2, step=2, tilt=0, bend=22), pic(K, 40, 37, 3, step=1, tilt=50), pic(K, 64, 39, 3, step=2, tilt=50), pic(K, 88, 41, 3, step=1, tilt=20), pic(K, 112, 42, 3, step=2, tilt=50), pic(K, 138, 43.5, 3, step=1, tilt=55),
                     pic(K, 162, 44.5, 2, step=2, tilt=55), pic(K, 180, 44.5, 1, tilt=30, bend=14), pic(K, 180, 44.5, 0, tilt=0, bend=20, head_=(0, 2), eyes=1), pic(K, 180, 44.5, 0, tilt=-40, bend=22, head_=(0, 3), eyes=1, low=1), pic(K, 180, 44.5, -1, tilt=-75, bend=20, head_=(0, 2), eyes=1, low=3),
                     pic(F, .25, eyes=1), pic(F, .5, eyes=1), pic(F, .72, eyes=1), pic(F, .88, eyes=2), pic(F, 1, eyes=2)],
    ('curl', 'up'): [pic(F, 1, eyes=1), pic(F, .9, eyes=1), pic(F, .66, eyes=1), pic(F, .4), pic(F, .15), pic(K, 180, 44.5, 0, tilt=-70, bend=20, low=2), pic(K, 180, 44.5, 2, tilt=0, bend=20, step=1), pic(K, 156, 44, 3, tilt=50, step=2), pic(K, 130, 43, 3, tilt=50, step=1), pic(K, 104, 41.5, 3, tilt=45, step=2),
                     pic(K, 78, 40, 3, tilt=45, step=1), pic(K, 50, 38, 3, tilt=50, step=2), pic(K, 24, 36, 2, tilt=10, bend=20, step=1), pic(K, 0, 34, 1, tilt=-60, bend=20)]}
MOVES['loaf', 'lie'] = MOVES['lie', 'loaf'][::-1]; MOVES['up', 'loaf'] = MOVES['loaf', 'up'][::-1]
NAMES = [('sit', 'lie'), ('lie', 'sit'), ('lie', 'loaf'), ('loaf', 'lie'), ('loaf', 'up'), ('up', 'loaf'), ('up', 'lie'), ('up', 'sit'), ('up', 'curl'), ('curl', 'up'), ('sit', 'box'), ('box', 'sit')]

def frames(way, hat=None):
    if 'box' in way: import poses; return poses.hop_in(hat) if way[1] == 'box' else poses.hop_out(hat)      # those two are drawn with the box
    out = []
    for fn in MOVES[way]: v = Canvas(); v.eyes = None; fn(v, hat); out.append(v.g)
    return out
