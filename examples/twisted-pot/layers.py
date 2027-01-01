# Draws the real toolpaths from a sliced file, layer by layer, while the nozzle follows along.
# python layers.py FILE.gcode OUT_DIR WIDTH HEIGHT SAMPLES FIRST LAST      60 frames: 46 printing, 14 finished
import sys, os, re, math, numpy as np, bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../skills/y2k-visual-styles/scripts'))
from kit import *
src, out, W, H, spp, first, last = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:8])
PRINT, HOLD = 46, 14
# ---- read the file: one list of extruding paths per layer
layers, cur, feat, width, lh, x, y, started = [], None, '', .42, .2, 0, 0, False
num = re.compile(r'([XYZEIJ])(-?\d*\.?\d+)')
def flush():
    global cur
    if cur and len(cur[2]) > 1 and layers: layers[-1]['paths'].append((cur[0], cur[1], np.array(cur[2])))
    cur = None
for ln in open(src, errors='ignore'):
    if ln[0] == ';':
        if ln.startswith('; CHANGE_LAYER'): flush(); layers.append({'z': 0, 'h': .2, 'paths': []}); started = True
        elif ln.startswith('; Z_HEIGHT:') and layers: layers[-1]['z'] = float(ln.split(':')[1])
        elif ln.startswith('; LAYER_HEIGHT:') and layers: layers[-1]['h'] = float(ln.split(':')[1])
        elif ln.startswith('; FEATURE:'): flush(); feat = ln.split(':')[1].strip()
        elif ln.startswith('; LINE_WIDTH:'): width = float(ln.split(':')[1])
        elif 'filament end gcode' in ln or 'MACHINE_END' in ln: flush(); started = False
        continue
    if ln[:2] not in ('G0', 'G1', 'G2', 'G3'): continue
    w = dict((a, float(b)) for a, b in num.findall(ln.split(';')[0][2:])); nx, ny = w.get('X', x), w.get('Y', y)
    if started and w.get('E', 0) > 0 and (nx, ny) != (x, y):
        if cur is None: cur = [feat, width, [(x, y)]]
        if ln[1] in '23' and 'I' in w:                            # arcs
            cx, cy = x + w['I'], y + w.get('J', 0); r = math.hypot(x - cx, y - cy); a0, a1 = math.atan2(y - cy, x - cx), math.atan2(ny - cy, nx - cx)
            d = (a1 - a0) % (2 * math.pi) if ln[1] == '3' else -((a0 - a1) % (2 * math.pi)); k = max(2, int(abs(d) * r / .8))
            cur[2] += [(cx + r * math.cos(a0 + d * i / k), cy + r * math.sin(a0 + d * i / k)) for i in range(1, k + 1)]
        else: cur[2].append((nx, ny))
    elif (nx, ny) != (x, y): flush()
    x, y = nx, ny
flush(); layers = [l for l in layers if l['paths']]
skip = ('Custom', 'Skirt', 'Prime tower')
walls = np.concatenate([p for l in layers for f, _, p in l['paths'] if f == 'Outer wall']); cx, cy = (walls.min(0) + walls.max(0)) / 2; top = layers[-1]['z']
print(len(layers), 'layers,', sum(len(l['paths']) for l in layers), 'paths, height', top, 'centre', cx.round(1), cy.round(1))
U = .05                                                           # scene units per mm
s = new_scene()
pla, pb = mat('pla', (.012, .30, .27), 0, .32, Subsurface_Weight=.1, Subsurface_Scale=.05, Coat_Weight=.35, Coat_Roughness=.2)
def bead(paths, z, h, name):                                      # every line of plastic is a flattened tube
    V, F, n0 = [], [], 0; prof = [(-.5, 0), (-.34, .5), (.34, .5), (.5, 0), (.34, -.5), (-.34, -.5)]
    for f, w, p in paths:
        if f in skip: continue
        d = np.gradient(p, axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; nrm = np.stack([-d[:, 1], d[:, 0]], 1); k = len(p)
        for a, b in prof: V.append(np.concatenate([(p - (cx, cy) + nrm * a * w * 1.04) * U, np.full((k, 1), (z - h / 2 + b * h) * U)], 1))
        i = np.arange(k - 1)
        for j in range(6): a, b = n0 + j * k, n0 + (j + 1) % 6 * k; F.append(np.stack([a + i, b + i, b + i + 1, a + i + 1], 1))
        n0 += 6 * k
    if not V: return None
    V, F = np.concatenate(V), np.concatenate(F); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype('i'))
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype='i')); me.update(calc_edges=True); me.shade_smooth(); me.materials.append(pla); return link(bpy.data.objects.new(name, me))
# group layers so each frame adds whole groups plus one part-finished layer
ease = lambda q: q
upto = [max(1, round(len(layers) * (i + 1) / PRINT)) for i in range(PRINT)]; upto[-1] = len(layers)
groups = []; a = 0
for b in upto:
    os_ = [bead(layers[i]['paths'], layers[i]['z'], layers[i]['h'], f'l{i}') for i in range(a, b - (b < len(layers)))]; groups.append([o for o in os_ if o]); a = max(a, b - (b < len(layers)))
# the bed: gold textured plate
bed, bb = mat('bed', (.62, .40, .13), 1, .42); t = bed.node_tree; n = t.nodes.new('ShaderNodeTexVoronoi'); n.inputs['Scale'].default_value = 26; bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .03
tc = t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'], n.inputs['Vector']); t.links.new(n.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], bb.inputs['Normal'])
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -.06)); q = bpy.context.object; q.scale = (12.8, 12.8, .12); bpy.ops.object.transform_apply(scale=True); q.data.materials.append(bed); e = q.modifiers.new('b', 'BEVEL'); e.width = .05; e.segments = 4
back, _ = mat('back', (.93, .36, .42), 0, .9); pts = [(-30, -1.2), (6, -1.2)] + [(6 + 8 * math.sin(a), 6.8 - 8 * math.cos(a)) for a in np.linspace(.1, math.pi / 2, 24)] + [(14, 40)]   # a curved paper backdrop
k = len(pts); mesh('back', [(x, y, z) for x in (-60, 60) for y, z in pts], [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)], back)
# the hot end
brass, _ = mat('brass', (1, .62, .22), 1, .2); dark, _ = mat('dark', (.02, .02, .024), 0, .35, Coat_Weight=.4); alu, _ = mat('alu', (.8, .82, .85), 1, .25)
head = link(bpy.data.objects.new('head', None))
def cone(r0, r1, z0, z1, m, n=6):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r0, radius2=r1, depth=z1 - z0, location=(0, 0, (z0 + z1) / 2)); o = bpy.context.object; o.data.materials.append(m); o.parent = head; b = o.modifiers.new('b', 'BEVEL'); b.width = .02; b.segments = 3; return o
cone(.025, .16, 0, .17, brass, 48); cone(.20, .20, .17, .36, brass); cone(.1, .1, .36, .5, alu, 32)
def box(sz, loc, m, bev=.06):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.scale = sz; bpy.ops.object.transform_apply(location=False, scale=True); o.data.materials.append(m); o.parent = head; b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 5; return o
box((.62, .9, .42), (0, .1, .70), alu, .03); box((1.9, 1.7, 2.6), (0, .35, 2.25), dark, .22); box((1.0, .06, .16), (0, -.52, 1.9), brass, .03)
cone(.14, .14, 3.4, 9, mat('tube', (.9, .9, .95), 0, .2)[0], 32)
sky([(0, (.5, .3, .4)), (.35, (1, .9, .92)), (.48, (.08, .05, .07)), (.58, (.1, .07, .1)), (.68, (1, .97, .95)), (1, (.6, .7, .8))], dim=.35, bright=.9, wobble=.2)
light((-6, -5, 8), (4, 4), 1300, (1, .93, .85)); light((7, -2, 5), (1.2, 6), 700, (.75, .9, 1)); light((0, 6, 9), (9, 2), 900, (1, .9, .8)); light((0, 2, 16), (18, 10), 2600, (1, .97, .9), (0, 12, 4))
cam = camera((0, -13.5, 7.2), (0, 0, 2.15), 62, 2.8)
part = [None]
def at_angle(l, ang):                                             # cut the outer wall where the nozzle is now
    o = [p for p in l['paths'] if p[0] == 'Outer wall'] or l['paths']; f, w, p = max(o, key=lambda q: len(q[2])); a = np.unwrap(np.arctan2(p[:, 1] - cy, p[:, 0] - cx)); k = int(np.argmin(np.abs((a - ang + math.pi) % (2 * math.pi) - math.pi)))
    return [q for q in l['paths'] if q[0] not in ('Outer wall',)] + [(f, w, p[:max(2, k + 1)])], p[k]
def pose(q):
    i = round(q * (PRINT + HOLD)); n = min(i, PRINT - 1)
    for g, os_ in enumerate(groups):
        for o in os_: o.hide_render = g > n
    if part[0]: bpy.data.objects.remove(part[0], do_unlink=True); part[0] = None
    if i < PRINT - 1:
        l = layers[upto[n] - 1]; paths, p = at_angle(l, -2.3 + 1.9 * math.sin(2 * math.pi * 3 * n / PRINT)); part[0] = bead(paths, l['z'], l['h'], 'now'); head.location = ((p[0] - cx) * U, (p[1] - cy) * U, l['z'] * U)
    else: u = min(1, (i - PRINT + 2) / 6); head.location = (4.5 * u * u, 1.5 * u, top * U + 3.5 * u)
    r = math.radians(-14 + 28 * i / (PRINT + HOLD)); cam.location = (13.5 * math.sin(r), -13.5 * math.cos(r), 7.2); cam.rotation_euler = (Vector((0, 0, 2.15)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
render(out, W, H, spp, first, last, PRINT + HOLD, pose, look='None', bounces=5, view='Khronos PBR Neutral')
