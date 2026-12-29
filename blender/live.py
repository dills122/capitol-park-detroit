"""What the live painting needs besides pictures: the light at street level, where people can walk, and the cars.

  blender -b build/summer.blend --python-exit-code 1 -P live.py -- light a         (light on a person's front, back, sides and top, every metre; a, b, s0 to s5 as in parts.py)
  blender -b build/summer.blend --python-exit-code 1 -P live.py -- ground          (what is in the way, every 25 cm)
  blender -b --factory-startup --python-exit-code 1 -P live.py -- cars
  blender -b build/summer.blend --python-exit-code 1 -P live.py -- shadows         (what blocks the sun)
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); OUT = f'{HERE}/../live/data'; os.makedirs(OUT, exist_ok=True)
import bpy
import numpy as np

SEASON = os.path.basename(bpy.data.filepath).removesuffix('.blend')
if SEASON in ('autumn', 'winter'):            # what differs from summer goes in a folder of its own
    OUT += '/' + SEASON; os.makedirs(OUT, exist_ok=True)
X0, Y0, NX, NY = -64, -62, 125, 155         # metres; one probe each
DIRS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1))


def light(part, samples=160, z=1.15):
    import parts, scene
    scene.setup('empty-noon', 'view', (64, 36), 1, '/tmp/x'); parts.state(part); sc = bpy.context.scene; s = .03; V, F, U = [], [], []
    for d, n in enumerate(DIRS):
        t = (0, 1, 0) if n[0] else (1, 0, 0); b = (n[1] * t[2] - n[2] * t[1], n[2] * t[0] - n[0] * t[2], n[0] * t[1] - n[1] * t[0])
        for j in range(NY):
            for i in range(NX):
                p = (X0 + i + n[0] * .02, Y0 + j + n[1] * .02, z + n[2] * .02); k = len(V)
                for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    V.append(tuple(p[q] + s * (u * t[q] + v * b[q]) for q in range(3))); U.append(((d * NX + i + .5 + .5 * u) / (5 * NX), (j + .5 + .5 * v) / NY))
                F.append((k, k + 1, k + 2, k + 3))
    me = bpy.data.meshes.new('probes'); me.from_pydata(V, [], F); uv = me.uv_layers.new(); uv.data.foreach_set('uv', np.array(U, np.float32)[np.array(F).ravel()].ravel()); me.update()
    n = np.zeros(len(F) * 3); me.polygons.foreach_get('normal', n); n = n.reshape(-1, 3); print('facing right', all(np.dot(n[d * NX * NY], DIRS[d]) > .9 for d in range(5)))
    o = bpy.data.objects.new('probes', me); sc.collection.objects.link(o); o.visible_diffuse = o.visible_glossy = o.visible_transmission = o.visible_shadow = o.visible_volume_scatter = False
    im = bpy.data.images.new('probes', 5 * NX, NY, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; m = bpy.data.materials.new('probe'); m.use_nodes = True; q = m.node_tree.nodes.new('ShaderNodeTexImage'); q.image = im; m.node_tree.nodes.active = q; me.materials.append(m)
    bpy.context.view_layer.objects.active = o; o.select_set(True); c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_denoising = False; c.use_adaptive_sampling = False; c.sample_clamp_indirect = 4; sc.render.bake.margin = 0
    t0 = time.time(); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'INDIRECT'} if part[0] == 's' else {'DIRECT', 'INDIRECT'}, margin=0); a = np.array(im.pixels[:], np.float32).reshape(NY, 5, NX, 4)[..., :3].transpose(1, 0, 2, 3)
    bad = a.sum((0, 3)) < 1e-5                            # inside walls: borrow from next door
    for _ in range(6):
        w = np.pad((~bad).astype(np.float32), 1); s_ = sum(np.pad(np.where(bad[None, ..., None], 0, a), ((0, 0), (1, 1), (1, 1), (0, 0)))[:, 1 + dy:1 + dy + NY, 1 + dx:1 + dx + NX] for dy in (-1, 0, 1) for dx in (-1, 0, 1)); k = sum(w[1 + dy:1 + dy + NY, 1 + dx:1 + dx + NX] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        a = np.where((bad & (k > 0))[None, ..., None], s_ / np.maximum(k, 1)[None, ..., None], a); bad &= k == 0
    a.astype(np.float16).tofile(f'{OUT}/light-{part}.bin'); json.dump(dict(x0=X0, y0=Y0, nx=NX, ny=NY), open(f'{OUT}/light.json', 'w'))
    print('light', part, round(time.time() - t0, 1), 's; mean by side', a.mean((1, 2, 3)).round(4))


def ground(step=.25):
    import ground as G
    from kit import inside
    nx, ny = int((NX - 1) / step), int((NY - 1) / step); a = np.zeros((ny, nx), bool); t0 = time.time()
    for name in ('buildings', 'square', 'plants', 'cars'):
        for o in bpy.data.collections[name].objects:
            if o.type != 'MESH' or o.name.startswith('ground/'):
                continue
            me, w = o.data, np.array(o.matrix_world); v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
            if v[:, 0].max() < X0 or v[:, 0].min() > X0 + NX or v[:, 1].max() < Y0 or v[:, 1].min() > Y0 + NY or v[:, 2].min() > 1.9:
                continue
            me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); q = v[t.reshape(-1, 3)]; z = q[..., 2]; q = q[(z.min(1) < 1.9) & (z.max(1) > .28)]
            if not len(q):
                continue
            size = np.maximum(np.linalg.norm(q[:, 1] - q[:, 0], axis=1), np.linalg.norm(q[:, 2] - q[:, 0], axis=1)); n = np.clip(np.ceil(size / .11), 1, 700).astype(int)      # sprinkle points over every triangle, no two further apart than 11 cm
            for k in np.unique(n):
                i, j = np.mgrid[0:k + 1, 0:k + 1]; m = i + j <= k; u, vv = (i[m] / k).astype(np.float32), (j[m] / k).astype(np.float32); g = q[n == k]
                for part in np.array_split(g, max(1, len(g) * len(u) // 4000000)):
                    p = part[:, None, 0] + (part[:, None, 1] - part[:, None, 0]) * u[None, :, None] + (part[:, None, 2] - part[:, None, 0]) * vv[None, :, None]; p = p.reshape(-1, 3); p = p[(p[:, 2] > .28) & (p[:, 2] < 1.9)]
                    x, y = ((p[:, 0] - X0) / step).astype(int), ((p[:, 1] - Y0) / step).astype(int); ok = (p[:, 0] >= X0) & (p[:, 1] >= Y0) & (x < nx) & (y < ny); a[y[ok], x[ok]] = True
    Y, X = np.mgrid[0:ny, 0:nx]; X, Y = X0 + (X + .5) * step, Y0 + (Y + .5) * step
    P = json.load(open(f'{HERE}/build/{SEASON or "summer"}-place.json')); near = lambda x, y, r: np.hypot(X - x, Y - y) < r
    for x, y in P['trees']:
        a |= near(x, y, .32)
    for x, y, z, k in P['lamps']:
        if z < 5:
            a |= near(x, y, .25)
    for y in np.arange(-40, 58, 2.6):
        a |= near(-28.2, y, .16)
    d = P['dogrun']
    for p, q in zip(d, d[1:] + d[:1]):
        a |= G.seg(X, Y, p, q)[0] < .16 if math.dist(p, q) > .05 else False
    c = np.where(a, 1, np.where(G.road_sdf(X, Y) < -.05, 2, 0)).astype(np.uint8); c.tofile(f'{OUT}/ground.bin'); json.dump(dict(x0=X0, y0=Y0, step=step, nx=c.shape[1], ny=c.shape[0]), open(f'{OUT}/ground.json', 'w')); print('ground', c.shape, 'blocked', a.mean().round(3), round(time.time() - t0, 1), 's')


def cars():
    import street
    head, blob = {}, b''; body = (.123, .456, .789)
    for kind in ('sedan', 'suv', 'van', 'hatch'):
        M = street.car(kind, body, True); P, N, C = [], [], []
        for (_, mat), d in M.g.items():
            v = np.array(d['v'], np.float32); at = 0; tri, col, sm = [], [], []
            for n, c, s in zip(d['n'], d['c'], d['s']):
                f = d['i'][at:at + n]; at += n
                for q in range(1, n - 1):
                    tri.append((f[0], f[q], f[q + 1])); col.append(c); sm.append(s)
            t = np.array(tri); fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); vn = np.zeros_like(v)
            for q in range(3):
                np.add.at(vn, t[:, q], fn)
            nn = np.where(np.array(sm)[:, None, None], vn[t], fn[:, None, :]); nn = nn / np.maximum(np.linalg.norm(nn, axis=-1, keepdims=True), 1e-9)
            for c, tp, tn in zip(col, v[t], nn):
                paint = mat == 'carpaint' and abs(c[0] - .123) < 1e-3; k = {'carpaint': 1 if paint else 0, 'carglass': 2, 'chrome': 3, 'glow': 5 if c[0] > .9 else 4}.get(mat, 0); P.append(tp); N.append(tn); C.append((c, k))
        P, N = np.concatenate(P), np.concatenate(N); n = len(P); r = np.zeros(n, [('p', '<f4', 3), ('n', 'i1', 4), ('c', 'u1', 4)]); r['p'] = P; r['n'][:, :3] = (N * 127).round()
        for i, (c, k) in enumerate(C):
            r['c'][i * 3:i * 3 + 3] = [*(int(255 * min(1, max(0, q)) ** .5) for q in c), k]
        head[kind] = dict(start=len(blob) // 20, count=n); blob += r.tobytes()
    open(f'{OUT}/cars.bin', 'wb').write(blob); json.dump(head, open(f'{OUT}/cars.json', 'w')); print('cars', head, len(blob))


def shadows():
    """Everything that blocks the sun, small: walls and things as plain triangles, trees as five shapes and where each stands."""
    P = []; skip = {'glass', 'room', 'glow', 'soil', 'glassfar', 'ground', 'bark', 'leaf'}
    for name in ('buildings', 'square', 'cars'):
        for o in bpy.data.collections[name].objects:
            if o.type != 'MESH' or o.name.startswith('ground/'):
                continue
            me = o.data; w = np.array(o.matrix_world); v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]; me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); mi = np.zeros(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('material_index', mi)
            ok = np.array([m.name not in skip for m in me.materials])[mi]; q = v[t.reshape(-1, 3)[ok]]
            if not len(q):
                continue
            a = np.linalg.norm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]), axis=1) / 2; far = np.hypot(q[:, 0, 0] + 5, q[:, 0, 1] - 10); q = q[a > np.where(far < 75, .004, np.where(far < 200, .06, .5))]; P.append(q)
    # the ground by itself catches light but blocks none
    P = np.concatenate(P); u, ix = np.unique((P.reshape(-1, 3) / .02).round().astype(np.int32), axis=0, return_inverse=True); near = (abs(u) < 32000).all(1)
    v = u * .02; v.astype(np.float32).tofile(f'{OUT}/shade-v.bin'); ix.astype(np.uint32).tofile(f'{OUT}/shade-i.bin'); print('walls', len(P), 'triangles', len(u), 'corners')
    names, V, head = [], [], {}
    for k in range(5):
        for m in ('leaf', 'bark'):
            o = bpy.data.objects.get(f'tree{k}.{m}')
            if not o:                                     # bare in winter
                continue
            me = o.data; x = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', x); x = x.reshape(-1, 3); me.calc_loop_triangles(); t = np.zeros(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); q = x[t]; head[f'tree{k}.{m}'] = [sum(map(len, V)), len(q)]; V.append(q)
    np.concatenate(V).astype(np.float16).tofile(f'{OUT}/shade-trees.bin'); put = {}
    for o in bpy.data.collections['plants'].objects:
        n = o.data.name if o.type == 'MESH' else ''; key = next((h for h in head if n == h or n.startswith(h)), None)
        if key:
            put.setdefault(key, []).append([round(float(q), 3) for r in o.matrix_world.col for q in r[:3]])
    json.dump(dict(shapes=head, put=put), open(f'{OUT}/shade.json', 'w')); print('trees', {k: len(v) for k, v in put.items()}, sum(map(len, V)))


a = sys.argv[sys.argv.index('--') + 1:]; dict(light=light, ground=ground, cars=cars, shadows=shadows)[a[0]](*a[1:])
