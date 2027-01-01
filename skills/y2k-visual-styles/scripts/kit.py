# Shared parts for the Blender styles: materials, lights, inflated lettering, a sky seen only in reflections, and the render loop.
import bpy, sys, math, os
import numpy as np
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd, sparse as sp
from scipy.sparse.linalg import spsolve

def args(usage):
    a = sys.argv[1:]
    if len(a) < 6: sys.exit(usage)
    font, lines, out = a[0], a[1].split('|'), os.path.abspath(a[2]); w, h, spp = map(int, a[3:6])
    first, last = (int(a[6]), int(a[7])) if len(a) > 7 else (0, None)
    return font, lines, out, w, h, spp, first, last

def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene

def link(o): bpy.context.scene.collection.objects.link(o); return o

def mat(name, col, metal=0, rough=.5, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    for k, v in kw.items(): b.inputs[k.replace('_', ' ')].default_value = v
    return m, b

def light(loc, size, power, col, look=(0, 0, 0)):
    d = bpy.data.lights.new('box', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = size; d.energy = power; d.color = col
    o = link(bpy.data.objects.new('box', d)); o.location = loc
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o

def mesh(name, v, f, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f)
    if smooth: me.shade_smooth()
    me.materials.append(m); return link(bpy.data.objects.new(name, me))

def inflate(mask, width, center, m, puff=1.0):
    """Any black and white image (letters, logo, icon) becomes a smooth balloon lying in the XY plane, facing +Z."""
    lo = mask[::2, ::2] > .5; idx = -np.ones(lo.shape, int); n = lo.sum(); idx[lo] = np.arange(n); r, c = np.nonzero(lo); rows, cols = [], []
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        q = idx[np.clip(r + dy, 0, lo.shape[0] - 1), np.clip(c + dx, 0, lo.shape[1] - 1)]; ok = q >= 0; rows.append(idx[r, c][ok]); cols.append(q[ok])
    A = sp.diags([4.0], shape=(n, n)) - sp.coo_matrix((np.ones(sum(map(len, rows))), (np.concatenate(rows), np.concatenate(cols))), (n, n))
    u = np.zeros(lo.shape); u[lo] = spsolve(A.tocsc(), np.ones(n))
    u = nd.gaussian_filter(nd.zoom(u, 2, order=1)[:mask.shape[0], :mask.shape[1]], 4); on = u > .03 * u.max()
    h = np.sqrt(2 * np.clip(u - .03 * u.max(), 0, None)) * 2 * puff; px = width / mask.shape[1]
    vid = -np.ones(on.shape, int); vid[on] = np.arange(on.sum()); r, c = np.nonzero(on); k = len(r)
    v = np.stack([(c - on.shape[1] / 2) * px + center[0], (on.shape[0] / 2 - r) * px + center[1], h[on] * px], 1)
    a, b, d, e = vid[:-1, :-1], vid[1:, :-1], vid[1:, 1:], vid[:-1, 1:]; ok = (a >= 0) & (b >= 0) & (d >= 0) & (e >= 0)
    f = np.stack([a[ok], b[ok], d[ok], e[ok]], 1)
    return mesh('puff', np.concatenate([v, v * [1, 1, -.6]]), np.concatenate([f, f[:, ::-1] + k]), m)      # front and back

def word(text, font, box, m, px=1100, track=.03, puff=1.0):
    """Letters stretched to fill box = (x, y, w, h), with gaps so they don't merge."""
    f = ImageFont.truetype(font, 900); x, parts = 0, []
    for ch in text: parts.append((ch, x)); x += f.getlength(ch) + 900 * track
    im = Image.new('L', (int(x) + 400, 1600)); d = ImageDraw.Draw(im)
    for ch, p in parts: d.text((200 + p, 100), ch, font=f, fill=255)
    im = im.crop(im.getbbox()).resize((px, int(px * box[3] / box[2])), Image.LANCZOS)
    im = np.pad(np.asarray(im) / 255.0, 8); im = im[:im.shape[0] // 2 * 2, :im.shape[1] // 2 * 2]
    return inflate(im, box[2] * im.shape[1] / px, box[:2], m, puff)

def sky(stops, dim=.12, bright=.95, wobble=.35):
    """Striped world, bright in reflections and dim as light. Returns the mapping node, so it can turn."""
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; t = w.node_tree; N, L = t.nodes, t.links; bg = N['Background']
    tc, mp, sep, ns, cr, lp = [N.new('ShaderNode' + s) for s in ('TexCoord', 'Mapping', 'SeparateXYZ', 'TexNoise', 'ValToRGB', 'LightPath')]
    ns.inputs['Scale'].default_value = 1.5; m1, m2 = N.new('ShaderNodeMath'), N.new('ShaderNodeMath')
    m1.operation = m2.operation = 'MULTIPLY_ADD'
    L.new(tc.outputs['Generated'], mp.inputs[0]); L.new(mp.outputs[0], sep.inputs[0]); L.new(mp.outputs[0], ns.inputs[0])
    m1.inputs[1].default_value = wobble; m1.inputs[2].default_value = .5 - wobble / 2; L.new(ns.outputs[0], m1.inputs[0])
    m2.inputs[1].default_value = .5; L.new(sep.outputs[1], m2.inputs[0]); L.new(m1.outputs[0], m2.inputs[2]); L.new(m2.outputs[0], cr.inputs[0])
    R = cr.color_ramp; R.elements[0].position, R.elements[0].color = stops[0][0], (*stops[0][1], 1); R.elements[1].position, R.elements[1].color = stops[-1][0], (*stops[-1][1], 1)
    for p, c in stops[1:-1]: R.elements.new(p).color = (*c, 1)
    L.new(cr.outputs[0], bg.inputs[0]); st = N.new('ShaderNodeMath'); st.operation = 'MULTIPLY_ADD'; st.inputs[1].default_value = bright - dim; st.inputs[2].default_value = dim
    L.new(lp.outputs['Is Glossy Ray'], st.inputs[0]); L.new(st.outputs[0], bg.inputs[1]); return mp

def camera(loc, look, lens, fstop=None, focus=None):
    c = bpy.data.cameras.new('c'); o = link(bpy.data.objects.new('c', c)); bpy.context.scene.camera = o; o.location = loc; c.lens = lens
    o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if fstop: c.dof.use_dof = True; c.dof.aperture_fstop = fstop; c.dof.focus_distance = focus or (Vector(look) - Vector(loc)).length
    return o

def gpu(s):
    """Use a graphics card when there is one (Apple, NVIDIA, AMD or Intel). Otherwise stay on the processor."""
    p = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try: p.compute_device_type = kind; p.refresh_devices()
        except Exception: continue
        found = [d for d in p.devices if d.type == kind]
        if found:
            for d in p.devices: d.use = d.type == kind
            s.cycles.device = 'GPU'; s.cycles.denoising_use_gpu = True     # denoising on the processor can take longer than the render
            print('Rendering on', found[0].name); return
    print('Rendering on the processor')

def render(out, w, h, spp, first, last, frames, pose, look='AgX - Punchy', bounces=6, view='AgX'):
    """Without FIRST LAST: one still. With them: frames FIRST to LAST of the loop, as PNG files in the folder OUT."""
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles; c.samples = spp; c.use_denoising = True; c.max_bounces = bounces; c.transparent_max_bounces = 12
    gpu(s); c.caustics_reflective = c.caustics_refractive = False; s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.view_settings.view_transform = view; s.view_settings.look = look
    if last is None: jobs = [(0, out)]
    else: os.makedirs(out, exist_ok=True); jobs = [(i, os.path.join(out, f'{i:04d}.png')) for i in range(first, last + 1)]
    for i, path in jobs: pose((i % frames) / frames); s.render.filepath = path; bpy.ops.render.render(write_still=True)
