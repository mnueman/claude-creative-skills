# film.py: one clock, one camera per shot, real units (metres). Import it from the scene script.
import bpy, json, math, os, sys, time
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
C = json.load(open('clock.json')); FPS = C['fps']; Q = C['cues']; SHOTS = C['shots']; TAU = math.tau
arg = lambda k, d: type(d)(next((a.split('=', 1)[1] for a in sys.argv if a.startswith(k + '=')), d))
clamp = lambda v, a=0., b=1.: max(a, min(b, v)); mix = lambda a, b, p: a + (b - a) * p
def k(t, start, dur, e='io'):                                             # progress 0..1 of one move, in film seconds
    p = clamp((t - start) / dur); return {'io': p * p * (3 - 2 * p), 'out': 1 - (1 - p) ** 3, 'in': p ** 3, 'lin': p}[e]
def ramp(v, stops):                                                       # stops: [(x, value or color), ...]
    for (a, A), (b, B) in zip(stops, stops[1:]):
        if v <= b: p = clamp((v - a) / (b - a)); return tuple(mix(x, y, p) for x, y in zip(A, B)) if isinstance(A, tuple) else mix(A, B, p)
    return stops[-1][1]
hexc = lambda h: tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
def link(name, data, loc=(0, 0, 0), m=None):
    o = bpy.data.objects.new(name, data); sc.collection.objects.link(o); o.location = loc
    if m: data.materials.append(m)
    return o
def mat(name, col='#888888', rough=.5, metal=0, tex=None, size=1., tint=None, bump=.6, **kw):   # tex: a folder from assets.py, size: metres one tile covers
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; N, L = n.nodes.new, n.links.new
    b.inputs['Base Color'].default_value = (*hexc(col), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    for a, v in kw.items(): b.inputs[a.replace('_', ' ')].default_value = v
    co = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3; L(co.outputs['Object'], mp.inputs[0])
    if tex:
        def img(f, data):
            i = N('ShaderNodeTexImage'); i.image = bpy.data.images.load(os.path.abspath(f'assets/{tex}/{f}.jpg'), check_existing=True); i.projection = 'BOX'; i.projection_blend = .1
            if data: i.image.colorspace_settings.name = 'Non-Color'
            L(mp.outputs[0], i.inputs[0]); return i.outputs[0]
        c = img('color', False)
        if tint: q = N('ShaderNodeMix'); q.data_type = 'RGBA'; q.blend_type = 'MULTIPLY'; q.inputs['Factor'].default_value = 1; L(c, q.inputs[6]); q.inputs[7].default_value = (*hexc(tint), 1); c = q.outputs[2]
        L(c, b.inputs['Base Color']); L(img('rough', True), b.inputs['Roughness']); nm = N('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump; L(img('normal', True), nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
    else:                                                                 # nothing real has one even roughness: smudges are what stops it looking like plastic
        ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 14; ns.inputs['Detail'].default_value = 5; L(co.outputs['Object'], ns.inputs[0]); r = N('ShaderNodeMapRange')
        r.inputs['To Min'].default_value = rough * .8; r.inputs['To Max'].default_value = min(1, rough * 1.25); L(ns.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs['Roughness'])
    return m
def box(name, size, loc, m, bevel=.002, seg=3):                           # size in metres. Every edge gets a bevel, because a real edge catches light
    x, y, z = (s / 2 for s in size); me = bpy.data.meshes.new(name)
    me.from_pydata([(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    o = link(name, me, loc, m)
    if bevel: q = o.modifiers.new('b', 'BEVEL'); q.width = min(bevel, min(size) * .49); q.segments = seg; me.shade_smooth(); o.modifiers.new('n', 'WEIGHTED_NORMAL')
    return o
def lathe(name, prof, loc, m, n=96, smooth=0):                            # prof: [(radius, height), ...] from bottom to top. smooth=8 rounds the outline between the points
    if smooth:
        P = [prof[0], *prof, prof[-1]]; cr = lambda a, b, c, d, u: .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
        prof = [tuple(max(0, cr(P[i][j], P[i + 1][j], P[i + 2][j], P[i + 3][j], q / smooth)) for j in (0, 1)) for i in range(len(P) - 3) for q in range(smooth)] + [prof[-1]]
    v = [(r * math.cos(i / n * TAU), r * math.sin(i / n * TAU), z) for r, z in prof for i in range(n)]; me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]); me.shade_smooth(); return link(name, me, loc, m)
def model(name, loc, turn=0, scale=1., only=''):                          # a model from assets.py, feet at loc
    old = set(sc.objects); bpy.ops.import_scene.gltf(filepath=os.path.abspath(f'assets/{name}/model.gltf')); new = [o for o in sc.objects if o not in old]; e = link(name, None, loc)
    for o in new:
        if only and only not in o.name: bpy.data.objects.remove(o); continue
        if not o.parent: o.parent = e
    e.rotation_euler.z = math.radians(turn); e.scale = (scale,) * 3; return e
def light(kind, name, loc, power, col=(1, 1, 1), size=.05, look=None):
    d = bpy.data.lights.new(name, kind); d.energy = power; d.color = col; o = link(name, d, loc)
    if kind == 'AREA': d.shape = 'RECTANGLE'; d.size, d.size_y = size
    elif kind == 'SUN': d.angle = math.radians(size)
    else: d.shadow_soft_size = size
    if look: o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
def screen(name, folder, w, h, strength):                                 # a glass panel that plays folder/0000.png... in step with the film
    me = bpy.data.meshes.new(name); me.from_pydata([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; b = n.nodes['Principled BSDF']; i = n.nodes.new('ShaderNodeTexImage'); im = bpy.data.images.load(os.path.abspath(folder + '/0000.png')); im.source = 'SEQUENCE'; i.image = im
    u = i.image_user; u.frame_start = 0; u.frame_offset = -1; u.frame_duration = len(os.listdir(folder)); u.use_auto_refresh = True; i.extension = 'EXTEND'
    b.inputs['Base Color'].default_value = (.004, .004, .005, 1); b.inputs['Roughness'].default_value = .09; n.links.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = strength; return link(name, me, m=m), b
def camera(s):
    c = bpy.data.cameras.new(s['id']); o = link('cam' + s['id'], c); c.lens = s['lens']; c.sensor_width = 36; c.clip_start = .01; c.dof.use_dof = True; c.dof.aperture_fstop = s['f']; c.dof.aperture_blades = 9; o.rotation_mode = 'QUATERNION'; return o
def aim(o, loc, look, focus=None, roll=0):                                # focus: a point. What the shot is about is sharp, nothing else has to be
    o.location = loc; d = Vector(look) - Vector(loc); q = d.to_track_quat('-Z', 'Y'); o.rotation_quaternion = q @ __import__('mathutils').Quaternion((0, 0, 1), math.radians(roll))
    f = Vector(focus or look) - Vector(loc); o.data.dof.focus_distance = f.dot(d.normalized())
def handheld(t, a=.0015, s=0):                                            # slow drift of a held camera, a in metres
    return Vector((math.sin(t * 1.3 + s) + .5 * math.sin(t * 2.9 + s * 2), 0, math.sin(t * 1.7 + 1 + s) + .5 * math.sin(t * 3.7 + s))) * a
def gpu():
    p = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try: p.compute_device_type = kind
        except TypeError: continue
        p.get_devices(); on = [d for d in p.devices if d.type == kind]
        if on:
            for d in p.devices: d.use = d.type == kind
            sc.cycles.device = 'GPU'; sc.cycles.denoising_use_gpu = kind != 'METAL'; return kind, [d.name for d in on]
    return 'CPU'
def shoot(pose, moving, jumps=()):   # jumps: film seconds at which something changes place inside a shot. args: shots=S1,S3 size=1920x1080 spp=128 out=frames step=1 blur=1 part=0/1. pose(t, shot, cam) puts everything where it is at film second t
    W, H = map(int, arg('size', '960x540').split('x')); out = arg('out', 'frames'); step = arg('step', 1); i, n = map(int, arg('part', '0/1').split('/')); want = arg('shots', '').split(',') if arg('shots', '') else [s['id'] for s in SHOTS]; only = arg('at', '')
    r = sc.render; r.engine = 'CYCLES'; y = sc.cycles; y.samples = arg('spp', 64); y.use_adaptive_sampling = True; y.adaptive_threshold = .015; y.max_bounces = 6; y.diffuse_bounces = 3; y.sample_clamp_indirect = 6; y.caustics_reflective = y.caustics_refractive = False; print('DEVICE', gpu(), flush=True)
    y.use_denoising = True; y.denoiser = 'OPENIMAGEDENOISE'; y.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; r.use_persistent_data = True; r.fps = FPS; r.resolution_x, r.resolution_y = W, H; r.use_motion_blur = bool(arg('blur', 1)); r.motion_blur_shutter = .5; r.motion_blur_position = 'START'
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; f = r.image_settings; f.file_format = 'PNG'; f.color_mode = 'RGB'; f.color_depth = '16'; os.makedirs(out, exist_ok=True)
    for j, s in enumerate(SHOTS):
        if s['id'] not in want: continue
        cam = sc.camera = camera(s); a = round(s['at'] * FPS); b = round((SHOTS[j + 1]['at'] if j + 1 < len(SHOTS) else C['end']) * FPS)
        for o in moving: o.animation_data_clear()
        for g in range(a - 1, b + 1):                                     # each shot is baked alone, so nothing smears or jumps across a cut
            pose(g / FPS, s['id'], cam); cam.keyframe_insert('location', frame=g); cam.keyframe_insert('rotation_quaternion', frame=g)
            for o in moving: [o.keyframe_insert(p, frame=g) for p in ('location', 'rotation_euler', 'scale')]
        for o in moving:                                                  # a jump holds still until its frame, or it shows as a streak
            for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
                for q in c.keyframe_points: q.interpolation = 'CONSTANT' if round(q.co.x) + 1 in {round(x * FPS) for x in jumps} else 'LINEAR'
        for g in ([round(float(only) * FPS)] if only else range(a, b, step)):
            p = f'{out}/{g:04d}.png'
            if (g // step) % n != i or os.path.exists(p) and not only or only and not a <= g < b: continue
            t0 = time.time(); sc.frame_set(g); pose(g / FPS, s['id'], cam); y.seed = g; r.filepath = os.path.abspath(p); bpy.ops.render.render(write_still=True); print(f'{s["id"]} frame {g} {time.time() - t0:.1f}s', flush=True)
