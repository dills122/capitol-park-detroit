"""The buildings around the square. The Farwell, The Albert and the Malcomson follow the user's photos."""
import math

from kit import area, ccw, inside, lin, mixc, pick, rnd, shade, stand, wall

WARM = ['#ffd9a8', '#ffe2bd', '#ffcf94', '#ffe9cf', '#ffc98a', '#f7dcc0']
WALLS = ['#d8c3a0', '#cdb08a', '#b98d68', '#c9b79c', '#d9cbb2', '#a9795a', '#b7ab8c', '#9aa38a', '#8f9ba3', '#c08a6a']
CLOTH = ['#8d3a2c', '#33506a', '#4f6a4c', '#c79a4a', '#5a4032', '#2f3238', '#a8674a']
SPILL = []          # light that falls out of shop doors: (x, y, z, nx, ny, width, strength)
HEIGHT = {114011114: 33.3, 107363690: 25, 469123916: 24.5, 469123914: 22.6, 469123922: 6.5, 114016327: 50, 68997035: 49, 903964555: 17.5, 469123926: 21, 114015470: 38, 114015736: 31, 114015737: 22, 114015738: 78, 908080402: 27, 908080403: 6.5, 69349717: 73, 107360365: 23, 107360369: 14, 309654236: 6, 512319151: 26, 69409381: 40, 69349730: 133, 1189932817: 25, 69409235: 48, 1066234397: 100, 112890059: 40, 903964557: 5, 309654235: 8, 309654234: 14}


def height(b):
    try:
        h = float(b['height'])
    except (TypeError, ValueError):
        h = 0
    return HEIGHT.get(b['id']) or h or (float(b['levels']) * 3.8 if b['levels'] else 12)


def edges(pts):
    p = ccw(pts)
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        if math.hypot(b[0] - a[0], b[1] - a[1]) > .05:
            yield (*wall(a, b), a, b)


# ---------------------------------------------------------------- windows and the rooms behind them
ROOMS, NUMBER = [], {}      # every room behind a window, for the live painting; and which number each one has


def number(M, F, u, z, w, seed, shop):
    if seed not in NUMBER:
        ROOMS.append(dict(at=[round(float(q), 1) for q in F.at(u, z, w)], where=M.obj.split('/')[-1], shop=bool(shop), seed=seed)); NUMBER[seed] = len(ROOMS)
    return float(NUMBER[seed])


def room(M, F, u0, u1, z0, z1, w, seed, shop=False, always=None):
    """What you see through a window: walls, a ceiling light, a few things."""
    e = .4 if shop else .03; u0, u1, z0, z1 = u0 + e, u1 - e, z0 + .02, z1 - .02
    D = 7.5 if shop else 3.6 + 1.6 * rnd(seed, 'D')
    lit = 1. if shop else (rnd(seed, 'on') < .46 if always is None else always)
    k = (.32 + .75 * rnd(seed, 'k')) if shop else (.4 + 1.25 * rnd(seed, 'k') ** 1.5) * (1 if lit else -1); no = number(M, F, (u0 + u1) / 2, (z0 + z1) / 2, w, seed, shop); ROOMS[int(no) - 1]['on'] = bool(lit)
    warm = (1., .97, .92)
    base = lin(pick(WALLS, rnd(seed, 'c')))
    tint = lambda c, q=1.: tuple(a * b * q for a, b in zip(lin(c), warm))
    P, a, b = F.at, w, w - D
    R = lambda v, c, uv: M.add('room', v, [(0, 1, 2, 3)], c, uv, (rnd(seed), k, no))
    l, r = .35 + .65 * rnd(seed, 'l'), .35 + .65 * rnd(seed, 'r')
    R([P(u0, z0, b), P(u1, z0, b), P(u1, z1, b), P(u0, z1, b)], tint(base), [(l, .1), (r, .1), (r, 1), (l, 1)])
    R([P(u0, z0, a), P(u0, z0, b), P(u0, z1, b), P(u0, z1, a)], tint(base, .85), [(.35, .1), (l, .1), (l, 1), (.35, 1)])
    R([P(u1, z0, b), P(u1, z0, a), P(u1, z1, a), P(u1, z1, b)], tint(base, .85), [(r, .1), (.35, .1), (.35, 1), (r, 1)])
    R([P(u0, z1, a), P(u0, z1, b), P(u1, z1, b), P(u1, z1, a)], tint('#efe6d6', .9), [(.5, .8), (l, .9), (r, .9), (.5, .8)])
    R([P(u0, z0, b), P(u0, z0, a), P(u1, z0, a), P(u1, z0, b)], tint(pick(['#6b4a32', '#7d5a3e', '#5a4a40', '#87735c'], rnd(seed, 'f'))), [(l, .7), (.6, .5), (.6, .5), (r, .7)])
    wd = u1 - u0
    aux = (rnd(seed), k, no); on = 1 if lit else -1
    if shop:
        n = max(2, int(wd / 1.7))
        for i in range(n):                              # pendant lamps over tables and counters
            for j, q in enumerate((1.5, 3.6)):
                u = u0 + wd * (i + .5) / n
                M.ball('glow', P(u, z1 - .9, w - q), .11, (1., .74, .42), 8, 5, (no, 26., .4))
                M.box('room', F, u - .42, u + .42, z0 + .7, z0 + .77, w - q - .4, w - q + .4, tint('#8a5c3a'), aux=aux)
                for s in (-.62, .62):
                    if rnd(seed, i, j, s) < .7:
                        M.box('room', F, u + s - .17, u + s + .17, z0, z0 + (1.22 if rnd(seed, i, j, s, 'p') < .45 else .88), w - q - .2, w - q + .15, tint(pick(CLOTH, rnd(seed, i, j, s, 'c')), .8), aux=aux)
        M.box('room', F, u0 + .3, u1 - .3, z0 + .9, z1 - .8, b + .02, b + .35, tint('#6a4630', .8), aux=aux)
        for i in range(int(wd / .28)):
            for q in range(3):
                if rnd(seed, i, q, 'b') < .8:
                    M.box('room', F, u0 + .4 + i * .28, u0 + .56 + i * .28, z0 + 1.2 + q * .45, z0 + 1.5 + q * .45, b + .36, b + .42, tint(pick(['#d8a24a', '#7a9a5a', '#c9d2cf', '#a8412f'], rnd(seed, i, q)), 1.4), aux=aux)
        return
    if True:
        u = u0 + wd * (.25 + .5 * rnd(seed, 'u'))
        if rnd(seed, 'kind') < .6:
            M.ball('glow', P(u, z1 - .5, w - D * .45), .15, (1., .76, .46), 8, 5, (no, 24. * on, 0))
        else:
            M.tube('glow', P(u, z0 + 1.25, b + .5), P(u, z0 + 1.55, b + .5), .24, .15, (1., .7, .38), 10, True, (no, 14. * on, 0))
    s = rnd(seed, 'side')
    M.box('room', F, u0 + .05 + s * .8, min(u1 - .05, u0 + .05 + s * .8 + 1.7), z0, z0 + .78, b + .2, b + 1.05, tint(pick(CLOTH, rnd(seed, 'sofa'))), aux=aux)
    if rnd(seed, 'pic') < .7:
        c = u0 + wd * (.35 + .4 * rnd(seed, 'pu'))
        M.box('room', F, c - .4, c + .4, z0 + 1.35, z0 + 1.95, b + .01, b + .04, tint(pick(CLOTH + ['#e5dccb'], rnd(seed, 'pc')), 1.2), aux=aux)
    if rnd(seed, 'plant') < .3:
        M.ball('room', P(u1 - .5, z0 + 1.1, w - .7), (.28, .28, .42), tint('#4a6b3a'), 8, 5, aux)


def window(M, F, u0, u1, z0, z1, w=-.26, frame='#1f2322', lights=2, sash=.52, seed='', rm=None, lod=0, shop=False, bars=.045, always=None, bright=1.):
    """Frame, panes that each lean a hair differently, blinds, and a room."""
    q = .06
    if lod:
        on = (rnd(seed, 'on') < (.2 if lod > 1 else .36) if always is None else always)
        M.quad('glassfar', F.at(u0, z0, w), F.at(u1, z0, w), F.at(u1, z1, w), F.at(u0, z1, w), pick(WARM, rnd(seed, 'w')), None, (rnd(seed), (.12 + .75 * rnd(seed, 'k') ** 2) * (1 if on else -1), 0))
        if rnd(seed, 'bl') < .45:
            h = (z1 - z0) * (.2 + .5 * rnd(seed, 'bh'))
            M.quad('paint', F.at(u0, z1 - h, w + .01), F.at(u1, z1 - h, w + .01), F.at(u1, z1, w + .01), F.at(u0, z1, w + .01), '#a8a290')
        if lod < 2:
            m = (u0 + u1) / 2
            M.box('iron', F, m - .03, m + .03, z0, z1, w, w + .05, frame, 'bdt')
            M.box('iron', F, u0, u1, z0 + (z1 - z0) * sash - .03, z0 + (z1 - z0) * sash + .03, w, w + .05, frame, 'bs')
        return
    for a, b, c, d in ((u0, u1, z1 - q, z1), (u0, u1, z0, z0 + q)):
        M.box('iron', F, a, b, c, d, w - .02, w + .08, frame, 'bs')
    n = lights
    for i in range(n + 1):
        x = u0 + (u1 - u0) * i / n
        M.box('iron', F, max(u0, x - bars), min(u1, x + bars), z0, z1, w - .02, w + .07, frame, 'btd')
    zm = z0 + (z1 - z0) * sash if sash else z1
    if sash:
        M.box('iron', F, u0, u1, zm - .035, zm + .035, w - .02, w + .075, frame, 'bs')
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        for j, (c, d) in enumerate(((z0, zm), (zm, z1))):
            if d - c < .05:
                continue
            t = [(rnd(seed, i, j, e) - .5) * .011 * max(1., b - a) for e in 'xyz']
            M.quad('glass', F.at(a, c, w + t[0]), F.at(b, c, w - t[0]), F.at(b, d, w - t[0] + t[1]), F.at(a, d, w + t[0] + t[1]), (1, 1, 1))
    r = rnd(seed, 'blind'); no = (number(M, F, (u0 + u1) / 2, (z0 + z1) / 2, w, seed, shop), 0., 0.)
    if not shop and r < .5:
        for i in range(n):
            a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
            h = (z1 - z0) * (.12 + .62 * rnd(seed, 'bh', i if rnd(seed, 'same') < .3 else 0))
            M.quad('cloth', F.at(a, z1 - h, w - .1), F.at(b, z1 - h, w - .1), F.at(b, z1, w - .1), F.at(a, z1, w - .1), pick(['#d9d2c0', '#cfc6b2', '#e2ddd0', '#b8ad98'], rnd(seed, 'bc')), None, no)
    elif not shop and r < .72:
        c = pick(['#b9a98a', '#8d9aa0', '#a8604a', '#d8d0c0'], rnd(seed, 'cc')); g = (u1 - u0) * (.12 + .14 * rnd(seed, 'cw'))
        for a, b in ((u0, u0 + g), (u1 - g, u1)):
            M.quad('cloth', F.at(a, z0, w - .14), F.at(b, z0, w - .14), F.at(b, z1, w - .14), F.at(a, z1, w - .14), c, None, no)
    ru0, ru1, rz0, rz1 = rm or (u0 - .3, u1 + .3, z0 - .8, z1 + .35)
    room(M, F, ru0, ru1, rz0, rz1, w - .16, seed, shop, always)


def arch(M, mat, F, u0, u1, z0, z1, r0, r1, sp, w, col, deep=.45, flat=1., K=14):
    """Wall with a round-headed opening cut in it, and the thickness of the opening."""
    P, c, r = F.at, (r0 + r1) / 2, (r1 - r0) / 2
    q = lambda a, b, d, e: M.quad(mat, P(a[0], a[1], w), P(b[0], b[1], w), P(d[0], d[1], w), P(e[0], e[1], w), col, (a, b, d, e))
    q((u0, z0), (r0, z0), (r0, z1), (u0, z1)); q((r1, z0), (u1, z0), (u1, z1), (r1, z1))
    e = lambda i: (c - math.cos(math.pi * i / K) * r, sp + math.sin(math.pi * i / K) * r * flat)
    for i in range(K):
        a, b = e(i), e(i + 1)
        q(a, b, (b[0], z1), (a[0], z1))
        M.quad(mat, P(a[0], a[1], w - deep), P(b[0], b[1], w - deep), P(b[0], b[1], w), P(a[0], a[1], w), shade(col, .9), ((a[0], 0), (b[0], 0), (b[0], deep), (a[0], deep)))
    for x, s in ((r0, 1), (r1, -1)):
        v = [P(x, z0, w), P(x, z0, w - deep), P(x, sp, w - deep), P(x, sp, w)]
        M.quad(mat, *(v if s > 0 else v[::-1]), shade(col, .95), ((0, z0), (deep, z0), (deep, sp), (0, sp)))


def moulding(M, mat, F, l, z, h, out, col, teeth=.75, wrap=0.):
    """A cornice: bed, dentils or brackets, crown."""
    c = lin(col)
    M.box(mat, F, -.05, l + .05, z, z + h * .18, 0, out * .25, c, 'b')
    M.box(mat, F, 0, l, z + h * .18, z + h * .62, 0, out * .16, shade(c, .97), 'b')
    M.box(mat, F, -out * wrap * .7, l + out * wrap * .7, z + h * .62, z + h * .8, 0, out * .82, c, 'b')
    M.box(mat, F, -out * wrap * .85, l + out * wrap * .85, z + h * .8, z + h * .9, 0, out * .92, shade(c, 1.03), 'b')
    M.box(mat, F, -out * wrap, l + out * wrap, z + h * .9, z + h, 0, out, shade(c, 1.05), 'b')
    n = max(1, round(l / teeth))
    for i in range(n):
        x = (i + .5) * l / n
        M.box(mat, F, x - teeth * .17, x + teeth * .17, z + h * .22, z + h * .62, 0, out * .6, c, 'b')


def shopfront(M, F, l, base, s, seed, lod=0):
    n = max(1, round(l / s.get('shop', 5))); bw = l / n
    mat, stone, dark = s.get('bmat', 'stone'), s.get('stone', '#b9a98c'), s.get('front', '#1b1c1c')
    for i in range(n):
        a, b, sd = i * bw, (i + 1) * bw, f'{seed}-g{i}'
        M.box(mat, F, a, a + .4, 0, base, -.5, .14, stone, 'bd'); M.box(mat, F, b - .4, b, 0, base, -.5, .14, stone, 'bd')
        M.box('iron', F, a + .4, b - .4, base - 1.15, base, -.5, .05, dark, 'bs'); M.box('iron', F, a + .4, b - .4, 0, .42, -.5, -.02, dark, 'bs')
        window(M, F, a + .4, b - .4, .42, base - 1.15, -.24, '#151718', 3, .76, sd, (a, b, 0, base - .5), 1 if lod else 0, True)
        if s.get('awn') and rnd(sd, 'aw') < .75:
            awning(M, F, a + .45, b - .45, base - 1.95, base - 1.1, 1.5, s['awn'])
        if not lod:
            x, y, z = F.at(a + bw / 2, 2.5, .5); SPILL.append((x, y, z, F.n[0], F.n[1], bw * .7, 1.))


def awning(M, F, u0, u1, z0, z1, out, col, stripe=None):
    P, n = F.at, max(2, int((u1 - u0) / .32)) if stripe else 1
    for i in range(n):
        a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n
        c = stripe if stripe and i % 2 else col
        M.quad('cloth', P(a, z0, out), P(b, z0, out), P(b, z1, .06), P(a, z1, .06), c)
        M.quad('cloth', P(a, z0 - .26, out), P(b, z0 - .26, out), P(b, z0, out), P(a, z0, out), c)
    for u in (u0, u1):
        M.add('cloth', [P(u, z0, .06), P(u, z0, out), P(u, z1, .06)], [(0, 1, 2)], shade(col, .85))


def facade(M, F, l, H, s, seed, lod=0):
    """A whole front from a short description."""
    n = max(1, round(l / s.get('bay', 4))); bw, pw, pr = l / n, s.get('pier', 1.), s.get('proj', .16)
    base, crown = s.get('base', 5.), s.get('crown', 1.6); top = H - crown
    if top - base < 2.4:                                # a one-storey shop
        c = lin(s['c']); shopfront(M, F, l, base - .35, s, seed, lod); M.box(s.get('mat', 'brick'), F, 0, l, base - .35, top + .02, -.45, .1, c, 'b')
        moulding(M, s.get('trim', 'stone'), F, l, top, crown, s.get('over', .4), s.get('stone', '#b9a98c')); return
    fl = max(1, round((top - base) / s.get('floor', 3.7))); fh = (top - base) / fl
    mat, col, sp, stone, tr = s.get('mat', 'brick'), lin(s['c']), lin(s.get('sp', s['c'])), lin(s.get('stone', '#b9a98c')), s.get('trim', 'stone')
    for i in range(n + 1):
        x = i * bw; M.box(mat, F, x - pw / 2 if i else 0, x + pw / 2 if i < n else l, base, H - .15, -.45, pr, col, 'bd')
    for k in range(fl):
        z, last = base + k * fh, k == fl - 1; sill, head = s.get('sill', .85), s.get('head', .5)
        if last and s.get('attic'):
            sill, head = fh * .42, fh * .18
        ar = s.get('arched') and k == fl - 1 - s.get('attic', 0)
        for i in range(n):
            a, b = i * bw + pw / 2, (i + 1) * bw - pw / 2; w0, w1 = z + sill, z + fh - head
            if b - a < .3:
                continue
            M.box(mat, F, a, b, z - (head if k else 0), w0, -.45, 0, sp, 'bs')
            if last:
                M.box(mat, F, a, b, w1, top + .1, -.45, 0, sp, 'bs')
            M.box(tr, F, a - .06, b + .06, w0 - .14, w0, -.3, .1, stone, 'b')
            if s.get('lintel'):
                M.box(tr, F, a - .1, b + .1, w1, w1 + .24, -.3, .05, stone, 'b')
            g = [(a, b)]
            if s.get('pair') and b - a > 2.:
                m, h = (a + b) / 2, s['pair'] / 2; g = [(a, m - h), (m + h, b)]; M.box(mat, F, m - h, m + h, w0, w1, -.45, 0, sp, 'btd')
            for j, (c, d) in enumerate(g):
                sd = f'{seed}-{k}-{i}-{j}'
                if ar:
                    arch(M, mat, F, c, d, w0, w1 + .02, c + .02, d - .02, w1 - (d - c) / 2 * s['arched'], 0, sp, .26, s['arched'])
                window(M, F, c, d, w0, w1, -.26, s.get('frame', '#23272a'), s.get('lights', 2), s.get('sash', .52), sd, (c - .3, d + .3, z, z + fh - .3), lod)
    for q in s.get('belt', ()):
        z = base + fh * q; M.box(tr, F, 0, l, z - .2, z + .16, 0, pr + .14, stone, 'b')
    M.box(tr, F, 0, l, base - .35, base + .05, 0, pr + .16, stone, 'b')
    if s.get('plainbase'):
        M.box(mat, F, 0, l, 0, base - .3, -.45, 0, sp, 'bd')
    elif s.get('arches'):
        arcade(M, F, l, base - .35, s, seed)
    else:
        shopfront(M, F, l, base - .35, s, seed, lod)
    if crown:
        M.box(mat, F, 0, l, top, H, -.45, 0, sp, 'bds')
        moulding(M, tr, F, l, top, crown, s.get('over', .7), s.get('cor', s.get('stone', '#b9a98c')), s.get('teeth', .75))


def arcade(M, F, l, base, s, seed):
    n = max(1, round(l / s.get('shop', 5))); bw = l / n; stone = lin(s.get('stone', '#b9a98c'))
    for i in range(n):
        a, b, r = i * bw, (i + 1) * bw, (bw - 1.5) / 2
        arch(M, 'stone', F, a, b, 0, base, a + .75, b - .75, base - .8 - r, .18, stone, .55)
        window(M, F, a + .7, b - .7, .4, base - .6, -.34, '#151718', 4, .5, f'{seed}-a{i}', (a, b, 0, base - .3), 0, True)
        M.box('iron', F, a + .7, b - .7, 0, .42, -.4, -.12, '#191b1b', 'b')
        x, y, z = F.at((a + b) / 2, 3., .6); SPILL.append((x, y, z, F.n[0], F.n[1], bw * .7, 1.1))


def blank(M, F, l, H, col, seed, some=0., mat='brick', z0=0., lod=1, u0=0.):
    M.quad(mat, F.at(u0, z0), F.at(l, z0), F.at(l, H), F.at(u0, H), col, ((u0, z0), (l, z0), (l, H), (u0, H)))
    if some:
        z = max(5.5, z0 + 1)
        while z < H - 3:
            u = u0 + 1.8
            while u < l - 2:
                if rnd(seed, round(z, 1), round(u, 1)) < some:
                    small_window(M, F, u, z, 1.1, 1.85, f'{seed}{z:.0f}{u:.0f}', lod)
                u += 3.1
            z += 3.6


def small_window(M, F, u, z, w, h, seed, lod=1, frame='#2c2a27', sill='#a3957c'):
    """A sash window set in a plain wall: dark reveal, sill, lintel."""
    M.box('matte', F, u - .02, u + w + .02, z - .02, z + h + .02, 0, .012, '#1a1714', 'bds')
    window(M, F, u, u + w, z, z + h, .03, frame, 2 if w > .9 else 1, .5, seed, None, max(1, lod))
    M.box('stone', F, u - .12, u + w + .12, z - .14, z, 0, .13, sill, 'b'); M.box('stone', F, u - .1, u + w + .1, z + h, z + h + .18, 0, .06, sill, 'b')


# ---------------------------------------------------------------- roofs
def roof(M, pts, H, col, seed, busy=1., wallc='#8a7a68', coping='#a9a59a'):
    p = ccw(pts); M.poly('roof', p, H - .85, col)
    E = list(edges(p))
    for F, l, a, b in E:
        M.box('roof', F, 0, l, H - .85, H - .06, -.32, .0, shade(wallc, .9), 'df'); M.box('stone', F, -.04, l + .04, H - .06, H + .04, -.38, .06, coping, 'd')
    xs, ys = [q[0] for q in p], [q[1] for q in p]
    F0 = max(E, key=lambda e: e[1])[0]; an = math.atan2(F0.n[1], F0.n[0]); zz = H - .85
    n = round((max(xs) - min(xs)) * (max(ys) - min(ys)) / 60 * busy)
    for i in range(n):
        x, y = min(xs) + (max(xs) - min(xs)) * rnd(seed, 'x', i), min(ys) + (max(ys) - min(ys)) * rnd(seed, 'y', i)
        s = 3. if not i else .6 + rnd(seed, 's', i) * 1.2; k = rnd(seed, 'k', i)
        if not all(inside(p, x + a * s * 1.35, y + b * s * 1.35) for a in (-1, 1) for b in (-1, 1)):
            continue
        G = stand(x, y, an, zz); c = pick(['#a9acab', '#8f9492', '#b9b6ad', '#7f8583'], rnd(seed, 'c', i))
        if not i:                                       # stair and lift house
            M.box('brick', G, -2.3, 2.3, 0, 3.1, -1.7, 1.7, shade(wallc, .95), 'd'); M.box('roof', G, -2.5, 2.5, 3.1, 3.3, -1.9, 1.9, '#77736b'); M.box('iron', G, -.5, .5, 0, 2.1, 1.7, 1.74, '#3c4140', 'b')
        elif k < .42:                                   # air handler: legs, louvres, fan
            M.box('roof', G, -s * 1.1, s * 1.1, .12, .3, -s * .8, s * .8, '#55524c'); M.box('iron', G, -s, s, .3, .5 + s, -s * .7, s * .7, c, 'd')
            for q in range(int(s * 6)):
                M.box('iron', G, -s * .9, s * .9, .42 + q * .14, .47 + q * .14, s * .7, s * .7 + .03, shade(c, .5), 'b')
            M.tube('iron', G.at(0, .5 + s), G.at(0, .62 + s), s * .46, s * .46, '#2d3031', 14)
        elif k < .7:
            M.tube('iron', G.at(0, 0), G.at(0, .5 + s * .5), .13, .13, '#6d6f6f', 8); M.tube('iron', G.at(0, .5 + s * .5), G.at(0, .6 + s * .5), .24, .1, '#7d7f7f', 8)
        elif k < .86:                                   # a run of duct
            M.box('iron', G, -s * 1.9, s * 1.9, .3, .85, -.28, .28, c)
        else:                                           # skylight
            M.box('roof', G, -.8, .8, 0, .35, -.6, .6, '#8f8b82', 'd'); M.box('carglass', G, -.72, .72, .35, .4, -.52, .52, (0, 0, 0), 'd')
    if busy > .8:                                       # pipes and walking pads
        for i in range(3):
            x, y = min(xs) + (max(xs) - min(xs)) * (.2 + .6 * rnd(seed, 'px', i)), min(ys) + (max(ys) - min(ys)) * (.2 + .6 * rnd(seed, 'py', i)); G = stand(x, y, an + (i % 2) * math.pi / 2, zz); L = 3 + 5 * rnd(seed, 'pl', i)
            if inside(p, *G.at(L, 0)[:2]) and inside(p, *G.at(-L, 0)[:2]):
                M.tube('iron', G.at(-L, .16), G.at(L, .16), .05, .05, '#8a8478', 6)
                for q in range(int(L)):
                    M.box('matte', G, -L + q * 2, -L + q * 2 + .3, 0, .13, -.12, .12, '#6d5a42', 'd')


def fire_escape(M, F, u, z0, z1, fh=3.6, w=2.8):
    c, z, k = '#1c1b1a', z0, 0
    while z < z1:
        M.box('iron', F, u, u + w, z, z + .05, .05, 1.15, c)
        for q in range(8):
            M.tube('iron', F.at(u + w * q / 7, z, 1.13), F.at(u + w * q / 7, z + 1., 1.13), .014, .014, c, 4, False)
        for h in (.5, 1.):
            M.tube('iron', F.at(u, z + h, 1.13), F.at(u + w, z + h, 1.13), .02, .02, c, 4, False)
        if z + fh < z1 + 1:
            a, b = (u + .3, u + w - .3) if k % 2 else (u + w - .3, u + .3)
            for o in (.35, .85):
                M.tube('iron', F.at(a, z, o), F.at(b, z + fh, o), .03, .03, c, 4, False)
            for q in range(1, 13):
                t = q / 13; M.box('iron', F, a + (b - a) * t - .1, a + (b - a) * t + .1, z + fh * t, z + fh * t + .02, .35, .85, c)
        z += fh; k += 1


# ---------------------------------------------------------------- the ones that matter most
FONT = {'F': [(0, 0, 0, 6), (0, 6, 4, 6), (0, 3.2, 3, 3.2)], 'A': [(0, 0, 2, 6), (2, 6, 4, 0), (.8, 2.2, 3.2, 2.2)], 'R': [(0, 0, 0, 6), (0, 6, 3.2, 5.6), (3.2, 5.6, 3.2, 3.6), (3.2, 3.6, 0, 3.1), (1.6, 3.1, 4, 0)], 'W': [(0, 6, 1, 0), (1, 0, 2, 4), (2, 4, 3, 0), (3, 0, 4, 6)], 'E': [(0, 0, 0, 6), (0, 6, 4, 6), (0, 3.1, 3, 3.1), (0, 0, 4, 0)], 'L': [(0, 0, 0, 6), (0, 0, 4, 0)], 'N': [(0, 0, 0, 6), (0, 6, 4, 0), (4, 0, 4, 6)], 'T': [(0, 6, 4, 6), (2, 0, 2, 6)]}


def letters(M, F, word, u, z, size, w, col, glow=(0, 0, 0), up=False, thick=.09):
    """Raised letters; up = the word reads upward along the wall."""
    k = size / 6
    for i, c in enumerate(word):
        for a, b, d, e in FONT.get(c, ()):
            q = (lambda x, y: F.at(u - y * k, z + (i * 5.6 + x) * k, w)) if up else (lambda x, y: F.at(u + (i * 5.6 + x) * k, z + y * k, w))
            M.tube('glow', q(a, b), q(d, e), thick * size, thick * size, col, 5, True, glow)


def farwell(M, b):
    M.obj = 'buildings/Farwell'
    E = {}
    for F, l, a, c in edges(b['pts']):
        E['e' if F.n[0] > .9 else 'w' if F.n[0] < -.9 else 'n' if F.n[1] > 0 else 's'] = (F, l)
    F, l = E['e']; H, n = 33.3, 7; bw, pw = l / n, 1.35
    brick, iron, cream, stone = lin('#a96f40'), lin('#26382f'), lin('#ddcfae'), lin('#bfae92')
    for i in range(n + 1):
        x = i * bw; u0, u1 = x - pw / 2 if i else 0, x + pw / 2 if i < n else l
        M.box('brick', F, u0, u1, 9.8, 29.4, -.6, .3, mixc(brick, '#b07c4c', rnd('fp', i)), 'bd'); M.box('brick', F, u0 + .28, u1 - .28, 10.2, 25.9, .3, .37, mixc(brick, '#8f5c34', .5), 'b')
    fl = (9.8, 13.1, 16.35, 19.6, 22.85)
    for k, z in enumerate(fl):
        for i in range(n):
            a, c = i * bw + pw / 2, (i + 1) * bw - pw / 2; w = c - a
            M.box('iron', F, a, c, z - .15, z + .95, -.6, -.02, iron, 'bs')
            for j in range(4):                          # cast panels: a frame with a wreath in it
                x = a + w * (j + .5) / 4
                M.box('iron', F, x - .4, x + .4, z + .12, z + .72, -.02, .03, shade(iron, 1.35), 'b'); M.box('iron', F, x - .31, x + .31, z + .2, z + .64, .03, .05, shade(iron, .8), 'b'); M.ball('iron', F.at(x, z + .42, .05), (.13, .13, .13), shade(iron, 1.7), 8, 5)
            M.box('iron', F, a, c, z + .84, z + 1., -.3, .1, shade(iron, 1.5), 'b')
            cu = [a, a + w * .2, a + w * .5, a + w * .8, c]
            sd = f'farwell-{k}-{i}'
            for j in range(4):
                window(M, F, cu[j], cu[j + 1], z + 1., z + 3.1, -.34, '#1b2925', 1, .46 if k % 2 else .66, sd, (a, c, z, z + 3.1), 0) if j == 0 else sash_only(M, F, cu[j], cu[j + 1], z + 1., z + 3.1, -.34, '#1b2925', .46 if k % 2 else .66, sd + str(j))
            for q in cu[1:4]:
                M.box('iron', F, q - .08, q + .08, z + 1, z + 3.1, -.34, -.14, iron, 'btd')
    for i in range(n):
        a, c = i * bw + pw / 2, (i + 1) * bw - pw / 2
        M.box('iron', F, a, c, 25.95, 27.3, -.6, 0, iron, 'bs'); window(M, F, a, c, 27.3, 29., -.34, '#1b2925', 4, .0, f'farwell-t-{i}', (a, c, 26.6, 29.3), 0); M.box('brick', F, a, c, 29., 29.5, -.6, .05, brick, 'bs')
    # belt, then the great cream cornice with its paired brackets
    for z0, z1, w, q in ((26.1, 26.5, .5, .98), (26.5, 26.72, .62, 1.05), (26.72, 27.1, .84, 1.06), (29.3, 29.7, .42, 1.), (29.7, 30.05, .55, 1.04), (30.05, 31.7, .62, .92)):
        M.box('paint', F, -.15 * (w > .5), l + .15 * (w > .5), z0, z1, -.05, w, shade(cream, q), 'b')
    for i in range(n * 2 + 1):
        x = min(l - .35, max(.35, i * bw / 2))
        for d in (-.24, .24):
            M.box('paint', F, x + d - .11, x + d + .11, 30.2, 30.9, .6, .95, shade(cream, 1.0), 'b'); M.box('paint', F, x + d - .12, x + d + .12, 30.9, 31.75, .6, 1.6, shade(cream, 1.02), 'b')
        if i < n * 2:                                   # frieze panels
            for q in range(3):
                y = x + bw / 2 * (q + 1) / 4 + .12; M.box('paint', F, y - .2, y + .2, 30.45, 31.35, .62, .68, shade(cream, .8), 'b')
    M.box('paint', F, -1.2, l + 1.2, 31.7, 32.15, -.2, 1.7, cream, 'b'); M.box('paint', F, -1.4, l + 1.4, 32.15, 32.75, -.2, 1.95, shade(cream, 1.05), 'b'); M.box('paint', F, -1.5, l + 1.5, 32.75, 33.3, -.2, 2.08, shade(cream, 1.08), 'b')
    for i in range(int(l / .55)):                       # the scalloped lip
        M.ball('paint', F.at((i + .5) * .55, 33.32, 1.95), (.16, .16, .16), shade(cream, 1.1), 6, 4)
    # base
    for z0, z1, w, q in ((7.9, 8.45, .52, 1.), (8.45, 9.3, .4, .9), (9.3, 9.8, .84, 1.08)):
        M.box('stone', F, -.2, l + .2, z0, z1, -.6, w, shade(stone, q), 'b')
    for i in range(44):
        x = (i + .5) * l / 44
        M.ball('stone', F.at(x, 8.88, .4), (.17, .17, .26), shade(stone, 1.12), 8, 5) if i % 2 else M.box('stone', F, x - .2, x + .2, 8.55, 9.2, .4, .47, shade(stone, 1.05), 'b')
    for i in (0, 3, 4, 7):
        x = min(l - .62, max(.62, i * bw))
        M.box('stone', F, x - .62, x + .62, 0, .9, -.6, .5, shade(stone, .85), 'b'); M.box('stone', F, x - .48, x + .48, .9, 7.2, -.6, .36, stone, 'b')
        for q in (-.3, 0, .3):
            M.box('stone', F, x + q - .05, x + q + .05, 1.1, 7., .36, .4, shade(stone, 1.05), 'b')
        M.box('stone', F, x - .6, x + .6, 7.1, 7.4, -.6, .5, shade(stone, 1.05), 'b'); M.box('stone', F, x - .72, x + .72, 7.4, 7.9, -.6, .6, shade(stone, 1.1), 'b')
    for i in range(n):
        a, c = i * bw + (.6 if i in (0, 3, 4) else .1), (i + 1) * bw - (.6 if i in (2, 3, 6) else .1)
        M.box('iron', F, a, c, 4.35, 5.05, -.6, -.05, iron, 'bs')
        for j in range(5):
            x = a + (c - a) * (j + .5) / 5; M.box('iron', F, x - .36, x + .36, 4.48, 4.92, -.05, .01, shade(iron, 1.4), 'b')
        window(M, F, a, c, 5.05, 7.9, -.3, '#1b2925', 5, .7, f'farwell-m-{i}', (a, c, 4.6, 8.2), 0)
        x, y, z = F.at((a + c) / 2, 2.6, .5); SPILL.append((x, y, z, F.n[0], F.n[1], 3.6, 1.))
        if i != 3:
            window(M, F, a, c, .4, 4.35, -.3, '#141b19', 3, .74, f'farwell-g-{i}', (i * bw, (i + 1) * bw, 0, 4.3), 0, True); M.box('iron', F, a, c, 0, .4, -.6, 0, iron, 'bs')
        else:                                           # the arched iron doorway
            m = (a + c) / 2; arch(M, 'iron', F, a, c, 0, 4.4, m - 1.35, m + 1.35, 2.7, 0, shade(iron, 1.3), .5)
            window(M, F, m - 1.4, m + 1.4, 0, 4.2, -.4, '#2a3a33', 4, .62, 'farwell-door', (a, c, 0, 4.3), 0, True)
            for q in range(13):
                t = math.pi * q / 12; M.ball('iron', F.at(m - math.cos(t) * 1.55, 2.7 + math.sin(t) * 1.55, .06), .1, shade(iron, 2.), 6, 4)
    # south side, as in the 2026 street photo: plain tan wall below, brick with rows of small windows above, set back at the rear
    F, l = E['s']; front = lambda u: l - u               # u runs west to east here
    blank(M, F, l, 15.2, '#c6a986', 'fws', 0, 'paint')
    for u, z in ((l - 21, 6.2), (l - 21, 10.4), (l - 12, 6.2), (l - 12, 10.4)):
        small_window(M, F, u, z, .8, 1.9, f'fws{u:.0f}{z}')
    M.box('stone', F, 0, l, 15., 15.3, -.1, .12, '#b59c7c', 'b')
    d = 15.
    blank(M, F, l, 31.7, '#9a683e', 'fwb', 0, 'brick', 15.3, 1, l - d)
    for r in range(5):
        for q in range(6):
            small_window(M, F, l - d + .8 + q * 2.02, 16.2 + r * 3.05, .95, 1.8, f'fwb{r}{q}', 0)
    M.box('paint', F, l - d, l + .1, 31., 31.7, 0, .35, '#d3c3a0', 'b'); M.box('paint', F, l - 2.6, l + 1.3, 31.7, 33.3, -.2, 1.2, cream, 'b')
    M.box('iron', F, l - 1.75, l - .45, 15.4, 28.6, 0, .1, '#3a3f42', 'b'); letters(M, F, 'FARWELL', l - .62, 17.2, .92, .13, '#e9e4d6', (0, 1.6, .15), True, .085)
    # rear: lower roof, back walls, the north wing
    p = ccw(b['pts']); x1 = max(q[0] for q in p); x0 = min(q[0] for q in p); y0 = min(q[1] for q in p); y1 = max(q[1] for q in p); xm = x1 - d; ym = y1 - 13
    roof(M, [(x0, y0), (xm, y0), (xm, ym), (x0, ym)], 15.6, '#6f6c66', 'fwlow', .9)
    for a, c, some in (((xm, y0), (xm, ym), .7), ((xm, ym), (x0, ym), .6)):
        G, gl = wall(c, a); blank(M, G, gl, 31.7, '#8d5f3c', f'fw{a}', some, 'brick', 15)
    F, l = E['w']; blank(M, F, l, 15.2, '#8d6a4c', 'fww', .5); F, l = E['n']; blank(M, F, l, 31.7, '#8d6a4c', 'fwn', 0)
    roof(M, [(xm, y0), (x1, y0), (x1, y1), (x0, y1), (x0, ym), (xm, ym)], 32.4, '#a39e93', 'fwtop', .9)


def sash_only(M, F, u0, u1, z0, z1, w, frame, sash, seed):
    """One more light of a window that already has its room."""
    for c, d in ((z0, z0 + .06), (z1 - .06, z1)):
        M.box('iron', F, u0, u1, c, d, w - .02, w + .08, frame, 'bs')
    zm = z0 + (z1 - z0) * sash; M.box('iron', F, u0, u1, zm - .035, zm + .035, w - .02, w + .075, frame, 'bs')
    t = (rnd(seed, 't') - .5) * .014
    for j, (c, d) in enumerate(((z0, zm), (zm, z1))):
        e = (rnd(seed, j) - .5) * .012; M.quad('glass', F.at(u0, c, w + t), F.at(u1, c, w - t), F.at(u1, d, w - t + e), F.at(u0, d, w + t + e), (1, 1, 1))
    if rnd(seed[:-1], 'blind') < .5:
        h = (z1 - z0) * (.12 + .62 * rnd(seed[:-1], 'bh', 0)); M.quad('cloth', F.at(u0, z1 - h, w - .1), F.at(u1, z1 - h, w - .1), F.at(u1, z1, w - .1), F.at(u0, z1, w - .1), '#d9d2c0', None, (float(NUMBER.get(seed[:-1], 0)), 0., 0.))


def albert(M, b):
    M.obj = 'buildings/The Albert'
    st, brick = lin('#dccfb4'), lin('#845237')
    for F, l, a, c in edges(b['pts']):
        if F.n[0] < -.5 and l > 30:                     # Griswold: tall arches, open gallery, tower behind
            n = 9; bw = l / n
            for i in range(n):
                a0, b0 = i * bw, (i + 1) * bw; r = 1.72; m = (a0 + b0) / 2
                arch(M, 'stone', F, a0, b0, 0, 8.7, m - r, m + r, 5.9, 0, st, .6)
                window(M, F, m - r, m + r, 4.35, 7.7, -.42, '#121414', 3, .5, f'alb-a{i}', (a0, b0, 4.1, 8.3), 0, False, .05)
                M.box('iron', F, m - r, m + r, 3.35, 4.35, -.5, -.18, '#101112', 'bs')
                window(M, F, m - r, m + r, .35, 3.35, -.42, '#121414', 3, .0, f'alb-g{i}', (a0, b0, 0, 4.), 0, True); M.box('stone', F, m - r, m + r, 0, .35, -.5, -.1, '#5b5650', 'bs')
                M.box('stone', F, m - .32, m + .32, 7.45, 8.35, 0, .3, shade(st, 1.05), 'b'); M.ball('stone', F.at(m, 7.95, .3), (.26, .26, .34), shade(st, .98), 8, 6)
                x, y, z = F.at(m, 2.4, .5); SPILL.append((x, y, z, F.n[0], F.n[1], 3.2, 1.25))
                for q in (a0, b0):                      # striped piers of the gallery
                    for k in range(6):
                        M.box('stone' if k % 2 else 'brick', F, max(0, q - .62), min(l, q + .62), 9.15 + k * .42, 9.15 + (k + 1) * .42, -.6, .02 + .04 * (k % 2), st if k % 2 else '#a5744f', 'bd')
                window(M, F, a0 + .62, b0 - .62, 9.15, 11.67, -.5, '#191a1a', 3, .0, f'alb-b{i}', (a0, b0, 8.8, 12.), 0)
                if i < 6 and i % 3 != 2:
                    M.box('iron', F, a0 + .62, b0 - .62, 9.15, 10., -.15, -.1, '#1a1b1b', 'b')
            M.box('stone', F, -.1, l + .1, 8.7, 9.15, -.6, .3, st, 'b'); M.box('stone', F, -.1, l + .1, 11.67, 12.2, -.6, .22, st, 'b')
            for k in range(7):
                M.box('brick' if k % 2 else 'stone', F, 0, l, 12.2 + k * .2, 12.4 + k * .2, -.4, .05, '#96623f' if k % 2 else st, 'd' if k else '')
            M.box('stone', F, -.1, l + .1, 13.6, 13.85, -.5, .16, st)
            letters(M, F, 'LANTERNA', 2.5 * bw - 1.5, 3.62, .42, -.12, '#f4efe2', (0, 5., .3), False, .08)
            t, nn = F.t, F.n; o = lambda u, w: (F.o[0] + t[0] * u + nn[0] * w, F.o[1] + t[1] * u + nn[1] * w)
            outline = [o(0, -1.9), o(17, -1.9), o(17, -10), o(30.3, -10), o(30.3, -1.9), o(l, -1.9)]
            for q, (p0, p1) in enumerate(zip(outline, outline[1:])):
                G, gl = wall(p0, p1); tower(M, G, gl, 13., 50., brick, f'albt{q}', 0 if q in (0, 2, 4) else 1)
            M.poly('roof', [o(0, 0), o(l, 0), o(l, -1.9), o(0, -1.9)], 12.9, '#6a665f'); M.poly('roof', [o(17, -1.9), o(30.3, -1.9), o(30.3, -10), o(17, -10)], 12.9, '#6a665f')
            back = [q for q in ccw(b['pts'])]
            rear = [o(l, -28.6), o(0, -28.6)]
            roof(M, outline + rear, 50.6, '#7d7a73', 'albr', .7, '#7d4b32', '#cfc4ae')
        else:
            tower(M, F, l, 0., 50., brick, f'alb{a}', 1)


def tower(M, F, l, z0, H, brick, seed, lod):
    """The Albert's shaft: thick and thin brick ribs, striped crown, notched parapet."""
    n = max(1, round(l / 2.9)); bw = l / n; fh = 3.3; top = H - 4.6; st = lin('#c9bb9d'); fl = max(1, round((top - z0) / fh)); fh = (top - z0) / fl
    for i in range(n + 1):
        big = i % 2 == 0; h, pr = (.62, .34) if big else (.36, .16); x = i * bw
        M.box('brick', F, max(0, x - h), min(l, x + h), z0, H + (.9 if big else .3), -.4, pr, mixc(brick, '#8f5a3c', rnd(seed, i) * .6), 'bd')
        M.box('stone', F, max(0, x - h - .03), min(l, x + h + .03), H + (.9 if big else .3), H + (1.1 if big else .45), -.42, pr + .04, st, 'd')
    for i in range(n):
        a, b = i * bw + (.62 if i % 2 == 0 else .36), (i + 1) * bw - (.36 if i % 2 == 0 else .62)
        for k in range(fl):
            z = z0 + k * fh; M.box('brick', F, a, b, z - (.55 if k else 0), z + .85, -.4, 0, shade(brick, .9), 'bs'); M.box('stone', F, a, b, z + .75, z + .87, -.2, .08, '#a8937a', 'b')
            window(M, F, a, b, z + .85, z + fh - .55, -.22, '#3b2f28', 2, .5, f'{seed}{k}-{i}', (a - .3, b + .3, z, z + fh - .3), lod)
        z = top; M.box('brick', F, a, b, z - .55, z + .7, -.4, 0, shade(brick, .92), 'bs')
        arch(M, 'brick', F, a, b, z + .7, z + 3.1, a + .08, b - .08, z + 3. - (b - a) / 2, 0, shade(brick, .95), .22)
        window(M, F, a, b, z + .7, z + 3., -.22, '#3b2f28', 2, .5, f'{seed}t-{i}', (a - .3, b + .3, z, z + 3.2), lod)
        M.box('brick', F, a, b, z + 3.1, H + .2, -.4, 0, shade(brick, .95), 'bs')
    for k in range(5):
        M.box('stone', F, 0, l, top + 3.15 + k * .4, top + 3.33 + k * .4, -.1, .1 + .27 * (k == 0), st, 'b')


def malcomson(M, b):
    """White, dark windows, a row of low arches under small attic windows (2026 street photo)."""
    M.obj = 'buildings/Malcomson'
    for F, l, a, c in edges(b['pts']):
        if F.n[0] > .8:
            facade(M, F, l, 24.5, dict(mat='paint', trim='paint', c='#e6e1d5', sp='#e0dacd', stone='#ece7dc', bay=max(3.6, l / max(1, round(l / 5.2))), pier=.95, proj=.12, base=4.9, floor=3.55, pair=.28, sill=.8, head=.55, arched=.42, attic=1, frame='#16191a', lights=2, sash=.6, crown=1.2, over=.55, shop=5.2, front='#17191a', bmat='paint', belt=(3.95,), teeth=1.3), 'malc')
        else:
            blank(M, F, l, 24.5, '#d8d0c0' if F.n[1] > 0 else '#a08a72', 'malc' + str(a), .55 if F.n[1] > 0 else 0, 'paint' if F.n[1] > 0 else 'brick')
    roof(M, b['pts'], 24.5, '#99958b', 'malcr', 1.1, '#d8d0c0', '#dcd6ca')


SPEC = {
    107363690: dict(c='#8a2f22', sp='#7e2a1e', stone='#cdb999', bay=3.9, pier=1.05, base=5.4, floor=3.9, frame='#24332f', lights=2, cor='#7c2c20', shop=6, front='#22302b', attic=1, crown=1.5, over=.7, lintel=0),
    469123914: dict(c='#8d7a63', sp='#7f6c56', stone='#b7a98e', bay=3.2, pier=.7, base=4.7, floor=3.5, lights=2, lintel=1, crown=1.3, over=.6),
    469123922: dict(mat='stone', c='#c9bfac', stone='#d2c8b5', bay=5, base=5.1, crown=1.1, floor=1.3, sill=.2, head=.2, over=.45, awn='#7d2a24', shop=4.7),
    68997035: dict(c='#a98a60', sp='#9d7e56', stone='#cdbd9c', bay=3.7, pier=1.05, base=8.6, floor=3.45, pair=.34, arches=1, belt=(1, 8, 9.98), over=1.35, crown=2.5, lintel=1, lights=1, frame='#2a2a28', arched=1., attic=1, shop=5.2, teeth=1.05),
    903964555: dict(mat='paint', c='#9c6654', sp='#925d4c', stone='#8f8a80', bay=6, pier=.6, base=4.8, floor=4.1, sill=1.3, head=.6, lights=5, sash=.5, crown=.5, over=.15, frame='#6d7172', proj=.02),
    469123926: dict(mat='paint', c='#ddd6c6', sp='#d3ccbb', stone='#e2dccf', bay=4.2, pier=.8, base=5, floor=3.6, lights=3, awn='#a8231f', frame='#2b2e2f', sill=.6),
    114015470: dict(mat='paint', c='#cbc3b0', sp='#c2baa6', stone='#d3ccbb', bay=5, pier=1.1, base=5, floor=3.9, sill=.7, lights=4, frame='#33424c', crown=1.1, over=.35),
    114015736: dict(c='#a9835a', sp='#a07a52', stone='#b9a98c', bay=3.1, pier=1.5, base=5, floor=3.35, lights=1, crown=1., over=.4),
    908080402: dict(c='#a99a82', stone='#c2b69e', bay=3.4, pier=1., base=5), 114015737: dict(mat='stone', c='#b8ad98', bay=4.5, pier=1.8, base=6, floor=6, sill=1.2, crown=1.5),
    114015738: dict(c='#ad9474', sp='#a28968', stone='#c2b190', bay=3.3, pier=1.1, base=6, floor=3.2, over=.9, crown=2.),
    69349717: dict(c='#c2ae8c', sp='#a8967a', stone='#d2c4a6', bay=3., pier=1., proj=.3, base=7, floor=3.25, crown=3.4, over=.5, lights=1, belt=(1, 15)),
    107360369: dict(mat='paint', c='#b97a48', sp='#ad6f40', stone='#c7a886', bay=7, base=3.4, floor=3.2, sill=1.15, head=.25, pier=.5, crown=.6, lights=1, over=.15, proj=.05),
    309654236: dict(mat='paint', c='#c97a34', sp='#c97a34', stone='#d8cbb0', bay=4, base=4.2, floor=2, crown=.6),
    107360365: dict(c='#7a5a44', stone='#a99a80', bay=3.6, base=5)}
PAL = [('#8d6b4e', '#83634a'), ('#9a7a5a', '#8f6f50'), ('#8b4a35', '#7f4230'), ('#b59d7c', '#a58d6d'), ('#a08a6e', '#8f7a60'), ('#75503b', '#6b4836')]


def far_box(M, pts, H, col, seed, z0=0., roofc=None, bay=3.2, fh=3.55):
    for F, l, a, b in edges(pts):
        M.quad('farwall', F.at(0, z0), F.at(l, z0), F.at(l, H), F.at(0, H), col, ((0, z0), (l, z0), (l, H), (0, H)), (rnd(seed, a) * 50, l / max(1, round(l / bay)), fh))
        if l > 6:
            M.box('stone', F, 0, l, H - .5, H + .5, -.2, .35, shade(col, 1.05), 'b')
    M.poly('roof', pts, H, roofc or shade(col, .7))


def book_tower(M):
    M.obj = 'skyline/Book Tower'
    cx, cy, c, cu = -172., 55., lin('#cbbb9a'), lin('#5f9382')
    def ring(hw, hd, z0, z1, k=1., bay=2.45, fh=3.4, arched=False):
        p = [(cx - hw, cy - hd), (cx + hw, cy - hd), (cx + hw, cy + hd), (cx - hw, cy + hd)]
        for F, l, a, b in edges(p):
            n = round(l / bay); bw = l / n; fl = round((z1 - z0) / fh); h = (z1 - z0) / fl
            M.quad('stone', F.at(0, z0, -.5), F.at(l, z0, -.5), F.at(l, z1, -.5), F.at(0, z1, -.5), shade(c, .6 * k))
            for i in range(n + 1):
                x = i * bw; M.box('stone', F, max(0, x - .5), min(l, x + .5), z0, z1, -.5, .16 if i % 2 else .3, shade(c, k), 'b')
            for j in range(fl):
                M.box('stone', F, 0, l, z0 + j * h, z0 + j * h + 1.15, -.5, 0, shade(c, .93 * k), 'bs')
                for i in range(n):
                    window(M, F, i * bw + .5, (i + 1) * bw - .5, z0 + j * h + 1.15, z0 + (j + 1) * h, -.3, '#6b6350', 1, .5, f'bt{z0}{a}{j}{i}', None, 2)
        M.poly('roof', p, z1, '#8c8371')
    def ledge(hw, hd, z, h, out, col=None):
        F = stand(cx, cy, 0); M.box('stone', F, -hd - out, hd + out, z, z + h, -hw - out, hw + out, col or shade(c, 1.08))
    ring(10.5, 11., 0, 104); ledge(10.5, 11, 103.4, 1.1, .9); ring(10.4, 10.9, 104.5, 113, 1.02, 2.45, 4.2); ledge(10.5, 11, 113, 1.4, 1.5); ring(9.3, 9.8, 114.4, 127, 1.05, 2.6, 6.3); ledge(9.3, 9.8, 127, 1.5, 1.7); ring(8.4, 8.9, 128.5, 134, 1., 2.4, 5.5); ledge(8.4, 8.9, 134, .9, .9)
    F = stand(cx, cy, 0)
    for s in range(-4, 5):
        for q in (-1, 1):
            M.ball('stone', F.at(s * 2.4, 115.3, q * 11.2), (.4, .4, .8), shade(c, 1.1), 6, 5); M.ball('stone', F.at(q * 11.6, 115.3, s * 2.3), (.4, .4, .8), shade(c, 1.1), 6, 5)
    lo, hi = [(-9, -8.5), (9, -8.5), (9, 8.5), (-9, 8.5)], [(-4.6, -4.3), (4.6, -4.3), (4.6, 4.3), (-4.6, 4.3)]
    for i in range(4):
        j = (i + 1) % 4; M.quad('paint', (cx + lo[i][0], cy + lo[i][1], 134.9), (cx + lo[j][0], cy + lo[j][1], 134.9), (cx + hi[j][0], cy + hi[j][1], 145), (cx + hi[i][0], cy + hi[i][1], 145), cu)
    M.box('paint', F, -4.4, 4.4, 145, 146, -4.7, 4.7, shade(cu, 1.2))


def mural(M, F, l, H):
    """An invented mural on the wall over the car park: big soft shapes in violet, blue and gold."""
    M.box('paint', F, 1.2, l - 1.2, 5.2, H - 1.6, 0, .05, '#2f2c6b', 'b')
    cols = ['#5146a8', '#7b6bd0', '#3a6fc0', '#e2a83c', '#d9653f', '#8fb7e0', '#efe3c8']
    for i in range(26):
        u, z, r = 1.6 + (l - 3.2) * rnd('mu', i), 5.8 + (H - 8.2) * rnd('mz', i), .5 + 1.4 * rnd('mr', i)
        n, a0 = 14, rnd('ma', i) * 6.28; pts = [(min(l - 1.25, max(1.25, u + math.cos(q / n * 6.283) * r * (1 + .5 * rnd('ms', i)))), min(H - 1.65, max(5.25, z + math.sin(q / n * 6.283) * r))) for q in range(n)]
        M.add('paint', [F.at(p[0], p[1], .055 + i * .0012) for p in pts], [tuple(range(n))], pick(cols, rnd('mc', i)))


TOWERS = {  # the ones on the skyline: wall, trim, bay, floor, ribs
    'City Club Apartments CBD Detroit': ('#aeb2b2', '#e4e4df', 3.3, 3.1, .05), 'Book Building': ('#c9b998', '#d8caa9', 3.2, 3.7, .2), 'Leland Hotel': ('#a8714e', '#d2c2a0', 3.3, 3.5, .1), 'United Artists Theatre Building': ('#c4b28f', '#d3c3a0', 3., 3.7, .3), 'Kales Building': ('#dcd5c4', '#e6dfcf', 3.3, 3.9, .15),
    'Briggs Houze Apartments': ('#b9a27c', '#d5c6a4', 3.2, 3.6, .1), 'Grand Park Centre': ('#4a4d50', '#7f8486', 2.8, 3.6, .25), 'Fyfe Building': ('#cfc3a8', '#dcd1b6', 3., 3.7, .35), 'Huntington Tower': ('#5f7079', '#b9c2c4', 3., 4.1, .2), 'Park Avenue Building': ('#c9bb9c', '#d8cbae', 3.4, 3.7, .1), 'Palms Building': ('#cdbf9f', '#d8cbae', 3.6, 3.8, .1),
    'Fox Office Building': ('#c8a878', '#d8c49c', 3.4, 3.8, .2), 'Town Apartments': ('#a68a68', '#c4b290', 3.3, 3.3, .1), 'AT&T Detroit Bell central office': ('#bfb296', '#d0c4a8', 3., 4., .35), 'DTE Walker Cisler Building': ('#6d5f50', '#8a7a68', 3., 3.9, .3), 'Park Avenue Hotel': ('#a87a58', '#c9b592', 3.3, 3.4, .1), 'MGM Grand Detroit Hotel': ('#c9b28a', '#d9c69e', 3.4, 3.4, .15)}


def far_tower(M, b, H):
    c, tr, bay, fl, ribs = TOWERS.get(b['name']) or (pick(['#b3a182', '#a08064', '#c1b496'], rnd(b['id'], 'tc')), '#cbbfa4', 3.2, 3.6, .15)
    s = dict(c=c, sp=shade(c, .93), stone=tr, mat='brick' if c in ('#a8714e', '#a87a58', '#a08064') else 'paint', bay=bay, floor=fl, pier=bay * .4, proj=ribs, base=8., crown=1.8, over=.7, belt=(2,) if ribs < .3 else (), plainbase=1, teeth=1.6)
    for q, (F, l, a, e) in enumerate(edges(b['pts'])):
        if l < 2.5:
            M.box('paint', F, 0, l, 0, H, -.4, 0, c, 'bd'); continue
        facade(M, F, l, H, s, f"{b['id']}{q}", 2)
    M.poly('roof', b['pts'], H - .6, '#7d7970'); xs, ys = [p[0] for p in b['pts']], [p[1] for p in b['pts']]; cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    if inside(b['pts'], cx, cy):
        F = stand(cx, cy, 0, H - .6); w, d = (max(ys) - min(ys)) * .16, (max(xs) - min(xs)) * .16; M.box('paint', F, -w, w, 0, 5.5, -d, d, shade(c, .9), 'd'); M.box('roof', F, -w - .2, w + .2, 5.5, 5.8, -d - .2, d + .2, '#77736b')


def all_buildings(M, plan, far):
    solids = [b for b in plan['buildings'] if not b['part'] and len(b['pts']) > 2]
    by = {b['id']: b for b in solids}
    farwell(M, by[114011114]); albert(M, by[114016327]); malcomson(M, by[469123916]); book_tower(M)
    for b in solids:
        i, H = b['id'], height(b)
        if i in (114011114, 114016327, 469123916):
            continue
        M.obj = f"buildings/{b['name'] or i}"
        cx, cy = sum(p[0] for p in b['pts']) / len(b['pts']), sum(p[1] for p in b['pts']) / len(b['pts'])
        s = SPEC.get(i) or (lambda q: dict(c=q[0], sp=q[1], bay=3.4 + rnd(i, 'b'), pier=1., base=5))(pick(PAL, rnd(i, 'pal')))
        if i == 69349730:                               # the Stott stands behind the viewer: only its shape and colour matter
            for z0, z1, k in ((0, 84, 1), (84, 100, .86), (100, 114, .7), (114, 126, .52), (126, 133, .34)):
                far_box(M, [(cx + (p[0] - cx) * k, cy + (p[1] - cy) * k) for p in b['pts']], z1, '#9c694b', f'stott{z0}', z0)
            continue
        dist = math.hypot(cx + 10, cy - 15); known = i in SPEC
        if not known and dist > 95 or cy < -60 or cx > 70 and i != 68997035:
            far_box(M, b['pts'], H, s['c'], i, 0, None, s.get('bay', 3.4)); continue
        lod = 0 if i in (469123914, 469123922, 68997035, 107363690, 469123926) else 1
        for q, (F, l, a, c) in enumerate(edges(b['pts'])):
            mx, my = (a[0] + c[0]) / 2, (a[1] + c[1]) / 2; hit, hh, r = 99, 0, .6
            while r < 14:                               # does a neighbour stand against this wall?
                o = next((o for o in solids if o is not b and inside(o['pts'], mx + F.n[0] * r, my + F.n[1] * r)), None)
                if o:
                    hit, hh = r, height(o); break
                r += 1.2
            seed = f'{i}-{q}'
            if hit < 1.5 and hh >= H - .5:
                continue
            if i == 469123926 and F.n[1] < -.5 and l < 16 and F.n[0] > .2:
                blank(M, F, l, H, '#a8492f', seed, 0); mural(M, F, l, H); continue
            if 0 < hit < 11 and hh < H * .62 and l > 5:     # the wall shows above a lower neighbour
                facade(M, F, l, H, {**s, 'base': hh + 2., 'arches': 0, 'plainbase': 1}, seed, 1); continue
            if l < 3 or hit < 11:
                blank(M, F, l, H, shade(s.get('sp', s['c']), .92), seed, 0 if hit < 1.5 else .55)
            else:
                facade(M, F, l, H, s, seed, lod)
                if i == 469123926 and F.n[0] < 0:
                    fire_escape(M, F, l * .5, 5.4, H - 2)
            if i == 114015736 and F.n[0] > .8:
                fire_escape(M, F, 3., 5.4, H - 3); fire_escape(M, F, 11., 5.4, H - 3)
        roof(M, b['pts'], H, pick(['#8a8781', '#6b6a68', '#a09c93', '#76736e'], rnd(i, 'roof')), i, 1. if dist < 130 else .35, s['c'])
        if i == 69349717:                               # its stepped crown
            for k, z0, z1 in ((.8, 73, 79), (.58, 79, 84), (.34, 84, 88)):
                p = [(cx + (v[0] - cx) * k, cy + (v[1] - cy) * k) for v in b['pts']]
                for F, l, a, c in edges(p):
                    blank(M, F, l, z1, s['c'], f'k{z0}{a}', .8, 'brick', z0)
                    for v in range(int(l / 2.2) + 1):
                        M.box('stone', F, v * 2.2 - .3, v * 2.2 + .3, z0, z1 + 1.1, -.3, .25, s['stone'], 'd')
                M.poly('roof', p, z1, '#8a8274')
    M.obj = 'skyline/far'
    for b in far:
        if b['h'] < 1 or len(b['pts']) < 3 or b['name'] == 'Book Tower':
            continue
        cx, cy = sum(p[0] for p in b['pts']) / len(b['pts']), sum(p[1] for p in b['pts']) / len(b['pts'])
        if b['h'] >= 38 and math.hypot(cx, cy) < 640 and cy > -80 and cx < 20:
            far_tower(M, b, b['h']); continue
        if math.hypot(cx, cy) < 760:
            far_box(M, b['pts'], b['h'], pick(['#a08a6c', '#8f7058', '#b0a28c', '#845f4a', '#b9ab92', '#93958f'], rnd(b['id'], 'fc')), b['id'], 0, None, 2.8 + rnd(b['id'], 'fb') * 1.4, 3.3 + .6 * rnd(b['id'], 'fh'))


def outskirts(M, taken):
    """Low city out to the horizon, where the map data stops."""
    import numpy as np
    rng = np.random.default_rng(5); M.obj = 'skyline/outskirts'; pts = np.array(taken)
    for gx in range(-1700, 700, 46):
        for gy in range(-500, 1900, 58):
            x, y = gx + rng.random() * 14, gy + rng.random() * 16; d = math.hypot(x, y)
            if d < 330 or d > 1900 or rng.random() < .2 or gx % 184 < 40 and rng.random() < .5 or np.min(np.hypot(pts[:, 0] - x, pts[:, 1] - y)) < 46:
                continue
            w, l = 12 + 22 * rng.random(), 14 + 26 * rng.random(); h = 6 + 11 * rng.random() + (34 * rng.random() if rng.random() < .1 else 0); c, si = math.cos(.0), math.sin(.0)
            far_box(M, [(x, y), (x + w, y), (x + w, y + l), (x, y + l)], h, pick(['#8f6f58', '#a3927a', '#7c5a48', '#b3a894', '#8c8a84', '#9a5f48'], rng.random()), f'o{gx}{gy}', 0, pick(['#8a867d', '#6d6a64', '#a8a398'], rng.random()), 3.4, 3.7)
    greens = []
    for i in range(2600):
        a, r = rng.random() * 6.283, 300 + 1500 * rng.random() ** .8; x, y = math.cos(a) * r, math.sin(a) * r
        if -1700 < x < 500 and y > -400:
            s = 3 + 3.5 * rng.random(); M.ball('soil', (x, y, s * .9), (s, s, s * .95), shade(pick(['#4c6334', '#5b7239', '#3f5630'], rng.random()), .9), 7, 5)
