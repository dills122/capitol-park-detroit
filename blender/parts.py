"""Renders the empty city's light in parts, so the live painting can mix any hour of any day.

  blender -b build/summer.blend --python-exit-code 1 -P parts.py -- view summer 1,2,4 [samples] [width] [parts, such as s0,s1]

For each piece, in build/parts/<season>-<view>-<size>-<i>-<j>:
  a  sky light from three sides at once: from overhead in red, sunset side in green, sunrise side in blue (plus surface color, direction, distance)
  b  sky light from the south in red, street lamps in green, shop windows in blue
  w  every room lit
  t  which room, and which far window, each pixel shows
  s0 to s5  sunlight after it has bounced once or more, for six places of the sun, each in its true color (whole picture only)

A season with -wet after it (summer-wet) is the same city after rain, puddles and all. It needs only a, b and w.
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy
import scene

SIDES = (300., 60., 180.)               # bearings the three low sky lights come from: summer sunset, sunrise, south
SUNS = ((75, 18), (112, 40), (178, 62), (178, 26), (245, 45), (285, 18))      # one white sun at a time: colored suns can share a picture, but red brick hardly returns a blue one
GREEN, BLUE = (0, 1, 0), (0, 0, 1)


def dome(pick):
    """Sky that shines in red, green, blue from different sides. pick: which of (up, A, B, C) goes to r, g, b."""
    w = bpy.data.worlds.get('parts') or bpy.data.worlds.new('parts'); w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N, ln = t.nodes.new, t.links.new
    def m(op, a, b=0.):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b)):
            ln(v, n.inputs[i]) if hasattr(v, 'is_output') else setattr(n.inputs[i], 'default_value', v)
        return n.outputs[0]
    co = N('ShaderNodeTexCoord'); s = N('ShaderNodeSeparateXYZ'); ln(co.outputs['Generated'], s.inputs[0]); x, y, z = s.outputs; up = m('MAXIMUM', z, 0.); flat = m('MAXIMUM', m('SQRT', m('ADD', m('MULTIPLY', x, x), m('MULTIPLY', y, y))), 1e-4); g = []
    for b in SIDES:
        a = math.radians(b); c = m('DIVIDE', m('ADD', m('MULTIPLY', x, math.sin(a)), m('MULTIPLY', y, math.cos(a))), flat); c = m('MAXIMUM', m('ADD', c, .5), 0.); g.append(m('MULTIPLY', c, c))
    all_ = m('ADD', m('ADD', g[0], g[1]), g[2]); lobes = [up] + [m('MULTIPLY', m('DIVIDE', q, all_), m('SUBTRACT', 1., up)) for q in g]
    c = N('ShaderNodeCombineXYZ'); [ln(lobes[k], c.inputs[i]) for i, k in enumerate(pick) if k is not None]; bg = N('ShaderNodeBackground'); ln(c.outputs[0], bg.inputs[0]); o = N('ShaderNodeOutputWorld'); ln(bg.outputs[0], o.inputs[0]); return w


KIND = lambda o: 'shop' if o.data.name.startswith('shop') else 'street'


def state(part, wet=False):
    """Set the scene's switches for one part. Everything not named is off."""
    sc = bpy.context.scene; knobs = dict(night=0., street=0., all=0., pure=0., dayglow=0., roomday=0., farlit=0.); knobs.update(dict(snow=1., wet=.3) if os.path.basename(bpy.data.filepath).startswith('winter') else {}); knobs.update(dict(wet=1.) if wet else {}); sc.world = dome((None, None, None)); lamps = bpy.data.collections['lights'].objects
    for o in lamps:
        o.hide_render = True
    for o in bpy.data.objects:
        if o.name.startswith('part sun'):
            o.hide_render = True
        if o.name.startswith('ground/signals.glow'):
            o.hide_render = True
    bpy.data.objects['sun'].hide_render = True
    if part == 'a':
        sc.world = dome((0, 1, 2))
    elif part == 'b':
        sc.world = dome((3, None, None)); knobs.update(street=1., pure=1.)
        for o in lamps:
            o.hide_render = False; o.data.color = BLUE if KIND(o) == 'shop' else GREEN; o.data.energy = o.data.get('full') or o.data.energy; o.data['full'] = o.data.energy
    elif part == 'w':
        knobs.update(night=1., all=1., farlit=1.)
    elif part[0] == 's':
        (az, el), n = SUNS[int(part[1])], 'part sun'; o = bpy.data.objects.get(n)
        if not o:
            L = bpy.data.lights.new(n, 'SUN'); L.angle = math.radians(.6); o = bpy.data.objects.new(n, L); sc.collection.objects.link(o)
        o.data.energy = math.pi; o.rotation_euler = (math.radians(90 - el), 0, math.radians(180 - az)); o.hide_render = False
    tag = part == 't'
    for m in bpy.data.materials:
        if tag and m.node_tree and 'tag' not in m.node_tree.nodes:      # everything without a number is black there, or numbers would shine on it
            t = m.node_tree; e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (0, 0, 0, 1); o = t.nodes.new('ShaderNodeOutputMaterial'); o.name = 'tag'; t.links.new(e.outputs[0], o.inputs['Surface'])
        for n in m.node_tree.nodes if m.node_tree else ():
            if n.label.startswith('knob:') and n.label[5:] in knobs:
                n.outputs[0].default_value = knobs[n.label[5:]]
            if n.type == 'OUTPUT_MATERIAL' and 'tag' in m.node_tree.nodes:
                n.is_active_output = (n.name == 'tag') == tag
    y = sc.cycles; y.use_denoising = not tag; y.pixel_filter_type = 'BOX' if tag else 'BLACKMAN_HARRIS'; y.filter_width = .01 if tag else 1.5; y.max_bounces = 0 if tag else 6; y.diffuse_bounces = y.glossy_bounces = y.transmission_bounces = 0 if tag else 3; y.use_adaptive_sampling = not tag and part[0] != 's'; y.use_denoising = not tag and part[0] != 's'


def go(view, season, sizes, samples, width, only=''):
    d = f'{HERE}/build/parts'; os.makedirs(d, exist_ok=True); sizes = [int(q) for q in sizes.split(',')]; sc = bpy.context.scene; W, H = width, width * 9 // 16
    for part in only.split(',') if only else ('a', 'b', 'w') if season.endswith('-wet') else ('a', 'b', 'w', 't', 's0', 's1', 's2', 's3', 's4', 's5'):
        ready = False
        for q in sizes:
            if part[0] == 's' and q > 1:
                continue
            for j in range(q):
                for i in range(q):
                    out = f'{d}/{season}-{view}-{q}-{i}-{j}{part}'
                    if os.path.exists(out + '.exr'):
                        continue
                    n = 1 if part == 't' else 256 if part[0] == 's' else max(16, samples // 2) if part == 'w' else samples; t0 = time.time(); half = 2 if part[0] == 's' else 1; sc.world = bpy.data.worlds['sky']
                    scene.setup('empty-noon', view, f'{W * q // half}x{H * q // half}' + (f'/{i},{j},{q},{q}' if q > 1 else ''), n, out); state(part, season.endswith('-wet'))
                    v = sc.view_layers[0]; v.use_pass_glossy_color = v.use_pass_diffuse_indirect = True
                    bpy.ops.render.render(write_still=True); print('part', part, q, i, j, round(time.time() - t0, 1), 's', flush=True)


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]; go(a[0], a[1], a[2], int(a[3]) if len(a) > 3 else 48, int(a[4]) if len(a) > 4 else 2560, a[5] if len(a) > 5 else '')
