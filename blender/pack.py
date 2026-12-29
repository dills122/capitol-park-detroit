"""Packs the empty-city pieces for the browser.

  blender -b --factory-startup --python-exit-code 1 -P pack.py -- dusk-view -.35 [1,2,4]
  blender -b --factory-startup --python-exit-code 1 -P pack.py -- looks
  blender -b --factory-startup --python-exit-code 1 -P pack.py -- parts summer-view whole      (then 0 and 1, which can run side by side)

Each piece becomes c (light, stored on a log curve, haze already in it) and d (how far away, which way the brush goes, what sways).
"""
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); OUT = f'{HERE}/../live/data'
import bpy
import numpy as np
import OpenImageIO as oi
import PyOpenColorIO as ocio
import finish as F

LUM = np.array((.2126, .7152, .0722), np.float32); DARK = ('dusk', 'rain', 'snow')
C, TOP = 60., 16.                      # light x is stored as log2(1 + 60 x) / log2(1 + 60 * 16)
Z0, ZS = 16., 8.                       # distance z is stored as log2(z / 16) / 8, so 16 m to 4 km


def write(path, a):
    b = oi.ImageBuf(np.ascontiguousarray(a)); b.write(path)


def cwebp(png, out, *how):
    subprocess.run(['cwebp', '-quiet', *how, png, '-o', out], check=True); os.remove(png)


def rays(cam, q, i, j, w, h):
    x = ((np.arange(w) + .5) / w + i) / q * 2 - 1; y = 1 - ((np.arange(h) + .5) / h + j) / q * 2
    return x[None, :] * cam['tan'], (y * 9 / 16)[:, None] * cam['tan'] + 2 * cam['shift'] * cam['tan']


def prepare(L, cam, q, i, j):
    h, w = L['z'].shape; x, y = rays(cam, q, i, j, w, h); R = np.array(cam['turn'], np.float32); sky = (L['z'] > 1e5) & (R[2, 0] * x + R[2, 1] * y - R[2, 2] > 0)
    L['z'] = np.where((L['z'] > 1e5) & ~sky, 9e4, L['z']); return sky, x, y


def brush(L, sky, x, y, cam, q, i, j):
    h, w = L['z'].shape; soft = F.blur(L['n'], max(2., w * q / 420)); steady = np.sqrt((soft ** 2).sum(-1)); up = soft[..., 2]; R = np.array(cam['turn'], np.float32)
    wall = np.stack([-soft[..., 1], soft[..., 0], 0 * up], -1); street = np.array((.36, .933, 0), np.float32) * np.ones((h, w, 1), np.float32)
    d = np.where((up > .6)[..., None], street, wall) @ R; a = np.arctan2(d[..., 1] + y * d[..., 2], d[..., 0] + x * d[..., 2]) % np.pi
    ys, xs = ((np.arange(h) / h + j) / q)[:, None], ((np.arange(w) / w + i) / q)[None, :] * 16 / 9; air = (.10 + .16 * np.sin(xs * 2.3 + 1.1 * np.sin(ys * 5.1)) + .10 * np.sin(ys * 9 - xs * 3.1)) % np.pi
    return np.where(sky, air / np.pi, np.where(steady > .78, a / np.pi, 0))


def plate(name, ev='0', sizes='1,2,4'):
    mood = name.split('-')[0]; src = f'{HERE}/build/plates/{name}'; dst = f'{OUT}/{name}'; os.makedirs(dst, exist_ok=True); cam = json.load(open(f'{src}-1-0-0.json')); L = F.layers(f'{src}-1-0-0.exr'); lum = lambda a: a @ LUM
    sky, x, y = prepare(L, cam, 1, 0, 0); c = L['rgb']; hc, dist = F.HAZE[mood]; base = np.array(hc, np.float32); ref = float(np.percentile(lum(c[sky]), 40)); fog = base / lum(base) * ref * .8; pull = mood in ('noon', 'autumn', 'golden')
    def hazy(c, z, sky):
        k = (1 - np.exp(-np.maximum(z - 70, 0) / dist)) * ~sky; c = c * (1 - k[..., None]) + fog * k[..., None]
        if pull:
            g = lum(c)[..., None]; c = np.where(sky[..., None], (g + (c - g) * 1.5).clip(0) * (.5 if mood != 'golden' else .62), c)
        return c
    t = hazy(c, L['z'], sky); key = np.exp(np.mean(np.log(np.maximum(lum(t[~sky]), 1e-5)))); e = float(np.log2(.135 / key) + float(ev)); made = []
    for q in map(int, sizes.split(',')):
        for j in range(q):
            for i in range(q):
                p = f'{src}-{q}-{i}-{j}.exr'
                if not os.path.exists(p):
                    print('missing', p); continue
                L = F.layers(p); sky, x, y = prepare(L, cam, q, i, j); h, w = L['z'].shape; v = hazy(L['rgb'], L['z'], sky) * 2 ** e; v = np.log2(1 + C * v.clip(0, TOP)) / math.log2(1 + C * TOP)
                n = np.random.default_rng(1).random((h, w, 3)) - .5; o = f'{dst}/{q}-{i}-{j}'; write(o + 'c.png', (v * 255 + .5 + n).clip(0, 255).astype(np.uint8)); cwebp(o + 'c.png', o + 'c.webp', '-q', '90', '-sharp_yuv', '-m', '4')
                z = (np.log2(np.maximum(L['z'], Z0) / Z0) / ZS).clip(0, 1); z = np.where(sky, 1, z)[::2, ::2]; k = (z * 8191 + .5).astype(int); g = brush(L, sky, x, y, cam, q, i, j)[::2, ::2]; m = np.where(L['obj'] == 2, 2, np.where(L['mat'] == 1, 1, 0))[::2, ::2]; far = L['z'][::2, ::2] > 260
                write(o + 'd.png', np.stack([k >> 5, (k & 31) * 8, np.where(g > 0, 1 + np.round(g * 61).astype(int), 0) + 64 * np.where(far, 0, m)], -1).astype(np.uint8)); cwebp(o + 'd.png', o + 'd.webp', '-lossless', '-m', '4'); made.append([q, i, j])
    json.dump(dict(eye=[52.4, -60.1, 43], turn=cam['turn'], tan=cam['tan'], shift=cam['shift'], exposure=e, haze=[float(q) for q in fog * 2 ** e], hazeDist=dist, tiles=made), open(f'{dst}/plate.json', 'w')); print('packed', name, len(made), 'exposure', round(e, 2))


def looks():
    """The whole color recipe (film curve, saturation, paint box) as two color cubes, 33 steps a side."""
    n = 33; g = 2 ** (np.arange(n) / (n - 1) * 17 - 12.5); g[0] = 0; B, G, R = np.meshgrid(g, g, g, indexing='ij'); c = np.stack([R, G, B], -1).astype(np.float32).reshape(n, n * n, 3)
    cfg = ocio.Config.CreateFromFile(os.path.join(bpy.utils.resource_path('LOCAL'), 'datafiles/colormanagement/config.ocio')); t = ocio.DisplayViewTransform('scene_linear', 'sRGB', 'AgX'); v = ocio.LegacyViewingPipeline(); v.setDisplayViewTransform(t); v.setLooksOverrideEnabled(True); v.setLooksOverride('AgX - Medium High Contrast')
    out = np.ascontiguousarray(c); v.getProcessor(cfg).getDefaultCPUProcessor().applyRGB(out); l = (out @ np.array((.3, .59, .11), np.float32))[..., None]; out = np.clip(l + (out - l) * 1.16, 0, 1)
    for name, mood in (('dark', 'dusk'), ('day', 'noon')):
        a = F.palette(out, mood).reshape(n, n, n, 3); write(f'{OUT}/color-{name}.png', (a.transpose(1, 0, 2, 3).reshape(n, n * n, 3) * 255 + .5).astype(np.uint8))      # rows green, columns blue then red
    print('looks saved')


# ---- the city's light in parts (see parts.py). Each piece becomes six pictures:
#   k surface color   s sky light: overhead, sunset side, sunrise side   l south sky, street lamps, shops   w every room lit   d distance, brush, sway   n which way it faces, which window
SKYC, SKYT, LAMC, LAMT = 30., 4., 60., 64.
log = lambda x, c, top: np.log2(1 + c * x.clip(0, top)) / math.log2(1 + c * top)


def channels(path):
    import OpenEXR
    with OpenEXR.File(path, separate_channels=True) as f:
        ch = {k: np.array(v.pixels, np.float32) for i in range(len(f.parts)) for k, v in f.channels(i).items()}
    return lambda n: np.stack([ch[next(k for k in ch if f'.{n}.' in k and k.endswith('.' + q))] for q in 'RGB'], -1), ch


half = lambda a: a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, -1).mean((1, 3))


def piece(src, q, i, j):
    p = f'{src}-{q}-{i}-{j}'; A, B, W, T = (channels((p.replace('-wet', '') if k == 't' else p) + k + '.exr') for k in 'abwt'); a, c = A
    K = a('Diffuse Color') + .5 * a('Glossy Color') + .02; x, y = a('Combined') / K, B[0]('Combined') / K; t = T[0]('Combined'); whole = np.abs(t - t.round()) < 1e-3
    code = np.where((t[..., 0] > .5) & whole[..., 0], t[..., 0].round(), np.where((t[..., 1] > .5) & whole[..., 1], 1024 + t[..., 1].round(), 0)).astype(int); ix = lambda n: next(c[k] for k in c if n in k)
    return dict(K=K, s=x, l=y, w=W[0]('Combined'), code=code, z=ix('Depth.Z'), n=np.stack([c[next(k for k in c if '.Normal.' in k and k.endswith('.' + v))] for v in 'XYZ'], -1), mat=ix('Material Index'), obj=ix('Object Index'))


def cutout(L, sky):
    """How much of each pixel is city rather than sky; and the city's colors carried a little way past its edge, so no sky is baked into the skyline."""
    h, w = sky.shape; p = np.pad(~sky, 1, mode='edge').astype(np.float32); near = [p[1 + a:1 + a + h, 1 + b:1 + b + w] for a in (-1, 0, 1) for b in (-1, 0, 1)]; cover = sum(near) / 9; good = cover > .999
    if good.all() or not good.any():
        return L, cover
    ys = np.where(~good.all(1))[0]; y0, y1 = max(0, ys[0] - 8), min(h, ys[-1] + 9); X = np.concatenate([L[k][y0:y1] for k in ('K', 's', 'l')], -1); g = good[y0:y1].copy(); X[~g] = 0
    for _ in range(7):
        P, G = np.pad(X, ((1, 1), (1, 1), (0, 0))), np.pad(g, 1).astype(np.float32); H, W = g.shape; s = sum(P[1 + a:1 + a + H, 1 + b:1 + b + W] for a in (-1, 0, 1) for b in (-1, 0, 1)); n = sum(G[1 + a:1 + a + H, 1 + b:1 + b + W] for a in (-1, 0, 1) for b in (-1, 0, 1)); new = ~g & (n > 0); X[new] = s[new] / n[new][:, None]; g |= new
    out = dict(L)
    for i, k in enumerate(('K', 's', 'l')):
        out[k] = L[k].copy(); out[k][y0:y1] = X[..., i * 3:i * 3 + 3]
    return out, cover


def emit(dst, L, cam, q, i, j):
    sky, x, y = prepare(L, cam, q, i, j); L, cover = cutout(L, sky); h, w = L['z'].shape; o = f'{dst}/{q}-{i}-{j}'; n = np.random.default_rng(1).random((h, w, 3)) - .5; put = lambda k, a, m, *how: (write(o + k + '.png', (a * 255 + .5 + m).clip(0, 255).astype(np.uint8)), cwebp(o + k + '.png', o + k + '.webp', *how)); lossy = ('-q', '88', '-sharp_yuv', '-exact', '-m', '4')
    put('k', np.dstack([L['K'].clip(0, 1) ** .5, cover]), np.dstack([n, 0 * cover]), *lossy); put('s', log(L['s'], SKYC, SKYT), n, *lossy); put('l', np.stack([log(L['l'][..., 0], SKYC, SKYT), log(L['l'][..., 1], LAMC, LAMT), log(L['l'][..., 2], LAMC, LAMT)], -1), n, *lossy); put('w', log(half(L['w']), C, TOP), n[::2, ::2], *lossy)
    if '-wet' in dst:
        return                             # how far away things are, which way they face and which window is which: as in the dry picture
    z = np.where(sky, 1, (np.log2(np.maximum(L['z'], Z0) / Z0) / ZS).clip(0, 1))[::2, ::2]; k = (z * 8191 + .5).astype(int); g = brush(L, sky, x, y, cam, q, i, j)[::2, ::2]; m = np.where(L['obj'] == 2, 2, np.where(L['mat'] == 1, 1, 0))[::2, ::2]; far = L['z'][::2, ::2] > 260
    c = L['code']; c = np.pad(c, 1); c = np.max([c[1 + a:1 + a + h, 1 + b:1 + b + w] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0) * (L['code'] == 0) + L['code']; c = c[::2, ::2]                  # a window's number covers its soft edge too
    write(o + 'd.png', np.stack([k >> 5, (k & 31) * 8 + (c >> 8), np.where(g > 0, 1 + np.round(g * 61).astype(int), 0) + 64 * np.where(far, 0, m)], -1).astype(np.uint8)); cwebp(o + 'd.png', o + 'd.webp', '-lossless', '-m', '4')
    v = L['n'][::2, ::2]; v = v / np.maximum(np.abs(v).sum(-1, keepdims=True), 1e-6); s = np.where(v[..., :2] >= 0, 1, -1); f = np.where(v[..., 2:] < 0, (1 - np.abs(v[..., 1::-1])) * s, v[..., :2]); f = ((f * .5 + .5) * 255 + .5).astype(int)
    write(o + 'n.png', np.stack([f[..., 0], f[..., 1], c & 255], -1).astype(np.uint8)); cwebp(o + 'n.png', o + 'n.webp', '-lossless', '-m', '4')


def shrink(four):
    """Four pieces of a big picture, a b / c d, as one of half the scale."""
    out = {}
    for k in four[0]:
        a = np.concatenate([np.concatenate(four[0:2] and [four[0][k], four[1][k]], 1), np.concatenate([four[2][k], four[3][k]], 1)], 0); f = k in ('K', 's', 'l', 'w', 'n')
        out[k] = half(a) if f else a[::2, ::2]
    return out


def light_weighted(L):                      # so that averaging keeps the light right, not the ratio
    return {**L, 's': L['s'] * L['K'], 'l': L['l'] * L['K']}


def back(L):
    return {**L, 's': L['s'] / L['K'], 'l': L['l'] / L['K']}


def bounce(src, dst, cam):
    """Sunlight after its first bounce: smooth it without crossing edges, then store small."""
    a, c = channels(f'{src}-1-0-0a.exr'); N = np.stack([c[next(k for k in c if '.Normal.' in k and k.endswith('.' + v))] for v in 'XYZ'], -1); z = next(c[k] for k in c if 'Depth.Z' in k); k = N.shape[0] // 360; N, z = N[k // 2::k, k // 2::k], np.log2(z[k // 2::k, k // 2::k].clip(1, 1e5))
    for s in ('s0', 's1', 's2', 's3', 's4', 's5'):
        x = channels(f'{src}-1-0-0{s}.exr')[0]('Diffuse Indirect'); x = np.minimum(x, 3.); r = x.shape[0] // 360; x = x.reshape(360, r, 640, r, 3).mean((1, 3))
        for step in (1, 2, 4, 2, 1):
            tot, wt = np.zeros_like(x), np.zeros(x.shape[:2] + (1,), np.float32)
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    g = lambda a: np.roll(a, (dy * step, dx * step), (0, 1)); w = math.exp(-(dx * dx + dy * dy) / 4) * np.exp(-((g(N) - N) ** 2).sum(-1) * 5 - ((g(z) - z) * 9) ** 2)[..., None]; tot += g(x) * w; wt += w
            x = tot / wt
        write(f'{dst}/{s}.png', ((x / 2).clip(0, 1) ** .5 * 255 + .5).astype(np.uint8)); cwebp(f'{dst}/{s}.png', f'{dst}/{s}.webp', '-q', '92', '-sharp_yuv', '-m', '4')


def parts(name, rows='0,1', small='yes'):
    """name: summer-view. rows: which pairs of rows of the 4 x 4 pieces to pack in this run, so that runs can go side by side; 'whole' packs just the 1 x 1 picture."""
    src, dst = f'{HERE}/build/parts/{name}', f'{OUT}/{name}'; os.makedirs(dst, exist_ok=True); cam = json.load(open(f'{src}-1-0-0a.json'))
    if rows == 'whole':
        emit(dst, piece(src, 1, 0, 0), cam, 1, 0, 0); '-wet' in name or bounce(src, dst, cam)
    else:
        for J in map(int, rows.split(',')):
            for I in range(2):
                four = []
                for j in range(2):
                    for i in range(2):
                        L = piece(src, 4, I * 2 + i, J * 2 + j); four.append(light_weighted(L)); emit(dst, dict(L), cam, 4, I * 2 + i, J * 2 + j)
                emit(dst, back(shrink(four)), cam, 2, I, J); print('packed', name, I, J, flush=True)
    if '-wet' in name:
        return print('packed', name, rows)
    made = sorted([int(v) for v in f[:-6].split('-')] for f in os.listdir(dst) if f.endswith('k.webp')); json.dump(dict(eye=[52.4, -60.1, 43], turn=cam['turn'], tan=cam['tan'], shift=cam['shift'], tiles=made), open(f'{dst}/plate.json', 'w')); print('plate', name, len(made), 'pieces')


a = sys.argv[sys.argv.index('--') + 1:]; looks() if a[0] == 'looks' else parts(*a[1:]) if a[0] == 'parts' else plate(*a)
