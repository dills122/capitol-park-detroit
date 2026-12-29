"""Draws the ground plan as a picture: streets, curbs, paving, markings and wear. 5 cm a pixel."""
import math
import numpy as np

PX = .05
X0, Y0, X1, Y1 = -116., -76., 80., 128.
GRIS = [(33.33, -53.34), (30.35, -40.33), (29.63, -36.56), (25.18, -21.12), (21.61, -13.87), (19.59, -9.78), (-11.84, 50), (-19.96, 65.41), (-25.75, 76.46)]
ROADS = {  # centre line, half width
    'griswold': (GRIS, 6.1), 'griswold n': ([(-25.75, 76.46), (-29.07, 88.45), (-42.4, 138.6)], 5.),
    'griswold s': ([(33.33, -53.34), (35.8, -62.), (55.6, -92.5), (70.6, -115.8)], 6.2),
    'state w': ([(33.33, -53.34), (20.75, -53.34), (-18.5, -54.1), (-67.1, -54.4), (-113.1, -54.5), (-150, -54.6)], 4.9),
    'state e': ([(33.33, -53.34), (40.7, -52.9), (47.3, -51.6), (52.8, -49.6), (85.2, -30.5), (128.1, -5.3)], 4.4),
    'river w': ([(-150, 74), (-50.5, 74.9), (-37.4, 75), (-25.75, 76.46)], 5.5), 'river e': ([(-25.75, 76.46), (-15.3, 81.8), (11.9, 97.6), (53.9, 121.9), (90, 143)], 5.6),
    'shelby s': ([(-25.35, -54.2), (-25.2, -98.2)], 3.3), 'wash': ([(-113.1, -148), (-113.1, 240)], 4.)}
ALLEY = [((-67.1, -47.5), (-68.2, 68.)), ((85.2, -30.5), (39.4, 49.6)), ((39.4, 49.6), (16.1, 90.3))]
PARK = [(-27.4, -42.6), (10.8, -42.7), (15.2, -42.3), (17.6, -40.2), (19.6, -36.7), (20.2, -33.1), (19.4, -27.6), (17.2, -21.7), (14.2, -15.6), (3., 3.8), (-20.4, 47.), (-25.4, 56.), (-27.4, 56.)]


def seg(X, Y, a, b):
    """Distance to a segment, and how far along it."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    l = math.hypot(dx, dy)
    t = np.clip(((X - a[0]) * dx + (Y - a[1]) * dy) / l ** 2, 0, 1)
    return np.hypot(X - a[0] - t * dx, Y - a[1] - t * dy), t * l


def road_sdf(X, Y):
    """Under 0 inside a street. Corners come out rounded like real curbs."""
    out = None
    for pts, hw in ROADS.values():
        d = None
        for a, b in zip(pts, pts[1:]):
            q, _ = seg(X, Y, a, b)
            d = q if d is None else np.minimum(d, q)
        d = d - hw
        if out is None:
            out = d
        else:
            k = 6.5
            h = np.maximum(k - np.abs(out - d), 0) / k
            out = np.minimum(out, d) - h * h * k * .25
    return out


def curbs():
    """The curb line as short straight pieces."""
    s = .5
    xs, ys = np.arange(X0 - 30, X1 + 40, s), np.arange(Y0 - 50, Y1 + 40, s)
    X, Y = np.meshgrid(xs, ys)
    D = road_sdf(X, Y)
    out = []
    a, b, c, d = D[:-1, :-1] < 0, D[:-1, 1:] < 0, D[1:, 1:] < 0, D[1:, :-1] < 0
    n = a.astype(int) + b + c + d
    for j, i in zip(*np.nonzero((n > 0) & (n < 4))):
        co = [(xs[i], ys[j], D[j, i]), (xs[i + 1], ys[j], D[j, i + 1]), (xs[i + 1], ys[j + 1], D[j + 1, i + 1]), (xs[i], ys[j + 1], D[j + 1, i])]
        p = []
        for q in range(4):
            u, v = co[q], co[(q + 1) % 4]
            if (u[2] < 0) != (v[2] < 0):
                t = u[2] / (u[2] - v[2])
                p.append((u[0] + (v[0] - u[0]) * t, u[1] + (v[1] - u[1]) * t))
        if len(p) == 2:
            mx, my = (p[0][0] + p[1][0]) / 2, (p[0][1] + p[1][1]) / 2
            inn = [q for q in co if q[2] < 0][0]
            e = (p[1][0] - p[0][0], p[1][1] - p[0][1])
            if e[0] * (inn[1] - my) - e[1] * (inn[0] - mx) > 0:
                p.reverse()             # the street is always on the right
            out.append(p)
    return out


def fractal(rng, h, w, cell, octaves=4, rough=.55):
    """Smooth random blotches about `cell` pixels across, 0..1 around .5."""
    out, amp, tot = np.zeros((h, w), np.float32), 1., 0.
    for _ in range(octaves):
        gh, gw = int(h / cell) + 3, int(w / cell) + 3
        g = rng.random((gh, gw)).astype(np.float32)
        y, x = np.arange(h, dtype=np.float32) / cell, np.arange(w, dtype=np.float32) / cell
        yi, xi = y.astype(int), x.astype(int)
        fy, fx = y - yi, x - xi
        fy, fx = (fy * fy * (3 - 2 * fy))[:, None], (fx * fx * (3 - 2 * fx))[None]
        r0, r1 = g[yi], g[yi + 1]
        out += amp * ((r0[:, xi] * (1 - fx) + r0[:, xi + 1] * fx) * (1 - fy) + (r1[:, xi] * (1 - fx) + r1[:, xi + 1] * fx) * fy)
        tot += amp
        amp *= rough
        cell = max(1.5, cell / 2)
    return out / tot


def poly_sdf(X, Y, pts):
    """Signed distance to an outline, under 0 inside."""
    d, ins = np.full(X.shape, 1e9, np.float32), np.zeros(X.shape, bool)
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        if a == b:
            continue
        d = np.minimum(d, seg(X, Y, a, b)[0])
        with np.errstate(divide='ignore', invalid='ignore'):
            c = ((a[1] > Y) != (b[1] > Y)) & (X < (b[0] - a[0]) * (Y - a[1]) / ((b[1] - a[1]) or 1e-9) + a[0])
        ins ^= c
    return np.where(ins, -d, d)


def draw(beds, dog, trees):
    rng = np.random.default_rng(7)
    W, H = round((X1 - X0) / PX), round((Y1 - Y0) / PX)
    x, y = X0 + (np.arange(W, dtype=np.float32) + .5) * PX, Y0 + (np.arange(H, dtype=np.float32) + .5) * PX
    X, Y = np.meshgrid(x, y)
    C = np.zeros((H, W, 3), np.float32)
    R = np.full((H, W), .85, np.float32)            # roughness
    P = np.full((H, W), .5, np.float32)             # where water stands
    S = np.ones((H, W), np.float32)                 # where snow stays
    A = lambda v: np.array(v, np.float32)
    cov = lambda d, soft=PX: np.clip(.5 - d / soft, 0, 1)

    def lay(k, c, kk=1.):
        k = (k * kk)[..., None]
        C[...] = C * (1 - k) + (c if isinstance(c, np.ndarray) and c.ndim == 3 else A(c)) * k

    def win(xs, ys, pad):
        """The part of the picture around some points."""
        i0, i1 = max(0, int((min(xs) - pad - X0) / PX)), min(W, int((max(xs) + pad - X0) / PX))
        j0, j1 = max(0, int((min(ys) - pad - Y0) / PX)), min(H, int((max(ys) + pad - Y0) / PX))
        return (slice(j0, j1), slice(i0, i1)) if i1 > i0 and j1 > j0 else None

    def stroke(a, b, hw, c, k=1., worn=None, square=True):
        w = win((a[0], b[0]), (a[1], b[1]), hw + .2)
        if not w:
            return
        l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1e-6
        t = ((b[0] - a[0]) / l, (b[1] - a[1]) / l)
        u, v = (X[w] - a[0]) * t[0] + (Y[w] - a[1]) * t[1], (Y[w] - a[1]) * t[0] - (X[w] - a[0]) * t[1]
        d = np.maximum(np.abs(v) - hw, np.maximum(-u, u - l)) if square else seg(X[w], Y[w], a, b)[0] - hw
        m = cov(d) * k
        if worn is not None:
            m = m * worn[w]
        C[w] = C[w] * (1 - m[..., None]) + A(c) * m[..., None]

    n1, n2, n3 = fractal(rng, H, W, 300, 5), fractal(rng, H, W, 40, 4), fractal(rng, H, W, 6, 3)
    road = road_sdf(X, Y)
    # sidewalks: poured slabs, lined up with the nearest street
    g = GRIS
    t = (-.4658, .8849)                                         # the way Griswold runs
    side = (X - 4.) * t[1] - (Y - 20.) * t[0]                   # east of the park?
    east = side > -3
    u = np.where(east, (X * t[0] + Y * t[1]), Y) / 1.52
    v = np.where(east, (X * t[1] - Y * t[0]), X) / 1.52
    iu, iv = np.floor(u).astype(int), np.floor(v).astype(int)
    tone = rng.random((512, 512)).astype(np.float32)[iu % 512, iv % 512]
    fu, fv = np.abs(u - np.round(u)) * 1.52, np.abs(v - np.round(v)) * 1.52
    joint = np.clip(1 - np.minimum(fu, fv) / .035, 0, 1)
    slab = (.30 + .026 * (tone - .5) * 2 + .11 * (n1 - .5) * 2 + .05 * (n2 - .5) * 2 + .05 * (n3 - .5) * 2)
    slab *= 1 - .45 * joint
    gum = np.clip((n3 - .74) * 9, 0, 1) * .28
    slab *= 1 - gum
    C[...] = slab[..., None] * A((1.0, .945, .855))
    R[...] = .82
    # the park: brick laid between pale bands
    pk = poly_sdf(X, Y, PARK)
    inp = cov(pk)
    a45 = (X * .7071 + Y * .7071, -X * .7071 + Y * .7071)
    bu, bv = a45[0] / .2, a45[1] / .1
    row = np.floor(bv).astype(int)
    bu = bu + .5 * (row % 2)
    bi = np.floor(bu).astype(int)
    each = rng.random((1024, 1024)).astype(np.float32)[bi % 1024, row % 1024]
    e2 = rng.random((1024, 1024)).astype(np.float32)[row % 1024, bi % 1024]
    k = (.62 + .62 * each) * (.78 + .44 * n1) * (.88 + .24 * n2)
    br = np.stack([.262 * k, (.082 + .03 * e2) * k, (.052 + .02 * e2) * k], -1)
    edge = np.minimum(np.abs(bu - np.round(bu)) * .2, np.abs(bv - np.round(bv)) * .1)
    br *= (1 - .35 * np.clip(1 - edge / .012, 0, 1))[..., None]
    lay(inp, br)
    R[...] = R * (1 - inp) + .78 * inp
    band = np.full(X.shape, 1e9, np.float32)
    paths = [((-27.4, -9.), (17.4, -9.)), ((-27.4, 14.4), (3., 14.4)), ((-27.4, 34.), (-10., 34.)), ((-27.4, -30.), (-11., -30.)), ((-27.4, 14.4), (12.8, -36.)), ((14.2, -15.6), (-19., -42.7)), ((-27.4, 34.), (3.4, 3.4)), ((-1., 6.4), (-20.8, -30.))]
    for a, b in paths:
        band = np.minimum(band, seg(X, Y, a, b)[0] - .92)
    band = np.minimum(band, np.hypot(X + 1., Y - 6.4) - 3.6)          # a round of stone about the statue
    band = np.maximum(band, pk + .35)
    pave = (.34 + .10 * (n1 - .5) * 2 + .06 * (n2 - .5) * 2) * (1 - .3 * np.clip(1 - np.abs((X * .8 + Y * .6) / 1.2 - np.round((X * .8 + Y * .6) / 1.2)) * 1.2 / .03, 0, 1))
    lay(cov(band), pave[..., None] * A((1., .93, .82)))
    lay(cov(np.abs(pk) - .16), A((.27, .25, .225)))
    # streets
    ins = cov(road)
    along, side_d = np.zeros_like(X), np.full(X.shape, 1e9, np.float32)
    for a, b in zip(g, g[1:]):
        d, s = seg(X, Y, a, b)
        side_d = np.minimum(side_d, d)
    tar = .062 + .035 * (n1 - .5) * 2 + .016 * (n2 - .5) * 2 + .014 * (n3 - .5) * 2
    for o in (.95, 2.75):                                        # paler where tyres run
        tar += .012 * np.exp(-((side_d - o) / .34) ** 2) * (side_d < 6)
    lay(ins, tar[..., None] * A((1., .985, .955)))
    R[...] = R * (1 - ins) + .80 * ins
    # squares cut out and refilled
    for i in range(46):
        q = int(rng.integers(len(ROADS)))
        pts, hw = list(ROADS.values())[q]
        s = int(rng.integers(len(pts) - 1))
        f, off = rng.random(), (rng.random() * 1.5 - .75) * hw
        a, b = pts[s], pts[s + 1]
        l = math.hypot(b[0] - a[0], b[1] - a[1])
        tx, ty = (b[0] - a[0]) / l, (b[1] - a[1]) / l
        cx, cy = a[0] + (b[0] - a[0]) * f - ty * off, a[1] + (b[1] - a[1]) * f + tx * off
        L = .8 + 5 * rng.random() ** 2
        stroke((cx - tx * L, cy - ty * L), (cx + tx * L, cy + ty * L), .5 + 1.1 * rng.random(), A((1, .99, .97)) * (.038 + .07 * rng.random()), .8)
    # cracks, and the black tar that mends them
    ridge = np.abs(fractal(rng, H, W, 90, 4, .6) - .5)
    lay(ins * np.clip(1 - ridge / .0035, 0, 1) * (n1 < .56), (.02, .02, .022), .8)
    r2 = np.abs(fractal(rng, H, W, 46, 3, .6) - .5)
    lay(ins * np.clip(1 - r2 / .0022, 0, 1) * (n1 > .55), (.03, .03, .032), .5)
    # gutter pan and oil where cars stand
    lay(cov(np.abs(road + .28) - .28), (slab * .82)[..., None] * A((1., .95, .87)), .85)
    oil = np.clip((n2 - .56) * 6, 0, 1) * np.exp(-((side_d - 4.9) / .7) ** 2) * ins
    lay(oil, (.014, .014, .015), .7)
    P[...] = .5 + .5 * np.exp(-((road + .5) / .8) ** 2) * ins + .22 * (ins - .5) + .5 * (n1 - .5)
    # car parks
    for q in ([(-64, -9.2), (-34.6, -8.8), (-34.6, 9.6), (-64, 9.8)], [(12.5, 33.5), (37, 48), (25.5, 70.5), (-1.8, 54.5)]):
        k = cov(poly_sdf(X, Y, q))
        lay(k, (tar * .92)[..., None] * A((1., .985, .955)))
        lay(k * np.clip(1 - ridge / .004, 0, 1), (.02, .02, .021), .8)
    for a, b in ALLEY:
        lay(cov(seg(X, Y, a, b)[0] - 2.4), (tar * 1.15)[..., None] * A((1., .98, .94)))
    worn = np.clip((n2 * .55 + n3 * .55 + n1 * .35 - .47) * 5, .12, 1)
    white, yellow = (.56, .55, .52), (.50, .27, .035)
    # Griswold's double yellow line
    for a, b in zip(g[1:], g[2:]):
        l = math.hypot(b[0] - a[0], b[1] - a[1]); nx, ny = -(b[1] - a[1]) / l, (b[0] - a[0]) / l
        for o in (-.17, .17):
            if b[1] < 70:
                stroke((a[0] + nx * o, a[1] + ny * o), (b[0] + nx * o, b[1] + ny * o), .065, yellow, .92, worn)

    def dashes(pts, off, on, gap, c, hw=.06):
        for a, b in zip(pts, pts[1:]):
            l = math.hypot(b[0] - a[0], b[1] - a[1]); tx, ty = (b[0] - a[0]) / l, (b[1] - a[1]) / l; s = 2.
            while s + on < l:
                stroke((a[0] + tx * s - ty * off, a[1] + ty * s + tx * off), (a[0] + tx * (s + on) - ty * off, a[1] + ty * (s + on) + tx * off), hw, c, .9, worn)
                s += on + gap
    dashes(ROADS['state w'][0][1:], 0, 2.6, 4.4, white); dashes(ROADS['state e'][0][3:], 0, 2.6, 4.4, white)
    for o in (1.8, -1.8):
        dashes(ROADS['river w'][0], o, 2.6, 4.4, white); dashes(ROADS['river e'][0][1:], o, 2.6, 4.4, white)
    # crossings: thick bars, scuffed
    for a, b in ([(20.6, -40.4), (43., -40.8)], [(20.9, -59.), (19.5, -45.)], [(23.4, -61.), (47.4, -59.2)], [(44.6, -43.), (48.6, -56.4)], [(-32.9, -49.), (-33.05, -59.4)], [(-18.9, -59.4), (-18., -48.6)], [(-31., -61.4), (-20., -61.5)], [(-12.6, 68.6), (-26.8, 62.2)], [(-37.2, 69.2), (-37.5, 81.)], [(-34.8, 87.2), (-23.2, 90.)], [(-15.2, 87.8), (-11., 77.2)]):
        l = math.hypot(b[0] - a[0], b[1] - a[1]); tx, ty = (b[0] - a[0]) / l, (b[1] - a[1]) / l; s = .35
        while s < l - .3:
            c = (a[0] + tx * s, a[1] + ty * s)
            stroke((c[0] - -ty * 1.45, c[1] - tx * 1.45), (c[0] + -ty * 1.45, c[1] + tx * 1.45), .29, white, .92, worn * ins)
            s += 1.18
    # parking places
    def ticks(sd):
        s0 = 0
        for a, b in zip(g, g[1:]):
            l = math.hypot(b[0] - a[0], b[1] - a[1]); tx, ty = (b[0] - a[0]) / l, (b[1] - a[1]) / l
            s = (-s0) % 6.6
            while s < l:
                q = s0 + s
                if 26 < q < 126:
                    o = (a[0] + tx * s, a[1] + ty * s); e, f = 6.0 * sd, 3.9 * sd
                    stroke((o[0] - ty * f, o[1] + tx * f), (o[0] - ty * e, o[1] + tx * e), .05, white, .7, worn)
                s += 6.6
            s0 += l
    ticks(1); ticks(-1)
    for i in range(11):
        xx = -62.4 + i * 2.75
        for y0, y1 in ((-8.6, -3.6), (4.2, 9.2)):
            stroke((xx, y0), (xx, y1), .05, white, .75, worn)
    ox, oy, a0 = 12., 52., 2.63
    for i in range(10):
        for w0, w1 in ((-8.6, -3.8), (3.8, 8.6)):
            uu = -11.4 + i * 2.8
            f = lambda u, w: (ox - math.sin(a0) * u + math.cos(a0) * w, oy + math.cos(a0) * u + math.sin(a0) * w)
            stroke(f(uu, w0), f(uu, w1), .05, white, .7, worn)
    # iron covers
    for cx, cy in ((24.4, -12.), (17.2, 2.6), (8.6, 14.8), (-1.6, 38.2), (28.6, -31.), (31.6, -50.), (10., -52.), (-6., -55.8), (-40., -53.), (-22., 73.), (-9., 53.), (36., -55.), (-44., 76.5)):
        w = win((cx,), (cy,), .7)
        if w:
            d = np.hypot(X[w] - cx, Y[w] - cy)
            m = cov(d - .52)[..., None]; C[w] = C[w] * (1 - m) + A((.085, .082, .08)) * m
            m = cov(d - .36)[..., None]; q = (.034 + .02 * ((np.floor(X[w] / .1) + np.floor(Y[w] / .1)) % 2))[..., None]; C[w] = C[w] * (1 - m) + q * A((1., .95, .9)) * m
            R[w] = np.where(d < .5, .5, R[w])
    # worn earth in the beds, turf in the dog run, soil round the street trees
    for b in beds:
        lay(cov(poly_sdf(X, Y, b)), (.05, .045, .025))
    k = cov(poly_sdf(X, Y, dog)); q = (.75 + .6 * (n2 - .5) * 2 + .5 * (n3 - .5) * 2)
    bare = np.clip((n1 - .5) * 7, 0, 1)[..., None]
    lay(k, (q[..., None] * A((.075, .115, .03))) * (1 - bare) + q[..., None] * A((.19, .145, .09)) * bare)
    R[...] = R * (1 - k) + .95 * k
    for tx, ty in trees:
        w = win((tx,), (ty,), 1.2)
        if w and not any(poly_sdf(np.array([[tx]], np.float32), np.array([[ty]], np.float32), b)[0, 0] < 0 for b in beds):
            m = cov(np.maximum(np.abs(X[w] - tx), np.abs(Y[w] - ty)) - .8)[..., None]
            C[w] = C[w] * (1 - m) + (A((.045, .034, .022)) * (.6 + .8 * n3[w])[..., None]) * m
    # where feet and tyres keep the snow off
    walk = np.minimum(np.maximum(band, 0) * 0 + 1, 1)
    S[...] = 1 - .85 * np.exp(-((side_d - .95) / .45) ** 2) * ins - .85 * np.exp(-((side_d - 2.75) / .45) ** 2) * ins
    S[...] = np.where(cov(band + .25) > .5, .35, S) * walk
    return np.clip(C, 0, 1), np.stack([np.clip(R, 0, 1), np.clip(P, 0, 1), np.clip(S, 0, 1)], -1)


if __name__ == '__main__':
    import json, os, sys, time
    import OpenImageIO as oi
    here = os.path.dirname(os.path.abspath(__file__))
    plan = json.load(open(os.path.join(here, 'map/plan.json')))
    ok = lambda p: -35 < sum(q[0] for q in p) / len(p) < 25 and -45 < sum(q[1] for q in p) / len(p) < 60
    beds = [[tuple(q) for q in a['pts']] for a in plan['areas'] if a['kind'] == 'garden' and ok(a['pts'])]
    dog = [tuple(q) for q in next(a for a in plan['areas'] if a['kind'] == 'dog_park')['pts']]
    t0 = time.time()
    C, R = draw(beds, dog, [t for t in plan['trees'] if -45 < t[0] < 45 and -60 < t[1] < 100])
    os.makedirs(os.path.join(here, 'build'), exist_ok=True)

    def save(path, a):
        b = oi.ImageBuf(np.ascontiguousarray((np.flipud(a) * 255 + .5).astype(np.uint8)))
        b.write(path)
    enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
    save(os.path.join(here, 'build/ground-color.png'), enc(C)); save(os.path.join(here, 'build/ground-surface.png'), R)
    print('ground drawn', C.shape, round(time.time() - t0, 1), 's')
