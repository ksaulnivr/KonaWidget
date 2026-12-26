# Him: a separate layer, clear wherever he isn't, so the same cat lies in every room. Drawings and loop as in rooms.py.
import math
import numpy as np
from rooms import Canvas, c, wave, W, H, N, CREAM
FUR, SHADE, LIGHT, DEEP, SOFT = c('535a68'), c('404652'), c('6e7686'), c('2a2d36'), c('494f5d')
EYE, PUPIL, EAR, NOSE = c('efdf78'), c('14151a'), c('3a3338'), c('1c1d22')
NONE, TONGUE, PAD = (0, 0, 0, 0), c('d9808a'), c('a58792')

EARS = ['.ff....', '.fff...', 'ffeff..', 'feeeff.', 'feeefff']
BACK = {2: (['.ff....', 'ffff...', 'feeff..', 'feeefff'], 0, -4), 3: (['..lff', '.lfff', 'ffeef', '.fffe', '...ff'], -2, 0)}      # drawing, and where it goes from the corner of his head

def head(v, hx, hy, e=0, tl=0, tw=0, yawn=0):     # e, his eyes: 0 open, 1 half, 2 shut, 3 wide, 4 wide and looking down, 5 and 6 open and looking left and right; tl, tw: ears turned out, 2 going back, 3 laid back
    def r(x, y, w, h, col): v.r(x - 2, y - 2, w, h, col)
    def rows(x, y, art, pal): v.rows(x - 2, y - 2, art, pal)
    r(hx + 3, hy, 16, 1, FUR); r(hx + 2, hy + 1, 18, 11, FUR); r(hx + 1, hy + 6, 20, 5, FUR); r(hx + 3, hy + 12, 16, 1, FUR); r(hx + 6, hy + 13, 10, 1, FUR)    # broad cheeks, tapering to his chin
    r(hx + 7, hy, 8, 1, LIGHT)
    for t, right in ((tl, False), (tw, True)):
        ear, x, y = BACK[t] if t > 1 else (EARS, 2 - t, t - 5)
        rows(hx + (22 - x - len(ear[0]) if right else x), hy + y, [l[::-1] for l in ear] if right else ear, {'f': FUR, 'e': EAR, 'l': LIGHT})
    v.eyes = (int(hx) + 3, int(hy) + 3, int(hx) + 12, int(hy) + 3) if e == 0 else None      # where they are, so the widget can turn them towards the mouse
    for x, lid in ((hx + 5, hx + 4), (hx + 14, hx + 14)):   # slim eyes under a relaxed lid that runs past the outer corner
        if e == 2: r(lid, hy + 7, 4, 1, PUPIL); continue
        if e in (3, 4): r(lid, hy + 4, 4, 4, EYE); r(lid + 1, hy + (4 if e == 3 else 6), 2, 3 if e == 3 else 2, PUPIL); r(lid, hy + 3, 4, 1, DEEP); continue
        r(x, hy + 5, 3, 3, EYE); r(x + {5: 0, 6: 2}.get(e, 1), hy + 5, 1, 2, PUPIL); r(lid, hy + 4, 4, 1, DEEP)
        if e == 1: r(lid, hy + 4, 4, 1, FUR); r(lid, hy + 5, 4, 1, DEEP); r(x + 1, hy + 6, 1, 1, PUPIL)
    r(hx + 7, hy + 9, 8, 4, LIGHT); r(hx + 9, hy + 9, 4, 1, NOSE); r(hx + 10, hy + 10, 2, 1, NOSE)
    if yawn:                                              # 1 to 4 blocks of open mouth
        r(hx + 8, hy + 11, 6, yawn, NOSE); r(hx + 9, hy + 10 + yawn, 4, 1, TONGUE); r(hx + 8, hy + 11, 1, 1, CREAM); r(hx + 13, hy + 11, 1, 1, CREAM); r(hx + 7, hy + 11 + yawn, 8, 1, LIGHT)
    else: r(hx + 8, hy + 11, 1, 1, NOSE); r(hx + 9, hy + 12, 2, 1, NOSE); r(hx + 11, hy + 12, 2, 1, NOSE); r(hx + 13, hy + 11, 1, 1, NOSE)
    for y in (9, 11): r(hx - 2, hy + y, 4, 1, CREAM); r(hx + 20, hy + y, 4, 1, CREAM)

# ---------------------------------------------------------------- how he is put together: soft shapes that run into each other, one coat, lit from above along his outline
def tools(v):
    def r(x, y, w, h, col): v.r(x - 2, y - 2, w, h, col)
    def rows(x, y, art, pal): v.rows(x - 2, y - 2, art, pal)
    return r, rows

def over(v, draw, on=False, root=None):                   # one more part of the same coat; it simply melts into him. on: it lies on top of him (his head, his tail across the front, a raised paw),
    g = Canvas(); g.eyes = None; draw(g); m = g.g[..., 3] > 0                                     # so it gets a soft crease round it and a shadow underneath, except where it grows out of him: root, x y radius
    if on:
        near = m.copy(); near[1:] |= m[:-1]; near[:-1] |= m[1:]; near[:, 1:] |= m[:, :-1]; near[:, :-1] |= m[:, 1:]; under = np.zeros_like(m); under[1:] = m[:-1]
        fur = np.any([(v.g == col).all(-1) for col in (FUR, LIGHT, SOFT)], 0) & near & ~m
        if root: y, x = np.mgrid[:H, :W]; fur &= (x + 2 - root[0]) ** 2 + (y + 2 - root[1]) ** 2 > root[2] ** 2
        v.g[fur] = SOFT; v.g[fur & under] = SHADE
    v.g[m] = g.g[m]
    if g.eyes: v.eyes = g.eyes

def crease(v, *lines, col=SOFT):                                    # a soft fold in his coat along these points, only where there is plain fur
    for pts in lines:
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(1, round(max(abs(x1 - x0), abs(y1 - y0))))
            for k in range(n + 1):
                x, y = round(x0 + (x1 - x0) * k / n) - 2, round(y0 + (y1 - y0) * k / n) - 2
                if 0 <= x < W and 0 <= y < H and ((v.g[y, x] == FUR).all() or (v.g[y, x] == SOFT).all()): v.g[y, x] = col

def rim(v):                                               # one edge of light along the top of all of him
    m = v.g[..., 3] > 0; top = m & (v.g == FUR).all(-1); top[1:] &= ~m[:-1]
    for y, x in zip(*np.nonzero(top)):
        if top[y, max(0, x - 1):x + 2].sum() > 1: v.g[y, x] = LIGHT

def oval(g, cx, cy, rx, ry, p=2.2, floor=50):             # a rounded mass, flat where it rests on the floor
    r, _ = tools(g)
    for y in range(math.floor(cy - ry), min(floor, math.ceil(cy + ry))):
        k = 1 - abs((y + .5 - cy) / ry) ** p
        if k > 0: w = rx * k ** (1 / p); x0, x1 = round(cx - w), round(cx + w); r(x0, y, x1 - x0, 1, FUR)

def limb(g, pts, w0, w1):                                 # a leg or a tail along these points, w0 thick at the start, w1 at the end
    r, _ = tools(g); seg = [math.dist(p, q) for p, q in zip(pts, pts[1:])]; full = sum(seg) or 1; done = 0
    for (x0, y0), (x1, y1), d in zip(pts, pts[1:], seg):
        for k in range(int(d * 2) + 2):
            q = k / (int(d * 2) + 1); w = w0 + (w1 - w0) * (done + d * q) / full; x, y = x0 + (x1 - x0) * q - w / 2, y0 + (y1 - y0) * q; y = 50 - w if abs(y - 47.8) < .5 else y - w / 2      # near the floor, on the floor
            if w >= 3.5: r(x + 1, y, w - 2, w, FUR); r(x, y + 1, w, w - 2, FUR)
            else: r(x, y, w, w, FUR)
        done += d

def paw(g, x, y, w=5, h=4, toes=2):                       # small, flat on the ground, with the lines between his toes
    r, _ = tools(g); r(x + 1, y, w - 2, 1, FUR); r(x, y + 1, w, h - 1, FUR)
    for k in range(toes): r(x + round((k + 1) * w / (toes + 1) - .5), y + h - (1 if h < 4 else 2), 1, 1 if h < 4 else 2, SHADE)

def foot(v, x, y, w=6, h=4, toes=2):                      # a paw that stands clear of him: light on top, shadow where it meets his body
    over(v, lambda g: paw(g, x, y, w, h, toes), True); crease(v, [(x - 1, y + 1), (x - 1, y + h - 1)], [(x + w, y + 1), (x + w, y + h - 1)], col=SHADE); tools(v)[0](x + 1, y, w - 2, 1, LIGHT)

def beans(g, x, y):                                       # the underside of a foot, 5 wide
    r, _ = tools(g); r(x, y + 1, 1, 1, PAD); r(x + 2, y + 1, 1, 1, PAD); r(x + 4, y + 1, 1, 1, PAD); r(x + 1, y + 3, 3, 1, PAD)

def hill(g, line, x1):                            # his back: a smooth line over these points, down to the floor
    r, _ = tools(g)
    for x, y in even(line): r(x, y, 1, 50 - y, FUR) if x < x1 else None

def even(line):                                           # whole blocks, with no lone block sticking out of the curve
    y = [round(q) for _, q in line]
    for k in range(1, len(y) - 1):
        if y[k] < min(y[k - 1], y[k + 1]): y[k] = min(y[k - 1], y[k + 1])
    return [(x, q) for (x, _), q in zip(line, y)]

def smooth(pts, x0, x1, bump=lambda x: 0):                # one flowing curve through a few points, a value per column
    px, py = zip(*pts); n = len(pts); s = [(py[k + 1] - py[k]) / (px[k + 1] - px[k]) for k in range(n - 1)]
    m = [s[0]] + [0 if s[k - 1] * s[k] <= 0 else 2 * s[k - 1] * s[k] / (s[k - 1] + s[k]) for k in range(1, n - 1)] + [s[-1]]; out = []
    for x in range(x0, x1 + 1):
        k = min(n - 2, max(k for k in range(n) if px[k] <= x)); h = px[k + 1] - px[k]; q = (x - px[k]) / h
        out.append((x, py[k] * (1 + 2 * q) * (1 - q) ** 2 + h * m[k] * q * (1 - q) ** 2 + py[k + 1] * q * q * (3 - 2 * q) + h * m[k + 1] * q * q * (q - 1) + bump(x)))
    return out

def look(f, a, asleep=False):                             # one long slow blink, one quick one
    e = {24: 1, 25: 1, 26: 2, 27: 2, 28: 2, 29: 2, 30: 2, 31: 1, 32: 1, 60: 2, 61: 1}.get(f, 0)
    return a.get('eyes', 2 if asleep else e)

def hearts(v, a, dx, dy):
    for x, y in a.get('hearts', ()): v.rows(x + dx, y + dy, ['h.h', 'hhh', '.h.'], {'h': c('ff7a86')})

breath = lambda f, n=4: .5 + .5 * wave(n, f)
swish = lambda f, a: a.get('tail', 1 + wave(2, f))        # how far his tail tip is up, 0 to 7
def stroke(a, at, wide=5): return (lambda x: -2.2 * math.exp(-((x - at(a['rub'])) / wide) ** 2)) if 'rub' in a else (lambda x: 0)     # his back rises to meet the hand

def draw_cat(v, f, a={}, hat=None, cold=False):           # lying down, front paws out; cold: a loaf, everything tucked in. a: click reaction settings (see react)
    b = breath(f); push = stroke(a, lambda q: q - 4); u = swish(f, a); r, _ = tools(v)
    ribs = lambda x: push(x) - .9 * b * math.exp(-((x - 33) / 8) ** 2)                                              # only his ribs move when he breathes
    back = [(15, 47), (17, 40.5), (22, 35.8), (30, 33.8), (40, 34.2), (50, 36.4), (56, 42)] if cold else [(12, 47), (14, 40.5), (18, 35.7), (24, 33.8), (32, 34.8), (38, 34.4), (46, 33), (54, 38)]
    lift = {k: a.get(k, 0) for k in ('pawL', 'pawR')}; tucked = cold and not any(k in a for k in lift); fold = [(25, 40), (28, 41.4), (29.4, 44), (28.4, 46)]
    if not tucked:                                                                                                   # tail, out behind him; the tip leads
        n = max(0, u - 1); over(v, lambda g: limb(g, [(17, 46), (13, 48), (9, 48 - max(0, u - 2) * .35), (6.5 + n * .1, 48 - u * .3 - max(0, u - 2) * 1.2), (5 + n * .4, 48 - u * .75 - max(0, u - 2) * 2)], 3, 3))
    over(v, lambda g: hill(g, smooth(back, back[0][0], 54, ribs), 50))
    over(v, lambda g: oval(g, 49, 43.5, 8.4 if tucked else 8, 8.8, 2.7))                                             # chest
    rim(v)
    if tucked:
        over(v, lambda g: limb(g, [(18, 46), (20, 48), (34, 48), (43, 48 - max(0, u - 1.5) * .25), (48 + min(u, 2) * .6, 48 - max(0, u - 1) * .9)], 3, 3), True, (17, 46, 4)); crease(v, fold[:3])      # tail, right round the front
    else:
        crease(v, fold, [(42, 40), (41.4, 43), (42, 45)])                                                            # his thigh, his elbow
        nl, nr = lift['pawL'], lift['pawR']                                                                          # front legs lie forward along the floor, paws out past his chest; a lifted one comes up at the wrist
        over(v, lambda g: limb(g, [(50, 45), (54, 47.8 - nr * .6), (57, 47.8 - nr)], 4, 4)); foot(v, 55, 46 - nr)
        over(v, lambda g: limb(g, [(43, 45), (46, 47.8 - nl * .6), (49, 47.8 - nl)], 4, 4)); crease(v, [(43, 45), (46, 45 - nl * .6)]); foot(v, 46, 46 - nl)
        if not nl and not nr: crease(v, [(53, 47), (53, 49)], [(52, 48), (52, 49)], col=SHADE)                       # dark between his two paws
        foot(v, 27, 47, 7, 3)                                                                                        # hind foot, forward under his thigh
    hx, hy = 38 + a.get('hx', 0), 25 + a.get('hy', -1 if wave(4, f, -.9) > .55 else 0) + (2 if cold else 0)
    e = look(f, a)
    if cold and f % 80 > 40 and 'eyes' not in a: e = max(e, 2)
    over(v, lambda g: head(g, hx, hy, e, a.get('earL', 0), a.get('earR', 1 if f in (44, 46, 47, 49) else 0), a.get('yawn', 0)), True)
    if hat: wear(*tools(v), hat, hx, hy)
    hearts(v, a, 16, -6)

def asleep(v, hat, hx, hy):                              # the same, curled up with his chin on the floor: what goes round his neck shows only behind his cheek
    r, rows = tools(v)
    if hat == 'scarf': r(hx + 22, 38, 4, 8, 'c23a3a'); r(hx + 22, 38, 1, 8, '96282e'); [r(hx + 23, y, 3, 1, 'f4e8d2') for y in (40, 44)]
    elif hat == 'collar': r(hx + 22, 39, 2, 7, 'd2353f'); r(hx + 22, 39, 1, 7, '9c2430'); rows(hx + 22, 43, ['gg.gg', 'gwggg', 'ggggg', '.ggg.', '..g..'], {'g': 'f2b93b', 'w': 'fff1b0'})
    elif hat == 'bow': r(hx + 22, 38, 2, 9, 'a81f38'); rows(hx + 22, 38, ['.rrr.', 'rrrrr', 'rrrr.', 'rrr..', 'ddd..', 'rrr..', 'rrrr.', 'rrrrr', '.rrr.'], {'r': 'e0364f', 'd': 'a81f38'}); r(hx + 24, 39, 2, 1, 'ff8a9c'); r(hx + 24, 45, 2, 1, 'ff8a9c')
    elif hat: wear(r, rows, hat, hx, hy)

def wear(r, rows, hat, hx, hy):                  # hx, hy: the corner of his head; his ears stand at hx..hx+6 and hx+15..hx+21
    if hat == 'scarf':
        r(hx + 3, hy + 14, 16, 3, 'c23a3a'); r(hx + 4, hy + 17, 14, 1, '96282e'); r(hx + 4, hy + 14, 14, 1, 'dd5a52')
        for x in range(5, 19, 4): r(hx + x, hy + 14, 1, 3, 'f4e8d2')
        r(hx + 5, hy + 16, 4, 6, 'c23a3a'); r(hx + 8, hy + 16, 1, 6, '96282e'); r(hx + 5, hy + 19, 4, 1, 'f4e8d2'); [r(hx + x, hy + 22, 1, 1, 'f4e8d2') for x in (5, 7)]
    if hat == 'bow':
        rows(hx + 4, hy + 14, ['rr.........rr', 'rrrr.....rrrr', 'rrrrrdrdrrrrr', 'rrrr.ddd.rrrr', 'rr.........rr'], {'r': 'e0364f', 'd': 'a81f38'}); r(hx + 5, hy + 15, 2, 1, 'ff8a9c'); r(hx + 13, hy + 15, 2, 1, 'ff8a9c')
    if hat == 'collar':                               # his adoption day: a red collar with a gold heart on it
        r(hx + 4, hy + 14, 14, 2, 'd2353f'); r(hx + 4, hy + 14, 14, 1, 'ef6a68'); r(hx + 5, hy + 16, 12, 1, '9c2430'); rows(hx + 8, hy + 15, ['gg.gg', 'gwggg', 'ggggg', '.ggg.', '..g..'], {'g': 'f2b93b', 'w': 'fff1b0'})
    if hat == 'cone':
        rows(hx + 6, hy - 10, ['....p....', '...ppp...', '....y....', '...ybb...', '...byb...', '..bbyyb..', '..ybbyy..', '.bbyybbb.', '.yybbyyb.', 'bbyybbyyb', 'rrrrrrrrr'], {'p': 'ff6f9c', 'y': 'ffd257', 'b': '4a8fe0', 'r': 'ffffff'})
    if hat == 'tophat':
        r(hx + 4, hy - 1, 14, 2, '1b1d28'); r(hx + 6, hy - 9, 10, 8, '1b1d28'); r(hx + 6, hy - 9, 1, 8, '3a3f55'); r(hx + 6, hy - 3, 10, 2, 'f2b93b'); r(hx + 4, hy - 1, 14, 1, '3a3f55'); rows(hx + 13, hy - 7, ['.g.', 'gwg', '.g.'], {'g': 'f2b93b', 'w': 'fff1b0'})
    if hat == 'leprechaun':
        r(hx + 4, hy - 1, 14, 2, '1f7a3a'); r(hx + 6, hy - 9, 10, 8, '2f9a4a'); r(hx + 6, hy - 9, 1, 8, '57c070'); r(hx + 6, hy - 4, 10, 3, '1c2320'); r(hx + 9, hy - 5, 4, 4, 'ffd23f'); r(hx + 10, hy - 4, 2, 2, '1c2320'); r(hx + 4, hy - 1, 14, 1, '2f9a4a')
    if hat == 'bunny':
        for x, t in ((7, 0), (12, 1)):
            r(hx + x, hy - 11 + t, 3, 11 - t, 'fbf4ee'); r(hx + x + 1, hy - 10 + t, 1, 9 - t, 'f5aebc')
        r(hx + 5, hy - 1, 12, 1, 'f58aa8')
    if hat == 'starhat':
        r(hx + 4, hy - 1, 14, 2, 'ffffff'); r(hx + 6, hy - 10, 10, 9, 'ffffff')
        for x in (0, 1, 4, 5, 8, 9): r(hx + 6 + x, hy - 10, 1, 6, 'd23a3a')
        r(hx + 6, hy - 4, 10, 3, '2b4aa0'); [r(hx + x, hy - 3, 1, 1, 'ffffff') for x in (7, 10, 13)]; r(hx + 4, hy, 14, 1, 'd4d8e4')
    if hat == 'witch':
        r(hx + 2, hy - 1, 18, 2, '55367f'); r(hx + 3, hy - 1, 16, 1, '8a5cc0')
        for y, (x, w) in enumerate(((13, 3), (12, 3), (11, 4), (10, 4), (9, 5), (9, 5), (8, 7), (7, 8), (7, 9), (6, 10))): r(hx + x, hy - 11 + y, w, 1, '55367f'); r(hx + x, hy - 11 + y, 1, 1, '8a5cc0')
        r(hx + 6, hy - 3, 10, 2, 'f5822a'); r(hx + 10, hy - 3, 2, 2, 'ffd257')

# ---------------------------------------------------------------- his click reactions: settings for each drawing (8 a second)
START, LEN = 65, dict(pet=24, nose=14, ears=12, back=28, tail=20, paws=26, look=20, thunder=10)
HELD, SHAKE = 11, 15                                   # drawings while he is being moved (how they go: see held), and of the shake he gives himself after

def react(name, i):
    n = LEN[name]; end = i >= n - 2; first = i < 1
    if name == 'pet':
        hearts = [(30 + (k * 5) % 9 - 4 * (k % 2) + (1 if (i + k) % 4 > 1 else 0), 27 - (i - s0)) for k, s0 in enumerate((2, 7, 12)) if 0 <= i - s0 < 12]
        return dict(eyes=1 if i < 2 or end else 2, hx=0 if end else round(1.6 * math.sin(i * math.pi / 6)), hy=0 if i < 2 or end else 1, earL=0 if i < 2 or end else 1, earR=0 if i < 3 or end else 1, hearts=hearts)      # leans into it, one way and the other
    if name == 'nose': return dict(eyes=2 if i in (0, 9, 11) else 0 if i > 9 else 3, hy=-1 if 0 < i < 6 else 0)
    if name == 'ears': return dict(earL=(i // 1) % 2 if i < 10 else 0, earR=(i + 1) % 2 if i < 10 else 0, eyes=2 if 1 <= i < 9 else 1 if i == 9 else 0)
    if name == 'back':
        d = dict(eyes=1 if i < 2 or end else 2, tail=[1, 1, 1, 1, 1, 1, 1, 1, 1, 1.5, 2, 2.7, 3.5, 4.3, 5, 5.6, 6, 6.2, 6.2, 6, 5.6, 5, 4.3, 3.5, 2.7, 2, 1.5, 1][i])      # his tail comes up as the hand gets to it
        if 1 <= i < 18: d['rub'] = 36 - i
        if 8 <= i < 22: d['hearts'] = [(28, 26 - (i - 8))]
        return d
    if name == 'tail': return dict(tail=[1, 2.2, 4, 5.8, 6.8, 6.8, 5.8, 4, 2.2, 1.2, 1.2, 2.2, 3.8, 5, 5.4, 4.8, 3.6, 2.4, 1.5, 1][i], eyes=0, hx=-1 if 1 < i < 17 else 0)
    if name == 'paws':
        k = (i - 1) % 12; up = [1, 2, 3, 3, 2, 1][k % 6] if 0 < i < n - 1 else 0                                      # kneading: one, then the other
        return dict(eyes=1 if i < 2 or end else 2, pawL=up if k < 6 else 0, pawR=up if k >= 6 else 0, hy=1 if up > 1 else 0, hearts=[(30, 26 - (i - 6))] if 6 <= i < 18 else [])
    if name == 'thunder': return dict(earL=[0, 0, 1, 1, 0, 1, 1, 1, 0, 0][i], earR=[0, 0, 1, 1, 1, 0, 1, 1, 0, 0][i], eyes=3 if 1 < i < 8 else 0, hy=[0, 0, -1, 0, 1, 1, 1, 0, 0, 0][i])     # what was that?
    return dict(eyes=4 if 1 < i < 16 else 0)          # look: down at what he is lying on

def held(i):                                              # 0 his ears go back; then 1 to 5, leaning left to right, and 6 to 10 the same with his tail the other way
    if i == 0: return dict(earL=2, earR=2, eyes=0, hy=0, tail=1)
    lean = (i - 1) % 5 - 2
    return dict(earL=3, earR=3, eyes=5 if lean > 0 else 6 if lean < 0 else 0, hx=lean, hy=1, tail=.6 if i < 6 else 2)

def shake(i):                                             # put down again: a quick shake from the ears down, and he is himself again
    if i < 2 or i > 11: return dict(earL=(3, 2)[i] if i < 2 else 0, earR=(3, 2)[i] if i < 2 else 0, eyes=(1, 2)[i] if i < 2 else (2, 1, 0)[i - 12], hy=1 if i < 2 else 0, tail=1)
    s = 1 if i % 2 else -1; far = (1, 2, 2, 2, 2, 2, 2, 1, 1, 0)[i - 2]
    return dict(eyes=2, hx=s * far, hy=1 if i < 9 else 0, earL=(2 if s > 0 else 0) if far else 0, earR=(2 if s < 0 else 0) if far else 0, tail=1 + far * (.8 if i % 4 < 2 else .3))

def cat(f, a={}, hat=None, cold=False):
    v = Canvas(); draw_cat(v, f % N, a, hat, cold); return v.g
