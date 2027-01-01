# The exploded keyboard switch. Every part is a stack of rounded rectangles, a tube or a bent strip.
# python render.py OUT_DIR WIDTH HEIGHT SAMPLES FIRST LAST      frames 0-71 open the switch, 72-81 press the key
import sys, os, json, math
import numpy as np, bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../skills/y2k-visual-styles/scripts'))
from kit import *
out, W, H, spp, first, last = sys.argv[1], *map(int, sys.argv[2:7])
OPEN, PRESS = 72, 10
s = new_scene()

def ring(w, d, r, z, n=14):
    r = max(1e-4, min(r, w / 2 - 1e-4, d / 2 - 1e-4)); p = []
    for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n):
            a = math.radians(a0 + 90 * i / (n - 1)); p.append((cx * (w / 2 - r) + r * math.cos(a), cy * (d / 2 - r) + r * math.sin(a), z))
    return p
def loft(name, rings, m, cap=(True, True), dish=0):
    k = len(rings[0]); v = [q for r in rings for q in r]; f = []
    for j in range(len(rings) - 1):
        for i in range(k): a, b = j * k + i, j * k + (i + 1) % k; f.append((a, b, b + k, a + k))
    if cap[0]: f.append(tuple(range(k))[::-1])
    if cap[1]: f.append(tuple(range(len(v) - k, len(v))))
    return mesh(name, v, f, m)
def soft(w, d, r, z0, z1, b=.25, w1=None, d1=None, n=6):       # a solid block with rounded top and bottom edges
    w1, d1 = w1 or w, d1 or d; R = []
    for i in range(n + 1): a = math.pi / 2 * i / n; q = b * (1 - math.sin(a)); R.append(ring(w - 2 * q, d - 2 * q, max(r - q, .02), z0 + b * (1 - math.cos(a))))
    for i in range(n + 1): a = math.pi / 2 * i / n; q = b * (1 - math.cos(a)); R.append(ring(w1 - 2 * q, d1 - 2 * q, max(r - q, .02), z1 - b + b * math.sin(a)))
    return R
def tube(name, pts, r, m, k=12):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 5; c.use_fill_caps = True
    sp = c.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    c.materials.append(m); return link(bpy.data.objects.new(name, c))
def strip(name, pts, width, th, m):                              # a flat metal strip bent along pts (x, z)
    v, f = [], []
    for x, z in pts: v += [(x, -width / 2, z), (x, width / 2, z)]
    for i in range(len(pts) - 1): f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    o = mesh(name, v, f, m); q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = th; q.offset = 0; e = o.modifiers.new('b', 'BEVEL'); e.width = th * .35; e.segments = 3; return o

cap_m, cb = mat('cap', (.80, .028, .006), 0, .40, Subsurface_Weight=.12, Subsurface_Scale=.6, Coat_Weight=.15, Coat_Roughness=.3)
stem_m, _ = mat('stem', (.93, .60, .05), 0, .28, Subsurface_Weight=.15, Subsurface_Scale=.5)
clear, _ = mat('clear', (.90, .95, 1), 0, .09, Transmission_Weight=1, IOR=1.46)
milk, _ = mat('milk', (.05, .07, .16), 0, .32, Coat_Weight=.3, Coat_Roughness=.15)
gold, _ = mat('gold', (1, .66, .24), 1, .16)
steel, _ = mat('steel', (.9, .9, .92), 1, .14)
copper, _ = mat('copper', (.98, .48, .28), 1, .17)
# plastic is never perfectly flat: a very fine grain on the cap
t = cap_m.node_tree; n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; n.inputs['Detail'].default_value = 4; bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .05; bp.inputs['Distance'].default_value = .05
co = t.nodes.new('ShaderNodeTexCoord'); t.links.new(co.outputs['Object'], n.inputs['Vector']); t.links.new(n.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], cb.inputs['Normal'])

P = {}
def part(name, objs, lift, start, anchor):
    e = link(bpy.data.objects.new(name, None))
    for o in objs: o.parent = e
    P[name] = (e, lift, start, anchor)

# keycap: sides lean in, the top is scooped
R = [ring(17.2, 17.2, 1.6, 11.3), ring(18.0, 18.0, 2.0, 11.0), ring(18.1, 18.1, 2.0, 11.4)]
for i in range(1, 13): q = i / 12; R.append(ring(18.1 - 5.0 * q ** 1.25, 18.1 - 4.0 * q ** 1.25, 2 + .9 * q, 11.4 + 7.3 * q))
for i in range(1, 7): a = math.pi / 2 * i / 6; R.append(ring(13.1 - 1.3 * (1 - math.cos(a)), 14.1 - 1.3 * (1 - math.cos(a)), 2.9, 18.7 + .65 * math.sin(a)))
for i in range(1, 13): q = i / 12; R.append(ring(11.8 * (1 - q) + .02, 12.8 * (1 - q) + .02, 2.4 * (1 - q) + .005, 19.35 - 1.0 * (1 - (1 - q) ** 2)))
part('cap', [loft('cap', R, cap_m, (True, True))], 12.5, .00, (8.2, 0, 15))
# stem: cross, collar, slider, pole and the two legs that push the contact
legs = [loft('leg', soft(1.1, 1.0, .3, .2, 3.4, .25), stem_m) for _ in range(2)]; legs[0].location = (3.7, 1.0, 0); legs[1].location = (3.7, -1.0, 0)
part('stem', [loft('x1', soft(4.0, 1.25, .2, 7.4, 11.0, .18), stem_m), loft('x2', soft(1.15, 4.0, .2, 7.4, 11.0, .18), stem_m), loft('co', soft(7.0, 5.4, .7, 3.6, 7.5, .35), stem_m),
              loft('sl', soft(9.2, 3.2, .5, 2.6, 5.0, .3), stem_m), loft('po', soft(3.2, 3.2, 1.59, -1.4, 3.8, .5), stem_m)] + legs, 10.5, .08, (4.4, 0, 4.4))
# top housing: a clear shell you can see through
top = [ring(13.9, 13.9, .9, .1), ring(15.5, 15.5, 1.2, .1), ring(15.7, 15.7, 1.3, .4), ring(15.7, 15.7, 1.3, 1.1), ring(15.4, 15.4, 1.2, 1.35), ring(14.4, 14.4, 1.3, 1.5), ring(13.9, 13.9, 1.3, 2.0), ring(11.4, 11.4, 1.4, 6.0), ring(11.0, 11.0, 1.4, 6.4),
       ring(10.4, 10.4, 1.3, 6.6), ring(8.0, 6.4, .9, 6.6), ring(7.7, 6.1, .8, 6.4), ring(7.7, 6.1, .8, 5.5), ring(9.8, 9.8, 1.0, 5.3), ring(12.3, 12.3, 1.0, 1.6), ring(13.7, 13.7, .9, .3)]
o = loft('top', top + [top[0]], clear, (False, False)); part('top', [o], 4.6, .18, (7.7, 0, 1.2))
# spring
N = 700; pts = []
for i in range(N + 1): q = i / N; a = q * 2 * math.pi * 12; z = q * 9.4; pts.append((2.15 * math.cos(a), 2.15 * math.sin(a), -4.6 + z))
spring = tube('spring', pts, .24, gold); part('spring', [spring], 0.6, .26, (2.4, 0, .5))
# contact leaves
L1 = [(4.9, -4.8), (4.9, -1.2), (4.7, -.4), (4.2, .2), (3.9, .9), (4.15, 1.6), (4.7, 2.1)]; L2 = [(5.7, -4.8), (5.7, 1.0), (5.6, 1.6), (5.1, 1.9)]
def smooth(p, k=8):
    p = np.array(p, float); t0 = np.linspace(0, len(p) - 1, (len(p) - 1) * k + 1); 
    from scipy.interpolate import PchipInterpolator as I
    return np.stack([I(range(len(p)), p[:, 0])(t0), I(range(len(p)), p[:, 1])(t0)], 1)
part('leaf', [strip('l1', smooth(L1), 3.0, .16, copper), strip('l2', smooth(L2), 3.4, .16, copper)], -7.5, .34, (5.8, 0, -1))
# bottom housing, open at the top, with its two pins
bot = soft(13.9, 13.9, 1.1, -5.0, 0, .5)[:7] + [ring(13.9, 13.9, 1.1, -.25), ring(13.7, 13.7, 1.0, 0), ring(12.6, 12.6, .8, 0), ring(12.4, 12.4, .8, -.2), ring(12.4, 12.4, .8, -4.0)]
pins = [tube('p1', [(-3.8, 2.5, -4.8), (-3.8, 2.5, -8.0)], .7, steel), tube('p2', [(2.5, 5.0, -4.8), (2.5, 5.0, -8.0)], .7, steel)]
clips = [loft('cl', soft(4.2, 1.0, .3, -3.6, -1.4, .25), milk) for _ in range(2)]; clips[0].location.y = -7.1; clips[1].location.y = 7.1
part('base', clips + [loft('bot', bot, milk), loft('bp', soft(4.0, 4.0, 1.99, -8.2, -4.9, .5), milk), loft('bi', soft(5.4, 5.4, 2.69, -4.1, -2.2, .2), milk)] + pins, -14.5, .34, (7.0, 0, -3))

root = link(bpy.data.objects.new('root', None))
for e, *_ in P.values(): e.parent = root
sky([(0, (.55, .6, .75)), (.3, (.9, .93, 1)), (.44, (.10, .11, .16)), (.52, (.16, .17, .22)), (.6, (.95, .97, 1)), (.8, (1, 1, 1)), (1, (.5, .56, .7))], dim=.55, bright=1.0, wobble=.2)
light((-34, -30, 42), (26, 26), 26000, (1, .97, .93)); light((44, -10, 16), (8, 46), 15000, (.85, .92, 1)); light((6, 44, 34), (40, 10), 20000, (1, 1, 1)); light((0, -50, -18), (40, 8), 5000, (1, .85, .75))
cam = camera((0, -92, 47), (0, 0, 4.6), 50)
s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'
ease = lambda p: p * p * (3 - 2 * p)
marks = {}
def pose(i):
    q = min(i, OPEN - 1) / (OPEN - 1); press = math.sin(math.pi * (i - OPEN) / (PRESS - 1)) if i >= OPEN else 0
    if i >= OPEN: q = 0
    for name, (e, lift, st, an) in P.items(): e.location.z = lift * ease(min(1, max(0, (q - st) / .62))) - (3.4 * press if name in ('cap', 'stem') else 0)
    spring.scale.z = 1 - .3 * press; spring.location.z = -.3 * 4.6 * press
    cam.data.lens = 78 - 27 * ease(q); cam.data.shift_y = .03 * (1 - ease(q)); root.rotation_euler.z = math.radians(28 + 46 * ease(q)); bpy.context.view_layer.update()
    marks[i] = {n: [round(c, 4) for c in world_to_camera_view(s, s.camera, Vector((0, 0, a[2] + e.matrix_world.translation.z)))[:2]] for n, (e, l, st, a) in P.items()}
os.makedirs(out, exist_ok=True)
total = OPEN + PRESS
render(out, W, H, spp, first, last, total, lambda q: pose(round(q * total)), look='None', bounces=12, view='Khronos PBR Neutral')
json.dump(marks, open(os.path.join(out, f'marks_{first}.json'), 'w'))
