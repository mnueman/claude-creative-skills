# world.py: a place outdoors. Photographed sky as the light, ground with things lying on it, air that fades the distance, glow around what is bright
from film import *
import random
import numpy as np
from mathutils import noise
SKY = {}
def sky(name, glow=0, strength=1.):                              # glow: compass degrees (0 = +X, 90 = +Y) where the brightest part of the photo goes
    im = bpy.data.images.load(os.path.abspath(f'assets/{name}/sky.hdr'), check_existing=True); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); L = a.reshape(h, w, 4)[h // 2:, :, :3].sum(2)
    col = L[:h // 6].mean(0); col = np.convolve(np.r_[col, col, col], np.ones(w // 24) / (w // 24), 'same')[w:2 * w]; peak = (.5 - col.argmax() / w) * 360; turn = math.radians(peak - glow)
    row = a.reshape(h, w, 4)[h // 2 + h // 170:h // 2 + h // 80, :, :3].mean(0)[:w // 512 * 512].reshape(512, -1, 3).mean(1); g = np.exp(-np.linspace(-2.5, 2.5, 49) ** 2); row = np.stack([np.convolve(np.r_[c, c, c], g / g.sum(), 'same')[512:1024] for c in row.T] + [np.ones(512)], 1)
    hz = bpy.data.images.new('horizon', 512, 256, float_buffer=True); hz.colorspace_settings.name = 'Linear Rec.709'; hz.pixels.foreach_set(np.tile(row, (256, 1, 1)).astype(np.float32).ravel()); hz.update(); hz.pack()   # the sky's color just above the ground, smoothed, for haze
    W = bpy.data.worlds.new(name); sc.world = W; W.use_nodes = True; n = W.node_tree; N, K = n.nodes.new, n.links.new; co = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, turn); e = N('ShaderNodeTexEnvironment'); e.image = im
    K(co.outputs['Generated'], mp.inputs[0]); K(mp.outputs[0], e.inputs[0]); b = n.nodes['Background']; K(e.outputs[0], b.inputs[0]); b.inputs[1].default_value = strength; SKY.update(im=hz, turn=turn, strength=strength); return b
def haze(far, low=0., skip=(), col=None):                                           # far: metres at which a thing has lost about two thirds of itself to the air. low: mist lying on the ground, this many metres deep. col: for a room with no sky
    g = bpy.data.node_groups.new('haze', 'ShaderNodeTree'); I = g.interface; I.new_socket('S', in_out='INPUT', socket_type='NodeSocketShader'); I.new_socket('S', in_out='OUTPUT', socket_type='NodeSocketShader'); N, K = g.nodes.new, g.links.new
    def M(op, a, b=0.):
        q = N('ShaderNodeMath'); q.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: K(v, q.inputs[i])
        return q.outputs[0]
    ge = N('ShaderNodeNewGeometry'); cd = N('ShaderNodeCameraData'); lp = N('ShaderNodeLightPath'); thick = 1.
    if low: xyz = N('ShaderNodeSeparateXYZ'); K(ge.outputs['Position'], xyz.inputs[0]); thick = M('ADD', 1., M('MULTIPLY', 3., M('EXPONENT', M('DIVIDE', M('MULTIPLY', xyz.outputs[2], -1.), low))))
    f = M('SUBTRACT', 1., M('EXPONENT', M('MULTIPLY', M('DIVIDE', cd.outputs['View Distance'], -far), thick))); f = M('MULTIPLY', f, lp.outputs['Is Camera Ray'])
    em = N('ShaderNodeEmission')
    if col: em.inputs[0].default_value = (*hexc(col), 1)
    else:                                                                 # the air takes the color of the sky right behind it
        v = N('ShaderNodeVectorMath'); v.operation = 'MULTIPLY'; K(ge.outputs['Incoming'], v.inputs[0]); v.inputs[1].default_value = (-1, -1, 0); z = N('ShaderNodeVectorMath'); K(v.outputs[0], z.inputs[0]); z.inputs[1].default_value = (0, 0, .03)
        mp = N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, SKY['turn']); e = N('ShaderNodeTexEnvironment'); e.image = SKY['im']; K(z.outputs[0], mp.inputs[0]); K(mp.outputs[0], e.inputs[0]); em.inputs[1].default_value = SKY['strength']; K(e.outputs[0], em.inputs[0])
    mx = N('ShaderNodeMixShader'); i, o = N('NodeGroupInput'), N('NodeGroupOutput'); K(f, mx.inputs[0]); K(i.outputs[0], mx.inputs[1]); K(em.outputs[0], mx.inputs[2]); K(mx.outputs[0], o.inputs[0])
    for m in bpy.data.materials:
        if not m.node_tree or m.name in skip: continue
        out = next((x for x in m.node_tree.nodes if x.type == 'OUTPUT_MATERIAL' and x.is_active_output), None)
        if out and out.inputs[0].links: s = out.inputs[0].links[0].from_socket; q = m.node_tree.nodes.new('ShaderNodeGroup'); q.node_tree = g; m.node_tree.links.new(s, q.inputs[0]); m.node_tree.links.new(q.outputs[0], out.inputs[0]); m.cycles.emission_sampling = 'NONE'
def land(x, y, bumps=.05, hills=0., flat=1.2):                            # height of the ground in metres at a point. Flat within `flat` of the middle, so the hero sits
    r = math.hypot(x, y); z = bumps * (noise.noise((x * .5, y * .5, 3)) + .5 * noise.noise((x * 1.7, y * 1.7, 9)) + .22 * noise.noise((x * 5, y * 5, 1))) * clamp((r - flat * .5) / flat)
    return z + clamp((r - 6) / 60) * 1.2 * noise.noise((x * .03, y * .03, 5)) + (hills * clamp((r - 120) / 380) ** 1.3 * (.55 + noise.noise((x * .0045, y * .0045, 7)) + .5 * (.5 - abs(noise.noise((x * .011, y * .011, 2)))) + .16 * noise.noise((x * .04, y * .04, 4)) + .07 * noise.noise((x * .11, y * .11, 6))) if hills else 0)
def ground(m, reach=900, n=420, **kw):                                    # one sheet, fine in the middle and coarse far away
    s = [math.copysign(abs(u) ** 4 * reach, u) for u in np.linspace(-1, 1, n)]; me = bpy.data.meshes.new('ground'); me.from_pydata([(x, y, land(x, y, **kw)) for y in s for x in s], [], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(n - 1) for i in range(n - 1)]); me.shade_smooth(); return link('ground', me, m=m)
def patchy(m, tint='#5b4a38', scale=.35, amount=.6):                      # uneven soil: stops one repeated photo from looking like a carpet
    n = m.node_tree; b = n.nodes['Principled BSDF']; N, K = n.nodes.new, n.links.new; src = b.inputs['Base Color'].links[0].from_socket; co = N('ShaderNodeTexCoord'); ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = scale; ns.inputs['Detail'].default_value = 7; K(co.outputs['Object'], ns.inputs[0])
    r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .4; r.inputs['From Max'].default_value = .62; r.inputs['To Max'].default_value = amount; K(ns.outputs[0], r.inputs[0]); q = N('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; K(r.outputs[0], q.inputs['Factor']); K(src, q.inputs[6]); q.inputs[7].default_value = (*hexc(tint), 1); K(q.outputs[2], b.inputs['Base Color']); return m
def parts(name, tint=None):                                               # a model as loose meshes, each standing on its own feet
    old = set(sc.objects); e = model(name, (0, 0, 0)); bpy.context.view_layer.update(); out = []
    for o in [o for o in sc.objects if o not in old and o.type == 'MESH']:
        me = o.data.copy(); me.transform(o.matrix_world); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); c = (v.min(0) + v.max(0)) / 2; v -= (c[0], c[1], v[:, 2].min()); me.vertices.foreach_set('co', v.ravel()); out.append(me)
    for o in [o for o in sc.objects if o not in old]: bpy.data.objects.remove(o)
    cut = os.path.abspath(f'assets/{name}/alpha.png')
    for m in {m for me in out for m in me.materials} if os.path.exists(cut) else ():                 # leaves are photos on flat cards, and this cuts them out
        i = m.node_tree.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(cut, check_existing=True); i.image.colorspace_settings.name = 'Non-Color'; m.node_tree.links.new(i.outputs[0], m.node_tree.nodes['Principled BSDF'].inputs['Alpha'])
    if tint:
        for m in {m for me in out for m in me.materials}:
            b = m.node_tree.nodes['Principled BSDF']; s = b.inputs['Base Color']
            if s.links: q = m.node_tree.nodes.new('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs['Factor'].default_value = 1; f = s.links[0].from_socket; m.node_tree.links.new(f, q.inputs[6]); q.inputs[7].default_value = (*hexc(tint), 1); m.node_tree.links.new(q.outputs[2], s)
    return out
def dust(m, amount=.6, col='#a08a72'):                                    # what has settled on a thing that was left alone: thick on top, thin on the sides, never even
    n = m.node_tree; b = n.nodes['Principled BSDF']; N, K = n.nodes.new, n.links.new; ge = N('ShaderNodeNewGeometry'); xyz = N('ShaderNodeSeparateXYZ'); K(ge.outputs['Normal'], xyz.inputs[0]); up = N('ShaderNodeMapRange'); up.inputs['From Min'].default_value = -.2; up.inputs['To Min'].default_value = .16; K(xyz.outputs[2], up.inputs[0])
    co = N('ShaderNodeTexCoord'); ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 9; ns.inputs['Detail'].default_value = 9; K(co.outputs['Object'], ns.inputs[0]); r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7; K(ns.outputs[0], r.inputs[0])
    f = N('ShaderNodeMath'); f.operation = 'MULTIPLY'; K(up.outputs[0], f.inputs[0]); K(r.outputs[0], f.inputs[1]); g = N('ShaderNodeMath'); g.operation = 'MULTIPLY'; g.inputs[1].default_value = amount; K(f.outputs[0], g.inputs[0])
    for key, v, kind in (('Base Color', (*hexc(col), 1), 'RGBA'), ('Roughness', .95, 'FLOAT'), ('Metallic', 0., 'FLOAT')):
        s = b.inputs[key]; q = N('ShaderNodeMix'); q.data_type = kind; A, B, O = (6, 7, 2) if kind == 'RGBA' else (2, 3, 0); K(g.outputs[0], q.inputs[0]); q.inputs[B].default_value = v
        if s.links: K(s.links[0].from_socket, q.inputs[A])
        else: q.inputs[A].default_value = s.default_value
        K(q.outputs[O], s)
    return m
def scatter(meshes, count, near, far, size=(.7, 1.3), keep=(), sink=.0, clump=0., seed=1, around=(0, 0), **kw):   # copies that share one mesh, so thousands cost little. keep: [(x, y, radius)] left empty. clump 0..1: gather in patches, as real plants do
    R = random.Random(seed); made = 0; out = []
    for _ in range(count * 8):
        if made >= count: break
        r = near + (far - near) * R.random() ** 1.6; a = R.random() * TAU; x, y = around[0] + r * math.cos(a), around[1] + r * math.sin(a)
        if any(math.hypot(x - i, y - j) < q for i, j, q in keep) or clump and noise.noise((x * .55, y * .55, seed * 3.1)) < clump * .45 - .1 * R.random(): continue
        o = link('bit', R.choice(meshes)); s = R.uniform(*size) * (1 if R.random() > .06 else 1.35); o.scale = (s, s, s * R.uniform(.85, 1.15)); o.location = (x, y, land(x, y, **kw) - sink * s); o.rotation_euler = (R.gauss(0, .06), R.gauss(0, .06), R.random() * TAU); made += 1; o['r'] = tuple(o.rotation_euler); out.append(o)
    return out
def wind(objs, t, amount=.03):                                            # a light breeze. Put the plants near the camera in `moving`, the far ones can stand still
    for o in objs: x, y = o.location.x, o.location.y; g = .6 + .4 * math.sin(t * .9 - x * .5); o.rotation_euler = (o['r'][0] + amount * g * math.sin(t * 2.6 + x * 2 + y), o['r'][1] + amount * g * math.sin(t * 1.9 + y * 2.3), o['r'][2])
def glow(amount=.35, size=.55, start=1.1):                                # light spilling in the lens, around what is truly bright and nowhere else
    g = bpy.data.node_groups.new('lens', 'CompositorNodeTree'); g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); a, b, o = (g.nodes.new(t) for t in ('CompositorNodeRLayers', 'CompositorNodeGlare', 'NodeGroupOutput'))
    for s, v in (('Type', 'Bloom'), ('Quality', 'High'), ('Threshold', start), ('Strength', amount), ('Size', size)): b.inputs[s].default_value = v
    g.links.new(a.outputs['Image'], b.inputs['Image']); g.links.new(b.outputs['Image'], o.inputs[0]); sc.compositing_node_group = g; sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
