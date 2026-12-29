"""Build the scene, or render a built one.

  blender -b --factory-startup -P scene.py -- build summer
  blender -b build/summer.blend -P scene.py -- render dusk stott 1920x1080 64 build/dusk
"""
import datetime as dt
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
from kit import Mesh, area, ccw, inside, instance, lin, rnd

LAT, LON = 42.3330, -83.0494


def sun(when):
    """Bearing (clockwise from north) and height of the sun, in degrees."""
    t = dt.datetime.fromisoformat(when).astimezone(dt.timezone.utc); d = (t - dt.datetime(2000, 1, 1, 12, tzinfo=dt.timezone.utc)).total_seconds() / 86400
    g, q = math.radians(357.529 + .98560028 * d), 280.459 + .98564736 * d
    L, e = math.radians(q + 1.915 * math.sin(g) + .02 * math.sin(2 * g)), math.radians(23.439 - 4e-7 * d)
    ra, dec = math.atan2(math.cos(e) * math.sin(L), math.cos(L)), math.asin(math.sin(e) * math.sin(L))
    h = math.radians((18.697374558 + 24.06570982441908 * d) * 15 + LON) - ra; la = math.radians(LAT)
    alt = math.asin(math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(h))
    return (math.degrees(math.atan2(-math.sin(h), math.tan(dec) * math.cos(la) - math.sin(la) * math.cos(h))) % 360, math.degrees(alt))


LOOKS = {   # when, sunlight, sky, cloud cover, night lights, how many far windows lit, wet streets, snow
    'noon': dict(season='summer', when='2026-06-20T11:30:00-04:00', sun=38., sky=1., cloud=.42, night=0., farlit=0., wet=0.),
    'golden': dict(season='summer', when='2026-06-20T18:50:00-04:00', sun=20., sky=1., cloud=.45, cloudlight=(2.1, 1.6, 1.15), night=.10, farlit=.08, wet=0.),
    'dusk': dict(season='summer', when='2026-06-20T21:28:00-04:00', sun=0., sky=1., cloud=.5, cloudlight=(1.35, 1.0, 1.05), night=1., farlit=.12, wet=0.),
    'rain': dict(season='summer', when='2026-06-20T21:34:00-04:00', sun=0., sky=1., cloud=.62, cloudlight=(1.2, 1.0, 1.1), night=1., farlit=.14, wet=1.),
    'autumn': dict(season='autumn', when='2026-10-18T12:20:00-04:00', sun=32., sky=1., cloud=.3, night=0., farlit=0., wet=0.),
    'snow': dict(season='winter', when='2026-12-28T17:20:00-05:00', sun=0., sky=1.5, cloud=.9, cloudlight=(1., 1., 1.08), night=1., farlit=.16, wet=.3, snow=1.)}
CAMS = {    # stand, look at, width of view in degrees, vertical shift
    'stott': ((52.4, -60.1, 58), (-18, 6, 14.5), 78, 0),
    'upright': ((52.4, -60.1, 58), (-24, 11, 46), 80, -.20),
    'a': ((52.4, -60.1, 58), (-24, 11, 47), 74, -.19), 'b': ((52.4, -60.1, 74), (-22, 10, 12), 66, 0), 'c': ((52.4, -60.1, 58), (-27, 10, 24), 64, 0), 'd': ((52.4, -60.1, 38), (-24, 12, 26), 70, -.03), 'e': ((50.2, -63.4, 58), (-22, 14, 30), 70, -.10), 'f': ((52.4, -60.1, 66), (-26, 14, 40), 68, -.14),
    'view': ((52.4, -60.1, 43), (-25, 10.8, 28.5), 73, -.045), 'spot': ((-10, -12, 14), (-36, 9, 2.5), 34, 0),
    'park': ((52.4, -60.1, 43), (-19, 22, 4), 21, 0), 'tables': ((52.4, -60.1, 43), (22.5, 3, 1.5), 13, 0),
    'close': ((52.4, -60.1, 58), (-20, 14, 12), 46, 0),
    'farwell': ((-32.3, 24, 14.5), (27, 5.5, 6.), 50, 0),
    'down': ((-8, 4, 190), (-8, 4.01, 0), 52, 0)}


def build(season):
    t0 = time.time()
    import buildings, ground, mats, plants, street
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene; root = sc.collection
    col = lambda n: (lambda c: (root.children.link(c), c)[1])(bpy.data.collections.new(n))
    plan = json.load(open(f'{HERE}/map/plan.json')); far = json.load(open(f'{HERE}/map/far.json'))
    im = bpy.data.images.load(f'{HERE}/build/ground-color.png'); ro = bpy.data.images.load(f'{HERE}/build/ground-surface.png'); ro.colorspace_settings.name = 'Non-Color'
    G = dict(col=im, rough=ro, rect=(ground.X0, ground.Y0, ground.X1 - ground.X0, ground.Y1 - ground.Y0)); K = mats.make(G)
    M = Mesh(); buildings.all_buildings(M, plan, far)
    buildings.outskirts(M, [(sum(p[0] for p in b['pts']) / len(b['pts']), sum(p[1] for p in b['pts']) / len(b['pts'])) for b in far + plan['buildings']]); print('buildings', round(time.time() - t0, 1)); M.build(K, col('buildings'))
    M = Mesh(); M.obj = 'ground/plan'; M.poly('ground', [(ground.X0, ground.Y0), (ground.X1, ground.Y0), (ground.X1, ground.Y1), (ground.X0, ground.Y1)], 0, '#808080')
    M.obj = 'ground/beyond'; M.poly('roof', [(-9000, -9000), (9000, -9000), (9000, 9000), (-9000, 9000)], -.06, '#6e6a63')
    people, spots = street.furnish(M, season); ok = lambda p: -35 < sum(q[0] for q in p) / len(p) < 25 and -45 < sum(q[1] for q in p) / len(p) < 60
    beds = [[tuple(q) for q in a['pts']] for a in plan['areas'] if a['kind'] == 'garden' and ok(a['pts'])]; dog = [tuple(q) for q in next(a for a in plan['areas'] if a['kind'] == 'dog_park')['pts']]
    street.fence(M, dog); M.obj = 'park/planting beds'
    for b in beds:
        p = ccw(b)
        for i in range(len(p)):
            q, r = p[i], p[(i + 1) % len(p)]
            if math.dist(q, r) > .05:
                from kit import wall
                F, l = wall(q, r); M.box('stone', F, 0, l, 0, .48, -.3, .03, '#bdb3a2', 'd')
        M.poly('soil', p, .4, '#3c3122')
    M.build(K, col('square')); people.build(K, col('people')); print('street', round(time.time() - t0, 1))
    # plants: a few grown originals, many copies
    src = col('originals'); src.hide_render = src.hide_viewport = True; put = col('plants')
    T = [plants.tree(11 + i, h, r, season, f'tree{i}').build(K, src)[f'tree{i}'] for i, (h, r) in enumerate(((8.4, 2.9), (9.6, 3.3), (7.4, 2.5), (10.6, 3.5), (6.2, 2.0)))]
    if season == 'winter':
        T = [plants.tree(11 + i, h, r, season, f'tree{i}', True).build(K, src)[f'tree{i}'] for i, (h, r) in enumerate(((8.4, 2.9), (9.6, 3.3), (7.4, 2.5), (10.6, 3.5), (6.2, 2.0)))]
    GR = [plants.tall_grass(31 + i, season, f'grass{i}').build(K, src)[f'grass{i}'] for i in range(4)]; SH = [plants.shrub(51 + i, season, f'shrub{i}', .5, i > 2).build(K, src)[f'shrub{i}'] for i in range(8)]
    n = 0; spots_t = []
    for x, y in plan['trees']:
        if -45 < x < 45 and -60 < y < 100 and math.hypot(x + 1, y - 6.4) > 3:
            instance(put, T[3 if x < -28 and n % 2 else [0, 1, 2, 0, 3][int(rnd('t', n) * 5)]], f'tree {n}', x, y, 0, rnd('r', n) * 6.28, .86 + .3 * rnd('s', n)); spots_t.append((x, y)); n += 1
        elif 45 <= math.hypot(x, y) < 330:
            instance(put, T[n % 4], f'tree {n}', x, y, 0, rnd('r', n) * 6.28, 1. + .3 * rnd('s', n)); n += 1
    for i, b in enumerate(beds):                         # young trees and grasses, thick as in the 2026 photo
        xs, ys = [p[0] for p in b], [p[1] for p in b]; A = abs(area(b))
        for j in range(int(A * 3.6)):
            x, y = min(xs) + (max(xs) - min(xs)) * rnd(i, j, 'x'), min(ys) + (max(ys) - min(ys)) * rnd(i, j, 'y')
            if inside(b, x, y):
                k = rnd(i, j, 'k'); s, nm = (GR, 'grass') if k < .62 else (SH, 'shrub'); instance(put, s[int(rnd(i, j, 'w') * len(s))], nm, x, y, .38, rnd(i, j, 'r') * 6.28, .7 + .5 * rnd(i, j, 's'))
        for j in range(int(A / 11)):
            x, y = min(xs) + (max(xs) - min(xs)) * rnd(i, j, 'tx'), min(ys) + (max(ys) - min(ys)) * rnd(i, j, 'ty')
            if inside(b, x, y) and min(math.dist((x, y), q) for q in spots_t) > 2.4:
                instance(put, T[4], 'young tree', x, y, .38, rnd(i, j, 'tr') * 6.28, .62 + .35 * rnd(i, j, 'ts')); spots_t.append((x, y))
    for j, (x, y, z, s, f) in enumerate(spots):
        for q in range(2 if s < .8 else 1):
            instance(put, SH[(j + q) % 8 if f else j % 3], 'planter', x + (rnd(j, q) - .5) * .5, y + (rnd(q, j) - .5) * .5, z - .1, rnd(j, q, 'r') * 6.28, s * (.8 + .5 * rnd(j, q, 's')))
    cc, moving, have = col('cars'), col('traffic'), {}
    for i, (x, y, d, kind, c, on) in enumerate(street.cars(.3 if season == 'winter' else .1)):
        k = (kind, c, on)
        if k not in have:
            m = street.car(kind, c, on); m.obj = '-'.join(map(str, k)); g = m.g; m.g = {(m.obj, mt): v for (_, mt), v in g.items()}; have[k] = m.build(K, src)[m.obj]
        instance(moving if on else cc, have[k], f'car {i}', x, y, 0, d)
        if on:
            for s in (-1, 1):
                L = bpy.data.lights.new('headlight', 'SPOT'); L.energy, L.color, L.spot_size, L.spot_blend, L.shadow_soft_size = 900, (1, .93, .82), 1.15, .7, .06; o = bpy.data.objects.new('headlight', L)
                o.location = (x + math.cos(d) * 2.4 - math.sin(d) * s * .62, y + math.sin(d) * 2.4 + math.cos(d) * s * .62, .68); o.rotation_euler = (math.radians(83), 0, d - math.pi / 2); moving.objects.link(o)
    print('plants and cars', round(time.time() - t0, 1))
    li = col('lights')
    def light(kind, loc, watts, c, size, name, rot=None, shape=None):
        L = bpy.data.lights.new(name, kind); L.energy, L.color = watts, c
        if kind == 'AREA':
            L.shape, L.size, L.size_y, L.spread = 'RECTANGLE', shape[0], shape[1], 2.4
        else:
            L.shadow_soft_size = size
        o = bpy.data.objects.new(name, L); o.location = loc; li.objects.link(o)
        if rot:
            o.rotation_euler = rot
        o.visible_camera = False
    for x, y, z, k in street.LAMPS:
        light('POINT', (x, y, z), 380 * k, (1, .78, .52), .2, 'lamp')
    for x, y, z, k in street.SMALL:
        light('POINT', (x, y, z), 26 * k, (1, .68, .36), .12, 'small')
    for x, y, z, nx, ny, w, k in buildings.SPILL:
        if math.hypot(x + 5, y - 10) < 95:
            light('AREA', (x, y, z), 80 * k, (1, .75, .48), 0, 'shop', (math.radians(62), 0, math.atan2(ny, nx) + math.pi / 2), (w, 1.6))
    for i in range(7):                                  # small uplights washing the Farwell
        light('SPOT', (-33.3, 12.6 + i * 5.3, 10.2), 260, (1, .72, .44), .1, 'uplight', (math.radians(172), 0, -math.pi / 2)); bpy.data.lights[-1].spot_size = 1.5
    # sky
    w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N = t.nodes.new; ln = t.links.new
    sky = N('ShaderNodeTexSky'); sky.name = 'sky'; sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False
    co = N('ShaderNodeTexCoord'); sep = N('ShaderNodeSeparateXYZ'); ln(co.outputs['Generated'], sep.inputs[0])
    m = lambda op, a, b: (lambda n: ([(ln(v, n.inputs[i]) if hasattr(v, 'is_output') else setattr(n.inputs[i], 'default_value', v)) for i, v in enumerate((a, b))], setattr(n, 'operation', op), n.outputs[0])[2])(N('ShaderNodeMath'))
    z = m('ADD', m('MAXIMUM', sep.outputs[2], 0.), .11); cb = N('ShaderNodeCombineXYZ'); ln(m('DIVIDE', sep.outputs[0], z), cb.inputs[0]); ln(m('DIVIDE', sep.outputs[1], z), cb.inputs[1])
    no = N('ShaderNodeTexNoise'); ln(cb.outputs[0], no.inputs['Vector']); no.inputs['Scale'].default_value = .62; no.inputs['Detail'].default_value = 7; no.inputs['Roughness'].default_value = .57; no.inputs['Distortion'].default_value = .35
    mr = N('ShaderNodeMapRange'); mr.name = 'cover'; mr.interpolation_type = 'SMOOTHSTEP'; ln(no.outputs['Fac'], mr.inputs['Value'])
    cl = N('ShaderNodeMix'); cl.data_type = 'RGBA'; cl.name = 'cloud'; ln(mr.outputs[0], cl.inputs[0]); ln(sky.outputs[0], cl.inputs[6]); bg = N('ShaderNodeBackground'); bg.name = 'bg'
    bw = N('ShaderNodeRGBToBW'); ln(sky.outputs[0], bw.inputs[0]); lit = N('ShaderNodeVectorMath'); lit.operation = 'SCALE'; lit.name = 'lit cloud'; ln(bw.outputs[0], lit.inputs['Scale']); ln(lit.outputs[0], cl.inputs[7])
    ln(cl.outputs[2], bg.inputs[0]); o = N('ShaderNodeOutputWorld'); ln(bg.outputs[0], o.inputs[0])
    S = bpy.data.lights.new('sun', 'SUN'); S.angle = math.radians(.6); so = bpy.data.objects.new('sun', S); root.objects.link(so)
    c = bpy.data.cameras.new('camera'); c.clip_end = 4000; c.clip_start = .3; ob = bpy.data.objects.new('camera', c); root.objects.link(ob); sc.camera = ob
    # what the live painting needs to know about the place
    json.dump(dict(rooms=buildings.ROOMS, signals=street.SIGNALS, seats=street.SEATS, lamps=street.LAMPS, small=street.SMALL, trees=spots_t, beds=beds, dogrun=dog), open(f'{HERE}/build/{season}-place.json', 'w'))
    K['leaf'].pass_index = 1
    for o in bpy.data.objects:
        o.pass_index = 2 if o.name.startswith('lamps/strings.glow') else 0
    # remember which value nodes are which, so a saved scene can still be turned from day to night
    for name, nodes in mats.KNOBS.items():
        for q in nodes:
            q.label = f'knob:{name}'
    print('faces', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.name in root.all_objects), 'objects', len(bpy.data.objects))
    bpy.ops.wm.save_as_mainfile(filepath=f'{HERE}/build/{season}.blend', compress=False); print('saved', round(time.time() - t0, 1), 's')


def setup(look, cam, res, samples, out, engine_noise=.02):
    empty = look.startswith('empty-'); look = look.removeprefix('empty-')      # no people, no moving cars: the live painting adds those
    for n in ('people', 'traffic'):
        bpy.data.collections[n].hide_render = empty
    res, _, part = str(res).partition('/') if isinstance(res, str) else (res, '', '')
    look, _, clock = look.partition('@'); s = dict(LOOKS[look]); s['street'] = s['night']; s.update({'all': 0., 'pure': 0., 'dayglow': 1.}); s['when'] = s['when'][:11] + clock + s['when'][16:] if clock else s['when']; sc = bpy.context.scene; az, el = sun(s['when']); print('sun', round(az), round(el, 1))
    for m in bpy.data.materials:
        for n in m.node_tree.nodes if m.node_tree else ():
            if n.label.startswith('knob:') and n.label[5:] in s:
                n.outputs[0].default_value = s[n.label[5:]]
            elif n.label == 'knob:roomday':
                n.outputs[0].default_value = .5 if s['night'] < .5 else .04
    k = s['night']
    for o in bpy.data.collections['lights'].objects:
        o.hide_render = k < .05
    done = set()
    for o in list(bpy.data.collections['lights'].objects) + [q for q in bpy.data.collections['traffic'].objects if q.type == 'LIGHT']:
        if o.data.name not in done:
            done.add(o.data.name); e = o.data.get('full') or o.data.energy; o.data['full'] = e; o.data.energy = e * max(k, .0); o.hide_render = k < .05
    w = sc.world.node_tree.nodes; sky = w['sky']; sky.sun_elevation = math.radians(max(el, -4.5)); sky.sun_rotation = math.radians(az)
    c = s['cloud']; w['cover'].inputs['From Min'].default_value = .72 - .5 * c; w['cover'].inputs['From Max'].default_value = .9 - .42 * c; w['cover'].inputs['To Max'].default_value = .86
    w['bg'].inputs[1].default_value = s['sky']; w['lit cloud'].inputs[0].default_value = s.get('cloudlight', (2.3, 2.3, 2.4))
    S = bpy.data.objects['sun']; S.data.energy = s['sun']; S.hide_render = s['sun'] <= 0; S.rotation_euler = (math.radians(90 - el), 0, math.radians(180 - az)); S.data.color = (1, .95, .87) if el > 25 else (1, .62, .32) if el < 14 else (1, .88, .74)
    p, q, fov, sh = CAMS[cam]; from mathutils import Vector
    ob = sc.camera; ob.location = p; ob.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); ob.data.angle = math.radians(fov); ob.data.shift_y = sh
    bpy.context.view_layer.update(); json.dump(dict(turn=[list(v) for v in ob.matrix_world.to_3x3()], tan=math.tan(ob.data.angle / 2), shift=sh), open(out + '.json', 'w'))
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = res = tuple(map(int, res.split('x'))) if isinstance(res, str) else res; r.use_border = r.use_crop_to_border = bool(part)
    if part:                                        # one piece of a bigger picture: column,row,columns,rows from the top left
        i, j, nx, ny = map(int, part.split(',')); r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = i / nx, (i + 1) / nx, 1 - (j + 1) / ny, 1 - j / ny
    r.resolution_percentage = 100; r.film_transparent = False; r.use_persistent_data = True
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
    for d in pr.devices:
        d.use = d.type == 'METAL'
    y = sc.cycles; y.device = 'GPU'; y.samples = samples; y.use_adaptive_sampling = True; y.adaptive_threshold = engine_noise; y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    y.max_bounces, y.diffuse_bounces, y.glossy_bounces, y.transmission_bounces, y.transparent_max_bounces = 6, 3, 3, 3, 10; y.sample_clamp_indirect = 6.; y.sample_clamp_direct = 0; y.use_light_tree = True; y.caustics_reflective = y.caustics_refractive = False; y.blur_glossy = .6
    v = sc.view_layers[0]; v.use_pass_z = v.use_pass_normal = v.use_pass_diffuse_color = v.use_pass_material_index = v.use_pass_object_index = True
    r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '16'; r.filepath = os.path.abspath(out); r.use_file_extension = True


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    if a[0] == 'build':
        build(a[1])
    else:
        i = 1
        while i + 5 <= len(a):      # any number of pictures from one loaded scene
            look, cam, res, n, out = a[i:i + 5]; i += 5; t0 = time.time(); setup(look, cam, res, int(n), out); bpy.ops.render.render(write_still=True); print('rendered', out, round(time.time() - t0, 1), 's', flush=True)
