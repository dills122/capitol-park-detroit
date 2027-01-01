"""Everything that stands or moves in the square: lamps, cars, cafe tables, people."""
import math
import numpy as np
from kit import Mesh, area, ccw, inside, lin, pick, rnd, shade, stand, wall
from ground import GRIS, curbs

SIGNALS = []
SEATS, CROWD = [], [None]   # everyone sitting down, for the live painting; and the mesh people go into
LAMPS, SMALL = [], []       # street lamp heads, and little lights (x, y, z, strength)
SKIN = ['#c08a68', '#6b4530', '#e0b394', '#8a5a3e', '#4a2f22', '#d29a76']


def along(s, off=0.):
    """A spot s metres up Griswold from State Street, off metres to its left."""
    for a, b in zip(GRIS, GRIS[1:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        if s < l or b == GRIS[-1]:
            d = math.atan2(b[1] - a[1], b[0] - a[0]); return a[0] + (b[0] - a[0]) * s / l - math.sin(d) * off, a[1] + (b[1] - a[1]) * s / l + math.cos(d) * off, d
        s -= l


def lamp_tall(M, x, y, a, banner=None):
    """The dark crook-topped street lamp from the 2026 photo."""
    F, k = stand(x, y, a), '#1a2320'
    M.tube('iron', F.at(0, 0), F.at(0, .25), .26, .24, k, 12); M.tube('iron', F.at(0, .25), F.at(0, 1.1), .17, .12, k, 12); M.tube('iron', F.at(0, 1.1), F.at(0, 7.4), .085, .06, k, 10); M.ball('iron', F.at(0, 7.5), (.09, .09, .16), k, 8, 6)
    p = [(0, 7.), (.25, 7.55), (.7, 7.85), (1.1, 7.75), (1.3, 7.4)]
    for (w0, z0), (w1, z1) in zip(p, p[1:]):
        M.tube('iron', F.at(0, z0, w0), F.at(0, z1, w1), .035, .032, k, 6)
    M.tube('iron', F.at(0, 6.4, 0), F.at(0, 7.6, .5), .02, .02, k, 5)
    M.tube('iron', F.at(0, 7.42, 1.3), F.at(0, 7.1, 1.3), .07, .24, k, 12); M.tube('iron', F.at(0, 7.1, 1.3), F.at(0, 6.98, 1.3), .26, .27, k, 12)
    M.ball('glow', F.at(0, 6.92, 1.3), (.2, .2, .26), (1., .80, .55), 12, 8, (0, 30., .35)); LAMPS.append((*F.at(0, 6.55, 1.3), 1.))
    if banner:
        for w0, w1 in ((-.85, -.12), (.12, .85)):
            M.tube('iron', F.at(0, 5.6, 0), F.at(0, 5.6, w1 if w1 > 0 else w0), .02, .02, k, 5)
            M.box('cloth', F, -.012, .012, 4., 5.55, w0, w1, banner); M.box('cloth', F, -.014, .014, 4.35, 4.8, w0 + .12, w1 - .12, '#dfe9ea')


def lamp_globe(M, x, y):
    F, k = stand(x, y, 0), '#17201d'
    M.tube('iron', F.at(0, 0), F.at(0, .5), .17, .1, k, 10); M.tube('iron', F.at(0, .5), F.at(0, 3.5), .055, .045, k, 8); M.tube('iron', F.at(0, 3.5), F.at(0, 3.68), .07, .15, k, 10)
    M.ball('glow', F.at(0, 3.96), (.19, .19, .28), (1., .82, .58), 12, 8, (0, 26., .5)); M.tube('iron', F.at(0, 4.2), F.at(0, 4.36), .07, .02, k, 8); LAMPS.append((*F.at(0, 3.96), .55))


# ---------------------------------------------------------------- cars
def car(kind, col, on=False):
    """A car skinned over cross sections. +x is forward, on the ground at 0."""
    M = Mesh(); M.obj = 'car'
    L, W, belt, top, hood, tail, cab = {'sedan': (4.8, 1.84, .92, 1.44, .86, .98, (.62, 1.45, 2.75, 3.65)), 'suv': (4.7, 1.9, 1.05, 1.70, 1.03, 1.12, (.10, .5, 2.75, 3.5)), 'van': (5.1, 1.98, 1.06, 1.76, 1.05, 1.15, (.06, .42, 3.25, 4.2)), 'hatch': (4.2, 1.78, .94, 1.48, .9, 1., (.14, .62, 2.35, 3.2))}[kind]
    xs = sorted(set(np.round(np.concatenate([np.linspace(0, L, 30), cab]), 3))); c0, c1, c2, c3 = cab; cc = lin(col)
    sm = lambda t: t * t * (3 - 2 * t)
    lerp = lambda x, a, b: min(1, max(0, (x - a) / (b - a)))
    def section(x):
        e = min(x, L - x); round_ = 1 - .17 * (1 - min(1, e / .75)) ** 2.4; w = W / 2 * round_; zb = .24 + .14 * (1 - min(1, e / .5)) ** 2
        low = tail + (belt - tail) * lerp(x, 0, c1) if x < c2 else belt + (hood - .13 * lerp(x, c3, L) ** 2 - belt) * lerp(x, c2, c3)
        low -= .16 * (1 - min(1, (L - x) / .35)) ** 2 + (.12 if kind == 'sedan' else .03) * (1 - min(1, x / .3)) ** 2
        if x <= c0 or x >= c3:
            rf = low + .035; k = 0.
        elif x < c1:
            k = sm(lerp(x, c0, c1)) if kind == 'sedan' else lerp(x, c0, c1) ** .7; rf = low + (top - .03 - low) * k
        elif x <= c2:
            k = 1.; t = (x - c1) / (c2 - c1); rf = top - .03 * (2 * t - 1) ** 2
        else:
            t = lerp(x, c2, c3); k = 1 - t; rf = low + (top - .03 - low) * (1 - t ** 1.12)
        roofw = w * (.9 - .2 * k)
        return [(w * .86, zb), (w * .985, zb + .13), (w, .56), (w * .985, low - .1), (w * .93, low), (w * .89, low + .015), (roofw, rf - .055 * (k > 0) - .01), (roofw * .84, rf), (0, rf + .025)]
    S = [section(x) for x in xs]; side = {}
    for s in (1, -1):
        for part, rng_ in (('body', range(0, 5)), ('green', range(5, 8))):
            for i in range(len(xs) - 1):
                xm = (xs[i] + xs[i + 1]) / 2; cabin = c0 < xm < c3
                for j in rng_:
                    glass = cabin and (j == 5 and c0 + .12 < xm < c3 - .1 and not any(abs(xm - q) < .06 for q in (c1 + .02, (c1 + c2) / 2 + .1, c2 + .05)) or j >= 6 and (xm < c1 - .04 or xm > c2 + .05))
                    m = 'carglass' if glass else 'carpaint'; a, b, c, d = (xs[i], S[i][j]), (xs[i + 1], S[i + 1][j]), (xs[i + 1], S[i + 1][j + 1]), (xs[i], S[i][j + 1]); q = [(p[0] - L / 2, p[1][0] * s, p[1][1]) for p in (a, b, c, d)]
                    side.setdefault(m, []).append(q if s < 0 else q[::-1])
    for m, qs in side.items():                          # share corners so the skin shades smoothly
        idx, V, F = {}, [], []
        for q in qs:
            f = []
            for p in q:
                k = tuple(round(v, 4) for v in p)
                if k not in idx:
                    idx[k] = len(V); V.append(p)
                f.append(idx[k])
            if len(set(f)) > 2:
                F.append(tuple(dict.fromkeys(f)))
        M.add(m, V, F, cc, smooth=True)
    for i, r in ((0, 1), (-1, 0)):
        p = [(xs[i] - L / 2, y, z) for y, z in S[i]] + [(xs[i] - L / 2, -y, z) for y, z in S[i][-2::-1]]; M.add('carpaint', p, [tuple(range(len(p)))[::1 if i else -1]], cc)
    M.box('matte', stand(0, 0, math.pi / 2), -L / 2 + .3, L / 2 - .3, .16, .4, -W / 2 * .86, W / 2 * .86, '#0b0b0c')
    for x in (.86, L - .92):
        for s in (1, -1):
            c = lambda y, z=.335: (x - L / 2, s * y, z)
            M.tube('matte', c(W / 2 - .02), c(W / 2 + .006), .415, .415, '#08080a', 20); M.tube('matte', c(W / 2 - .2), c(W / 2 + .012), .335, .33, '#141415', 20); M.tube('chrome', c(W / 2), c(W / 2 + .02), .225, .2, '#a2a6a8', 14)
            for q in range(5):
                t = q * 1.2566; M.tube('matte', (x - L / 2 + math.cos(t) * .08, s * (W / 2 + .018), .335 + math.sin(t) * .08), (x - L / 2 + math.cos(t + .6) * .17, s * (W / 2 + .022), .335 + math.sin(t + .6) * .17), .025, .035, '#1c1d1e', 5)
    G = stand(0, 0, 0); f = L / 2
    for s in (-1, 1):
        a, b = sorted((s * W * .24, s * W * .43)); M.box('glow', G, a, b, .62, .75, f - .13, f - .025, (1., .95, .86), 'bd', (0, 18. if on else .02, .25 if not on else 1.)); M.box('glow', G, *sorted((s * W * .27, s * W * .44)), tail - .24, tail - .1, -f + .015, -f + .1, (.62, .02, .015), 'fd', (0, 5. if on else .02, .3 if not on else .8))
        M.ball('carpaint', (c2 - L / 2 + .42, s * (W / 2 + .06), belt + .06), (.07, .1, .07), cc, 8, 5)
    M.box('matte', G, -W * .3, W * .3, .4, .62, f - .1, f - .015, '#0d0e0f', 'b'); M.box('paint', G, -.16, .16, .6, .72, -f - .005, -f + .05, '#c9ccd0', 'f')
    return M


CAR_COLORS = ['#15171b', '#c3c6c8', '#2b3442', '#7a1d1a', '#e8e6e1', '#4b5054', '#1f3450', '#8b8f92', '#0f1012', '#e8e6e1', '#33463f', '#9a2a20', '#b8b4a8', '#26282b']


def cars(empty=.12):
    """Where each car goes: (x, y, heading, kind, colour, lights on)."""
    out, n = [], 0; kinds = ['suv', 'sedan', 'suv', 'hatch', 'van', 'suv', 'sedan']
    for sd in (1, -1):
        s = 25.
        while s < 125:
            if rnd('park', sd, round(s)) >= empty and not 57 < s < 57.1:
                x, y, d = along(s, 4.95 * sd); out.append((x, y, (d if sd < 0 else d + math.pi) + (rnd(s, sd) - .5) * .05, kinds[n % 7], CAR_COLORS[n * 5 % 14], False)); n += 1
            s += 6.6
    for s, sd, c, k in ((47, 1, '#e8e6e1', 'suv'), (99, -1, '#7a1d1a', 'sedan'), (74, -1, '#23364a', 'suv')):
        x, y, d = along(s, 1.85 * sd); out.append((x, y, d if sd < 0 else d + math.pi, k, c, True))
    for i in range(10):
        for y in (-6.1, 6.7):
            if rnd('lot', i, y) < .74:
                out.append((-61.1 + i * 2.75, y, (-1 if y > 0 else 1) * math.pi / 2 + (rnd(i, y) - .5) * .06, kinds[(n * 3) % 7], CAR_COLORS[n * 3 % 14], False)); n += 1
    F = stand(12, 52, 2.63)
    for i in range(9):
        for w in (-6.2, 6.2):
            if rnd('lot2', i, w) < .78 and not (i == 8 and w > 0):     # that spot is the sidewalk
                x, y, _ = F.at(-10 + i * 2.8, 0, w); out.append((x, y, 2.63 + (math.pi if w > 0 else 0), kinds[(n * 3) % 7], CAR_COLORS[n * 3 % 14], False)); n += 1
    for x, y, d, k, c in ((-52, 72.6, 0, 'suv', '#c3c6c8'), (4, 96.5, .52, 'sedan', '#15171b'), (-74, -52.4, math.pi, 'van', '#e8e6e1'), (-8, -52., math.pi, 'sedan', '#4b5054'), (-90, 76.6, 0, 'hatch', '#9a2a20'), (62, -45.6, 3.67, 'suv', '#1f3450')):
        out.append((x, y, d, k, c, True))
    return out


# ---------------------------------------------------------------- people
def person(M, x, y, d, top='#7b2f24', legs='#23262e', skin='#c08a68', hair='#2b1c14', walk=0, sit=0, long=0, short=0, dress=0, coat=0, bag=None, pack=None, hat=None, k=1., z=.0, lean=0., seat=.47, hold=0, m='cloth', scarf=None):
    F = stand(x, y, d, z); P = lambda u, h, w: F.at(u * k, h * k, w * k); T = lambda a, b, r, q, c, s=8: M.tube(m, P(*a), P(*b), r * k, q * k, c, s); st = .27 * walk; B = lambda a, r, c: M.ball(m, P(*a), tuple(v * k for v in r), c, 10, 7)
    arm = skin if short else top
    if sit:
        s0 = seat
        for s in (-1, 1):
            T((s * .09, s0 + .06, 0), (s * .11, s0 + .05, .43), .085, .07, legs); T((s * .11, s0 + .05, .43), (s * .11, .07, .46), .062, .05, legs); B((s * .11, .05, .52), (.05, .05, .05), '#1c1713')
            T((s * .2, s0 + .53, .04 + lean), (s * .25, s0 + .28, .14 + lean), .06, .05, top); T((s * .25, s0 + .28, .14 + lean), (s * .13, s0 + .33, .4), .046, .038, arm); B((s * .12, s0 + .33, .43), (.045, .045, .045), skin)
        T((0, s0, -.02), (0, s0 + .54, .04 + lean), .165, .185, top, 10); B((0, s0 + .54, .04 + lean), (.19, .19, .09), top); h, w = s0 + .79, .06 + lean * 1.3
    else:
        for s in (-1, 1):
            q = st * s; T((s * .085, .9, 0), (s * .095, .47, q * .75 + .02), .09, .068, legs); T((s * .095, .47, q * .75 + .02), (s * .095, .09, q * (1.05 if s > 0 else 1.15)), .06, .046, legs); T((s * .095, .05, q - .05), (s * .095, .04, q + .17), .05, .04, '#1c1713')
            e = (s * .2, 1.18, .28) if hold and s > 0 else (s * .25, .9, -st * s * .8 + .07); el = (s * .262, 1.14, -st * s * .4 - .02)
            T((s * .2, 1.42, .02 + lean), el, .06, .05, top); T(el, e, .046, .038, arm); B(e, (.045, .045, .05), skin)
        T((0, .86, 0), (0, 1.42, .02 + lean), .15, .19, top, 10); B((0, 1.42, .02 + lean), (.195, .14, .08), top)
        if coat or dress:
            T((0, .5, 0), (0, 1., 0), .23, .165, top, 10)
        if bag:
            M.box(m, F, .27 * k, .4 * k, .62 * k, .95 * k, -.14 * k, .16 * k, bag)
        if pack:
            M.box(m, F, -.15 * k, .15 * k, 1. * k, 1.42 * k, -.32 * k, -.13 * k, pack)
        h, w = 1.66, .03 + lean * 1.2
    T((0, h - .2, w - .03), (0, h - .07, w), .05, .05, skin); B((0, h, w), (.09, .102, .118), skin); B((0, h + .035, w - .028), (.1, .107, .108), hair)
    if long:
        B((0, h - .1, w - .075), (.095, .06, .15), hair)
    if hat:
        B((0, h + .07, w - .01), (.11, .114, .09), hat)
    if scarf:
        B((0, h - .17, w - .01), (.125, .125, .06), scarf)


def dog(M, x, y, d, c, k=1.):
    F = stand(x, y, d); P = lambda u, h, w: F.at(u * k, h * k, w * k); T = lambda a, b, r, q, s=7: M.tube('cloth', P(*a), P(*b), r * k, q * k, c, s)
    T((0, .42, -.26), (0, .45, .24), .11, .13, 9); T((0, .5, .22), (0, .66, .34), .075, .07); M.ball('cloth', P(0, .7, .4), (.09 * k,) * 3, c, 8, 6); T((0, .68, .44), (0, .66, .56), .045, .03); T((0, .47, -.26), (0, .66, -.42), .025, .012)
    for u in (-.07, .07):
        for w in (-.24, .2):
            T((u, .4, w), (u, 0, w + .03), .04, .028, 5)


PALE = ('#eee9de', '#ece6d8', '#efe9dc')


def umbrella(M, x, y, cols, r=1.55, h=2.35, shut=False, tilt=0.):
    M.tube('iron', (x, y, 0), (x, y, h + .5), .026, .026, '#bdb3a0', 7); M.tube('iron', (x, y, 0), (x, y, .09), .3, .3, '#34363a', 12)
    if shut:
        M.tube('cloth', (x, y, 1.), (x, y, 2.7), .2, .05, shut if isinstance(shut, str) else '#4d5a63' if cols[0] in PALE else cols[0], 9); return   # pale cloth is lost against lamplit snow
    n = 16 if len(cols) > 1 else 8; o = rnd(x, y) * 3
    for i in range(n):
        a, b = o + i / n * 2 * math.pi, o + (i + 1) / n * 2 * math.pi; rib = lambda t, q: (x + math.cos(t) * r * q, y + math.sin(t) * r * q, h + .55 * (1 - q ** 1.5)); c = cols[i % len(cols)]
        for q0, q1 in ((.0, .4), (.4, .75), (.75, 1.)):
            p = [rib(a, q1), rib(b, q1), rib(b, q0), rib(a, q0)]; M.add('cloth', p if q0 else p[:3], [(0, 1, 2, 3)] if q0 else [(0, 1, 2)], c)
        p, q = rib(a, 1), rib(b, 1); M.quad('cloth', (p[0], p[1], p[2] - .17), (q[0], q[1], q[2] - .17), q, p, shade(c, .92))
    SMALL.append((x, y, h - .15, 1.))


def cafe_table(M, x, y, a, who, seats=2, top='#d9d2c4', chair='#7e1f1a', r=.42):
    M.tube('iron', (x, y, 0), (x, y, .72), .035, .035, '#2a2a2a', 6); M.tube('paint', (x, y, .72), (x, y, .75), r, r, top, 18); M.tube('iron', (x, y, 0), (x, y, .04), .22, .2, '#2a2a2a', 10)
    M.tube('glow', (x, y, .75), (x, y, .86), .035, .04, (1., .62, .25), 7, True, (0, 16., .05))
    for i in range(seats):
        t = a + i * 2 * math.pi / seats; cx, cy = x + math.cos(t) * (r + .36), y + math.sin(t) * (r + .36); F = stand(cx, cy, t + math.pi)
        M.box('iron', F, -.21, .21, .43, .46, -.21, .21, chair); M.box('iron', F, -.21, .21, .6, .88, -.235, -.205, chair)
        for u in (-.18, .18):
            for q in (-.19, .19):
                M.tube('iron', F.at(u, 0, q), F.at(u, .44 if q > 0 else .88, q * (1 if q > 0 else 1.15)), .014, .014, chair, 5, False)
        w = who[i] if i < len(who) else None
        if w:
            SEATS.append(dict(x=cx, y=cy, d=t + math.pi, at='table', table=(x, y), **w)); person(CROWD[0] or M, cx, cy, t + math.pi, sit=1, **w); g = F.at(.1, .75, .5); M.tube('carglass', g, (g[0], g[1], g[2] + .13), .025, .035, (0, 0, 0), 7); g = F.at(-.1, .755, .48); M.tube('paint', g, (g[0], g[1], g[2] + .015), .1, .115, '#efeade', 12)


def bench(M, x, y, a):
    F = stand(x, y, a)
    for q in (-.21, -.07, .07, .21):
        M.box('matte', F, -.95, .95, .43, .47, q - .055, q + .055, '#8a5f38')
    for z in (.6, .78):
        M.box('matte', F, -.95, .95, z, z + .11, -.34, -.3, '#8a5f38')
    for u in (-.8, .8):
        M.box('iron', F, u - .03, u + .03, 0, .9, -.34, -.29, '#1b1d1e'); M.box('iron', F, u - .03, u + .03, 0, .43, .2, .25, '#1b1d1e'); M.box('iron', F, u - .03, u + .03, .38, .43, -.3, .25, '#1b1d1e')


def strings(M, posts, sag=.75, gap=.85):
    for a, b in posts:
        l = math.dist(a, b); n = int(l / gap); pt = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t - 4 * sag * t * (1 - t))
        for i in range(n):
            M.tube('iron', pt(i / n), pt((i + 1) / n), .008, .008, '#151515', 3, False); p = pt((i + .5) / n); M.ball('glow', (p[0], p[1], p[2] - .07), (.036, .036, .046), (1., .74, .42), 7, 5, (0, 17., .4))
            if i % 5 == 2:
                SMALL.append((p[0], p[1], p[2] - .1, .8))


def P(top, legs='#23262e', **k):
    return dict(top=top, legs=legs, **k)


def furnish(M, season='summer'):
    """Fill the square. Returns people as a separate mesh."""
    cold = season == 'winter'; N = math.pi / 2
    M.obj = 'ground/curbs'
    for a, b in curbs():
        l = math.dist(a, b); F, l = wall(a, b)
        if -118 < a[0] < 130 and -110 < a[1] < 140:
            M.box('stone', F, -.01, l + .01, 0, .13, -.17, 0, '#bdb4a4', 'dbs')
    M.obj = 'lamps/street'
    for i, s in enumerate((30, 48, 66, 84, 102, 118)):
        x, y, d = along(s, 7.3); lamp_tall(M, x, y, d - N, '#24707c' if i % 2 else '#2a5f9a')
    for i, s in enumerate((22, 39, 57, 75, 93, 111)):
        x, y, d = along(s, -7.2); lamp_tall(M, x, y, d + N, '#2a5f9a' if i % 2 else None)
    for x, y, a in ((-29.8, -30, 0), (-29.8, -11, 0), (-29.8, 11.5, 0), (-29.8, 37, 0), (-12, -44.6, -N), (4, -44.8, -N)):
        lamp_tall(M, x, y, a, None)
    M.obj = 'lamps/park'
    for x, y in ((-20.5, -36.2), (-13.6, -26.2), (-5.4, -7.6), (6.6, -10.6), (-21.6, -7.4), (-7.8, 1.2), (-18.4, 9.6), (3.4, 5.2), (-9.4, 16.1), (-22.5, 25.4), (-13.6, 26.2), (-23.6, 41.)):
        lamp_globe(M, x, y)
    M.obj = 'lamps/strings'
    if not cold:
        strings(M, [((-29.8, 11.5, 6.2), (-18.4, 9.6, 3.6)), ((-18.4, 9.6, 3.6), (-9.4, 16.1, 3.6)), ((-29.8, 11.5, 6.2), (-22.5, 25.4, 3.6)), ((-22.5, 25.4, 3.6), (-13.6, 26.2, 3.6)), ((-13.6, 26.2, 3.6), (-9.4, 16.1, 3.6)), ((-18.4, 9.6, 3.6), (-22.5, 25.4, 3.6)), ((-29.8, -11, 6.2), (-21.6, -7.4, 3.6)), ((-21.6, -7.4, 3.6), (-18.4, 9.6, 3.6)), ((-21.6, -7.4, 3.6), (-7.8, 1.2, 3.6)), ((-7.8, 1.2, 3.6), (-9.4, 16.1, 3.6)), ((-29.8, 37, 6.2), (-22.5, 25.4, 3.6))])
    M.obj = 'park/furniture'
    for x, y, a in ((-14, -13.6, 2.6), (-9.6, -6.6, .5), (-13.2, 20.4, 2.6), (.6, -4.4, 2.6), (6.3, -18.2, 2.7), (-22.6, 34., 3.1), (-6.6, -15.4, .5), (-20.5, -12., 0), (-13.5, 29.8, -.5), (2.4, -31.4, 1.8), (18.4, -28., 3.3)):
        bench(M, x, y, a)
    for y in np.arange(-40, 58, 2.6):
        if abs(y + 45) > 1:
            M.tube('paint', (-28.2, y, 0), (-28.2, y, .95), .055, .055, '#d9d6cc', 8); M.ball('paint', (-28.2, y, .95), .06, '#d9d6cc', 8, 5)
    for x, y in ((-17.4, -41.4), (15.8, -40.8), (-3.2, 4.2), (-24.6, 16.), (12.8, -9.6), (31., -30.), (-14.4, 38.6)):
        F = stand(x, y, 0); M.tube('iron', F.at(0, .05), F.at(0, .95), .26, .28, '#22302c', 14); M.tube('iron', F.at(0, .95), F.at(0, 1.08), .3, .16, '#22302c', 14)
    # the governor, green on his white block
    M.obj = 'park/Mason monument'; F = stand(-1, 6.4, -N); g = '#d3cbbb'
    for w, z0, z1, k in ((1.7, 0, .3, .9), (1.35, .3, .6, .95), (.95, .6, 1., 1.), (.72, 1., 2.9, 1.02), (.9, 2.9, 3.12, 1.06), (.6, 3.12, 3.3, 1.)):
        M.box('stone', F, -w, w, z0, z1, -w, w, shade(g, k), 'd')
    bz = '#4f7d6c'; person(M, -1, 6.4, -N, top=bz, legs=bz, skin=bz, hair=bz, coat=1, k=1.45, z=3.3, m='iron', hold=1)
    # dog run fence, ground gear, signals
    M.obj = 'ground/signals'
    def signal(x, y, a, l, go):
        SIGNALS.append([[[round(float(q), 2) for q in stand(x, y, a).at(0, z, w)] for z in (6.1, 5.8, 5.5)] + [a] for w in (l * .55, l * .95)])
        F, k = stand(x, y, a), '#8d918f'; M.tube('iron', F.at(0, 0), F.at(0, 6.7), .14, .1, k, 10); M.tube('iron', F.at(0, 6.2), F.at(0, 6.6, l), .085, .05, k, 8)
        for w in (l * .55, l * .95):
            M.box('paint', F, -.17, .17, 5.3, 6.3, w - .17, w + .17, '#d89a1c')
            for j, (z, c) in enumerate(((6.1, (1, .06, .03)), (5.8, (1, .55, .05)), (5.5, (.08, 1, .4)))):
                on = j == (2 if go else 0)
                for s in (-1, 1):
                    M.ball('glow', F.at(s * .17, z, w), (.1, .1, .1), c if on else shade(c, .12), 8, 5, (0, 22. if on else 0, 2.5 if on else .02))
    signal(20.6, -46.4, .15, 8, 0); signal(43.6, -58.4, 2.9, 8, 0); signal(-11., 71.4, 2.1, 8, 1); signal(-38.8, 82, -.9, 8, 1)
    M.obj = 'ground/hydrant and bikes'; F = stand(-15, -59.6, 0); M.tube('paint', F.at(0, 0), F.at(0, .7), .12, .11, '#b3271c', 10); M.ball('paint', F.at(0, .72), .13, '#b3271c', 8, 5); M.tube('paint', F.at(-.2, .5), F.at(.2, .5), .06, .06, '#b3271c', 8)
    for i in range(8):
        F = stand(43.4 - i * .56, -36.4 + i * .97, 3.65)
        for w in (-.52, .52):
            for q in range(14):
                t0, t1 = q / 14 * 6.283, (q + 1) / 14 * 6.283; M.tube('matte', F.at(0, .34 + math.sin(t0) * .31, w + math.cos(t0) * .31), F.at(0, .34 + math.sin(t1) * .31, w + math.cos(t1) * .31), .022, .022, '#141516', 5, False)
        for a, b in (((0, .4, -.4), (0, .85, .35)), ((0, .34, .52), (0, 1.02, .38)), ((0, .4, -.4), (0, .88, -.22)), ((0, .34, -.52), (0, .4, -.1))):
            M.tube('carpaint', F.at(*a), F.at(*b), .032, .032, '#c4312a', 6)
        M.box('matte', F, -.07, .07, .88, .94, -.38, -.1, '#161718'); M.box('iron', F, -.2, .2, 1., 1.03, .34, .4, '#222222')
    # cafes
    who = lambda *a: list(a); Q = Mesh(); Q.obj = 'people'; CROWD[0] = Q; shut = cold
    M.obj = 'patios/La Lanterna'; a, b = (40.89, -18.25), (17.36, 22.79); t = ((b[0] - a[0]) / 47.3, (b[1] - a[1]) / 47.3); at = lambda s, w: (a[0] + t[0] * s - .868 * w, a[1] + t[1] * s - .497 * w); s0 = 27.
    guests = [who(P('#1e2f4a'), P('#a5262a', long=1, hair='#3a1c10')), who(P('#e6dcc8', skin=SKIN[1]), P('#49684f', long=1, skin=SKIN[3])), who(P('#5b2a4c', long=1, hair='#8a5a2a'), P('#c8c0b0', lean=.1)), who(), who(P('#dfa23a', skin=SKIN[4]), P('#f0ebe0', long=1)), who(P('#26404f', lean=.05)), who(P('#7e2a22'), P('#c8c0b0', long=1, skin=SKIN[2])), who(P('#355a48', skin=SKIN[1]))]
    n = 0
    for i in range(4):
        x, y = at(s0 + 1.8 + i * 3.4, 2.9)
        if i != 3:
            umbrella(M, x, y, ['#eee9de', '#9aa2a6'], 1.7, 2.4, shut and '#2f5273')
        for w in (1.7, 4.1):
            x, y = at(s0 + 1.8 + i * 3.4 + (.4 if w > 3 else -.4), w)
            if not cold:
                cafe_table(M, x, y, 2.09 + (.35 if n % 2 else 0), guests[n], 2, '#f0ebe0', '#6b4630')
            n += 1
    M.obj = 'patios/Leila'
    for i, y in enumerate((13.4, 16.6, 19.8, 23.)):
        if not cold:
            cafe_table(M, -31.7, y, N, [who(P('#274a63'), P('#d8c9a8', long=1)), who(), who(P('#8d2f2a', skin=SKIN[1]), P('#3b5a45', lean=.08)), who(P('#c98f3a', long=1))][i], 2, '#e6dfd0', '#2b2f30')
        if i % 2 == 0:
            umbrella(M, -31.5, y + 1.6, ['#ece6d8'], 1.5, 2.4, shut)
    M.obj = 'patios/park tables'
    tops = [(-23.2, 27.9, '#d9692a'), (-24.4, 21.4, '#efe9dc'), (-19.8, 18.2, '#2d5a9a'), (-24., 9.4, '#2d5a9a'), (-19.6, 3.4, '#efe9dc'), (-23.6, -2.4, '#b3281f'), (-15.2, 11.6, '#efe9dc'), (-25., -17.4, '#2d5a9a')]
    seats = [who(P('#345a7a', '#c4b08a', short=1), P('#e8dfcf', long=1, skin=SKIN[1])), who(P('#b5452c', lean=.12)), who(P('#7d8f9a', '#31405a', short=1), P('#c65a78', long=1), P('#2f3238')), who(P('#2f5a48'), None, P('#d9b04a', skin=SKIN[4])), who(P('#7a3560', long=1), P('#e6dcc8', short=1)), who(), who(P('#2c5d78', short=1, skin=SKIN[3]), P('#efe7d6', long=1, hair='#7a3a18')), who(P('#4d7a5a', skin=SKIN[4]))]
    for i, (x, y, c) in enumerate(tops):
        umbrella(M, x, y, [c], 1.5, 2.35, shut); cafe_table(M, x + .06, y, i * 1.1, [] if cold else seats[i], 3, '#b9bdbc', pick(['#b3281f', '#2f6f5e', '#d9a21f'], rnd('ch', i)))
    M.obj = 'patios/bakery corner'
    for i, (x, y) in enumerate(((-8.4, 59.6), (-10.8, 64.4))):
        umbrella(M, x, y, ['#b3202a'], 1.5, 2.35, shut); cafe_table(M, x, y, 1, [] if cold else [P('#e0d6c2')], 2, '#d9d2c4', '#26282a')
    # planters along the cafe edges, filled by the caller
    M.obj = 'patios/planters'; spots = []
    for s in np.arange(s0 - .6, s0 + 14.6, 1.25):
        if not s0 + 5.6 < s < s0 + 7.4:
            x, y = at(s, 5.15); G = stand(x, y, math.atan2(-.497, -.868)); M.box('matte', G, -.58, .58, 0, .52, -.24, .24, '#2a2f30'); spots.append((x, y, .46, .62, 1))
    for y in np.arange(11.4, 25.2, 1.25):
        G = stand(-29.6, y, 0); M.box('matte', G, -.58, .58, 0, .62, -.24, .24, '#23292a'); spots.append((-29.6, y, .55, .6, 0))
    for x, y in ((-34.6 + 2.2, 27.2), (-32.4, 30.6), (-32.4, 9.), (31.4, -20.4), (24.8, -8.6), (-31.8, -12.), (-31.8, -22.), (-25.8, 46.)):
        M.tube('stone', (x, y, 0), (x, y, .62), .34, .5, '#9b9284', 16); spots.append((x, y, .55, .85, 1))
    # people out walking; nobody in a hurry
    out = [(-27.4, -30, N, P('#a8321f', '#22303f', walk=1, skin=SKIN[1], bag='#c99a4a')), (-26.6, -30.3, N, P('#e2d8c3', '#4b3b2b', walk=1, long=1, hair='#5b2f18')), (-12.4, -.6, -2.4, P('#d8a02a', walk=1, skin=SKIN[4])), (-4.4, 2.2, 1.1, P('#2c5d78', '#c9b48c', hold=1, short=1)), (-5.4, 3.2, .6, P('#efe7d6', '#7a3a2a', dress=1, long=1, skin=SKIN[3])),
           (5.5, -35.6, 2.7, P('#6f2f58', long=1)), (7.4, -37.6, 1.9, P('#3e6b4a', '#38332d', skin=SKIN[1], hold=1)), (21.6, -27, 1.95, P('#1f3f63', walk=1, pack='#b3431f', skin=SKIN[2])), (29.4, -9, 2.1, P('#c7502e', '#222831', walk=1, long=1, bag='#1d1d1d')), (28.9, -8.1, 2.1, P('#35465c', '#a99a7c', walk=1, skin=SKIN[4])),
           (15.2, 19.6, -1.05, P('#efe9dc', '#23304a', walk=1, short=1, skin=SKIN[3])), (-14.4, 14.6, 2.9, P('#8d2a3e', walk=1, dress=1, long=1)), (-30.6, 40, -N, P('#3b3f45', walk=1, hat='#8d2a22')), (-27, 31.8, 2.6, P('#cfa24a', '#38424d', hold=1, long=1, skin=SKIN[1])), (-27.8, 32.5, -.6, P('#24513f')), (-15.4, 48.6, 2.1, P('#3a6e8c', '#efe7d6', walk=1)),
           (-22.4, -44, .1, P('#4d7a5a', walk=1, skin=SKIN[4], pack='#22252a')), (33, -40.4, 3.1, P('#d6cbb4', '#2b2f3a', walk=1, coat=1, bag='#7a2a1c')), (30.4, -41.3, 3.1, P('#355064', '#2b2f3a', walk=1)), (-17.4, -27.4, 1.1, P('#c14d2d', '#2b3342', walk=1, k=.7, skin=SKIN[2])), (-18.3, -27.9, 1.1, P('#5a6e8c', walk=1, long=1, skin=SKIN[2])), (-24.2, -36.6, .7, P('#d9b04a', '#2a2f3a', walk=1, long=1, bag='#5a2b1c')),
           (-12.6, -37.4, 2.6, P('#e9dfca', '#7a4030', dress=1, long=1, walk=1, skin=SKIN[1])), (-.2, -8.6, 2.9, P('#e8dcc4', '#31405a', hold=1, short=1, skin=SKIN[3])), (-1.1, -8., -.4, P('#7f2f52', long=1)), (-22.8, -9.4, .4, P('#c98a35', walk=1, skin=SKIN[1], pack='#2b3d55')), (-13.2, 4.6, -.9, P('#4a6f9a', '#d3c4a0', walk=1, short=1)), (22.6, -36.4, 2., P('#e0d2b4', walk=1, bag='#8d2a22')), (-23.4, 45.4, -1.2, P('#dfd4bd', '#2f3a4c', walk=1)), (35.6, -29.5, 2.1, P('#2f3238', '#3a4250', walk=1, hold=1)), (11.2, 27.4, 2.1, P('#a8674a', walk=1, long=1)), (-20.6, 58.6, 2.4, P('#e6dcc8', '#33506a', walk=1)), (-33., -14., N, P('#33506a', walk=1)), (-32.4, 3., -N, P('#e8dfcf', '#4a5568', walk=1, long=1, hair='#8a5a2a'))]
    if cold:
        out = [(x, y, d, {**w, 'coat': 1, 'short': 0, 'dress': 0, 'hat': pick(['#8d2a22', '#e0d6c2', '#23262b', '#24425e'], rnd(x, y)), 'scarf': pick(['#d9a441', '#8d2a22', '#dfd6c4'], rnd(y, x)), 'top': shade(w['top'], .8)}) for i, (x, y, d, w) in enumerate(out) if i % 2 == 0]
    for x, y, d, w in out:
        person(Q, x, y, d, **w)
    for x, y, d, c, k in ((4.9, -38.4, .6, '#c9a06a', 1.), (8.4, -34.6, 3.6, '#2a211c', 1.15), (11.4, -36.4, 2.2, '#e8e0d0', .75), (-2.6, -36.6, 0, '#8a5a32', .9), (-13.4, -36.4, 2.6, '#d8c4a0', .6)):
        dog(Q, x, y, d, c, k)
    if not cold:
        for x, y, a, w in ((-13.77, -13.27, 2.6, P('#30506a', lean=.05)), (-14.18, -13.96, 2.6, P('#d8c4a0', long=1, skin=SKIN[3])), (.45, -4.72, 2.6, P('#a3452c', skin=SKIN[4], lean=.1)), (-22.5, 33.7, 3.1, P('#48684a', long=1)), (6.2, -18.48, 2.7, P('#e2d6ba', '#2f3a4c', hat='#8d2a22')), (-20.4, -11.7, 0, P('#5a4a78', long=1)), (-13.4, 30.1, -.5, P('#c79a4a', '#33506a'))):
            SEATS.append(dict(x=x, y=y, d=a, at='bench', **w)); person(Q, x, y, a, sit=1, **w)
    return Q, spots


def fence(M, pts):
    M.obj = 'park/dog run fence'; p = ccw(pts); k = '#1b1e1e'
    for i in range(len(p)):
        a, b = p[i], p[(i + 1) % len(p)]
        if math.dist(a, b) < .05:
            continue
        F, l = wall(a, b); M.box('iron', F, 0, l, 1.12, 1.16, -.02, .02, k); M.box('iron', F, 0, l, .12, .15, -.015, .015, k)
        for j in range(int(l / .16)):
            M.box('iron', F, j * .16, j * .16 + .016, .1, 1.14, -.008, .008, k, 'td')
        for j in range(int(l / 2.4) + 1):
            M.box('iron', F, j * 2.4 - .03, j * 2.4 + .03, 0, 1.25, -.03, .03, k, 'd')
