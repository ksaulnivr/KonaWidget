# Packs the pixel cat, his rooms, the skies and the weather for the widget.   usage: python pixel.py <packDir>
#   scenes.txt : one line per scene, key|title|what he wears|season (empty for a holiday)|out in the open or in|how many stages its season has|which place the moon takes
#   <key>.room for a holiday; <key>~<stage>.room and <key>~<stage>@lit.room (dusk and dark) for an everyday place; newyear@party.room: midnight; cat-<what he wears>[-<pose>].set (with .eyes: where his open eyes are in each drawing, .map: which part of him is where), sky-<time>-<weather>.set, fall-<weather>.set, umbrella.set, puddles.set (after the rain), meteors.set :
#       int32 clips; per clip int32 drawings, bytes; then the clips. Clip 0 is the 10 s loop, the others are click reactions. Each drawing is
#       int32 length + raw deflate of 72x54 premultiplied BGRA, the first whole, later ones as byte differences.
#       In a reaction the colour KEEP means "whatever the loop shows here". In everyday rooms alpha says what a block is (see rooms.py).
#   In sky-*.set the clips after the reaction are its parts by themselves (PARTS in sky.py), and bands.txt has the colours behind them; the last two in fall-*.set are the same weather with few and with some of it.
#   cat-<what he wears>-moves.set : from one pose to the next, one clip per line of NAMES in moves.py, the same order as Scene.Ways
#   <key>.map, <key>~<stage>.map : 72*54 bytes: which reaction a click plays (0 none, 10+n the room's clip n, 40 the sky; 1..8, parts of the cat, are in his own maps), then one byte per room
#       clip: 1 he looks down at it, 2 a gust of wind moves it
import sys, os, struct, zlib
import numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
import sky, poses, moves
from rooms import Canvas, SCENES as HOLIDAYS, LOOK, MOVING, SKY, W, H, N, c, room as holiday_room
from seasons import SEASONS, season_room
from cat import cat, START, LEN
KEEP = (1, 0, 0, 0); SKY_ID = 40
SCENES = {**SEASONS, **HOLIDAYS}
def room(key, f, a={}, lit=False, stage=None): return season_room(key, f, a, lit, stage) if key in SEASONS else holiday_room(key, f, a)

def squash(b): z = zlib.compressobj(9, zlib.DEFLATED, -15); return z.compress(b) + z.flush()

def clip(frames):
    out, last = bytearray(), None
    for g in frames:
        z = squash((g if last is None else g - last).tobytes()); out += struct.pack('<i', len(z)) + z; last = g
    return len(frames), bytes(out)

def save(path, clips):
    with open(path, 'wb') as o:
        o.write(struct.pack('<i', len(clips)))
        for n, b in clips: o.write(struct.pack('<ii', n, len(b)))
        for n, b in clips: o.write(b)

bgra = lambda g: g[..., [2, 1, 0, 3]]

def reaction(key, name, loop, lit=False, stage=None):
    s = SCENES[key]; moving = s.get('moves', MOVING.get(key, {})); fr = [room(key, START + i, {name: i}, lit, stage) for i in range(s['len'][name])]; diff = [(g != loop[(START + i) % N]).any(-1) for i, g in enumerate(fr)]
    if name in moving:
        still = np.zeros((H, W), bool)
        for x, y, w, h in [moving[name]] if moving[name] else s['areas'][name]: still[y:y + h, x:x + w] = True
        still &= np.any([(g != loop[0]).any(-1) for g in loop], 0); diff = [d | still for d in diff]
    return keep(fr, diff)

def keep(fr, diff):
    out = []
    for g, d in zip(fr, diff): q = bgra(g).copy(); q[~d] = KEEP; out.append(q)
    return out

def click_map(key, loop):
    m = np.zeros((H, W), np.uint8); names = list(SCENES[key]['areas'])
    clear = np.mean([(g == SKY).all(-1) for g in loop], 0) > .5; solid = ~clear; near = solid.copy(); near[1:] |= solid[:-1]; near[:-1] |= solid[1:]
    for k, n in enumerate(names):
        for x, y, w, h in SCENES[key]['areas'][n]:
            a = np.zeros((H, W), bool); a[max(y, 0):y + h, max(x, 0):x + w] = True
            m[a & near if n == 'lights' and key in SEASONS else a] = 11 + k
        if k == 0: m[clear] = SKY_ID
    return m.tobytes() + bytes((n in LOOK) + 2 * (n in SCENES[key].get('windy', ())) for n in names)

def do_room(job):
    key, stage, out = job; name = os.path.join(out, key if stage is None else f'{key}~{stage}'); loop = [room(key, f, {}, False, stage) for f in range(N)]
    save(name + '.room', [clip([bgra(g) for g in loop])] + [clip(reaction(key, n, loop, False, stage)) for n in SCENES[key]['areas']])
    if key in SEASONS:
        dark = [room(key, f, {}, True, stage) for f in range(N)]
        save(name + '@lit.room', [clip([bgra(g) for g in dark])] + [clip(reaction(key, n, dark, True, stage)) for n in SCENES[key]['areas']])
    if key == 'newyear': save(name + '@party.room', [clip([bgra(holiday_room(key, f, {}, True)) for f in range(N)])])
    open(name + '.map', 'wb').write(click_map(key, loop))
    step = [int((loop[i] != loop[(i + 1) % N]).any(-1).sum()) for i in range(N)]
    return f"{key}{'' if stage is None else stage}: blocks changing per drawing median {int(np.median(step))}, most {max(step[:-1])}, last back to first {step[-1]}"

def do_cat(job):
    hat, pose, out = job; path = os.path.join(out, f"cat-{hat}{'' if pose == 'lie' else '-' + pose}")
    if pose == 'stretch':
        fr = [Canvas() for i in range(24)]
        for i, v in enumerate(fr): poses.stretch(v, i, hat)
        save(path + '.set', [clip([bgra(v.g) for v in fr])]); return
    if pose == 'moves': save(path + '.set', [clip([bgra(g) for g in moves.frames(w, hat)]) for w in moves.NAMES]); return
    loop = [poses.drawn(pose, f, {}, hat) for f in range(N)]; look = [loop]
    clips = [clip([bgra(poses.drawn(pose, START + i, poses.react_in(pose, n, i), hat)[0]) for i in range(poses.length(pose, n))]) for n in poses.CLIPS]
    if pose == 'loaf':                                    # he dozes off in this loop; this one stays awake while the mouse is about
        look.append([poses.drawn(pose, f, dict(eyes=poses.awake(f)), hat) for f in range(N)]); clips.append(clip([bgra(g) for g, e in look[1]]))
    clips += [clip([bgra(poses.drawn(pose, START, poses.react_in(pose, n, i), hat)[0]) for i in range(poses.length(pose, n))]) for n in ('held', 'shake')]      # always the last two
    save(path + '.set', [clip([bgra(g) for g, e in loop])] + clips)
    open(path + '.eyes', 'wb').write(b''.join(bytes(e or (255,) * 4) for l in look for g, e in l))
    open(path + '.map', 'wb').write(poses.parts(pose, hat).tobytes())

def do_sky(job):
    time, kind, out = job; loop = [sky.sky(time, kind, f) for f in range(N)]; fr = [sky.sky(time, kind, (START + i) % N, i) for i in range(sky.LEN)]
    still = np.zeros((H, W), bool); still[2:24, 19:58] = True; still &= np.any([(g != loop[0]).any(-1) for g in loop], 0)     # the sun, or the cloud that answers
    save(os.path.join(out, f'sky-{time}-{kind}.set'), [clip([bgra(g) for g in loop]), clip(keep(fr, [(g != loop[(START + i) % N]).any(-1) | still for i, g in enumerate(fr)]))] + [clip([bgra(sky.sky(time, kind, f, None, part)) for f in range(N)]) for part in sky.PARTS])

def do_fall(job):
    kind, out = job
    if kind == 'puddles': save(os.path.join(out, 'puddles.set'), [clip([bgra(sky.puddles(n, f)) for f in range(N)]) for n in range(6)] + [clip([bgra(sky.splash(i)) for i in range(13)])]); return
    if kind == 'meteors': save(os.path.join(out, 'meteors.set'), [clip([bgra(sky.meteor(k, i)) for i in range(9)]) for k in range(len(sky.METEORS))] + [clip([bgra(sky.birds(i)) for i in range(sky.LEN)])]); return
    if kind == 'umbrella': save(os.path.join(out, 'umbrella.set'), [clip([bgra(sky.umbrella())]), clip([bgra(sky.umbrella(i)) for i in range(sky.LEN)])] + [clip([bgra(sky.umbrella(None, q)) for q in way]) for way in (sky.OPENING, sky.OPENING[::-1])]); return
    save(os.path.join(out, f'fall-{kind}.set'), [clip([bgra(sky.weather(kind, f)) for f in range(N)]), clip([bgra(sky.burst(kind, i)) for i in range(sky.LEN)])] + ([clip([bgra(sky.few(kind, f, n)) for f in range(N)]) for n in (0, 1)] if kind != 'fog' else []))

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    with ProcessPoolExecutor(max(2, min(20, (os.cpu_count() or 4) - 4))) as ex:
        a = ex.map(do_room, [(k, n, out) for k in SCENES for n in (range(SEASONS[k]['stages']) if k in SEASONS else [None])]); b = ex.map(do_cat, [(h, p, out) for h in {s['hat'] for s in SCENES.values()} for p in poses.POSES + ('stretch', 'moves')])
        d = ex.map(do_sky, [(t, w, out) for t in sky.TIMES for w in sky.WEATHERS]); e = ex.map(do_fall, [(k, out) for k in sky.KINDS + ('umbrella', 'puddles', 'meteors')])
        for line in a: print(line)
        list(b), list(d), list(e)
    open(os.path.join(out, 'scenes.txt'), 'w', newline='\n').write('\n'.join(f"{k}|{s['title']}|{s['hat']}|{s.get('season', '')}|{s.get('where', 'in')}|{s.get('stages', 1)}|{s.get('moon', 0)}" for k, s in SCENES.items()))
    open(os.path.join(out, 'bands.txt'), 'w', newline='\n').write('\n'.join(f"{t}|{w}|{'|'.join(sky.BANDS[w][k])}|{'|'.join(sky.CLOUD[w][k])}" for k, t in enumerate(sky.TIMES) for w in sky.WEATHERS))
    face = np.zeros((30, 30, 4), np.uint8); face[:] = c('a9d8e6'); me = cat(20)[13:43, 33:63]; face[me[..., 3] > 0] = me[me[..., 3] > 0]     # app icon: his face, corners stepped off
    for j, k in enumerate((4, 2, 1, 1)):
        for row in (j, 29 - j): face[row, :k] = face[row, 30 - k:] = 0
    Image.fromarray(face).resize((240, 240), Image.NEAREST).resize((256, 256), Image.LANCZOS).save(os.path.join(out, 'cat.ico'), sizes=[(q, q) for q in (16, 24, 32, 48, 256)])
    print('total KB', sum(os.path.getsize(os.path.join(out, f)) for f in os.listdir(out)) // 1024)
