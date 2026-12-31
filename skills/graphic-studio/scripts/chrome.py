# python chrome.py FONT.ttf "LINE ONE|LINE TWO" out.png WIDTH HEIGHT PERCENT SAMPLES
# Turns words into inflated chrome lettering over folded satin. Change the material, floor, lights and colors to suit the idea.
import bpy, sys, math
FONT, LINES = sys.argv[1], sys.argv[2].split('|'); out, W, H, pct, spp = sys.argv[3], *map(int, sys.argv[4:8])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(name, col, metal=0, rough=.5, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rough
    for k, v in kw.items(): b.inputs[k.replace('_', ' ')].default_value = v
    return m, b
def light(loc, size, power, col, look=(0, 0, 0)):          # soft boxes: chrome is only as good as what it reflects
    d = bpy.data.lights.new('box', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = size; d.energy = power; d.color = col
    o = bpy.data.objects.new('box', d); sc.collection.objects.link(o); o.location = loc
    from mathutils import Vector; o.rotation_euler = (Vector(look) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd, sparse as sp
from scipy.sparse.linalg import spsolve
def inflate(mask, width, center, puff=1.0, mat=None):        # any black and white image (letters, logo, icon) becomes a smooth balloon
    lo = mask[::2, ::2] > .5; idx = -np.ones(lo.shape, int); n = lo.sum(); idx[lo] = np.arange(n); r, c = np.nonzero(lo); rows, cols = [], []
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        q = idx[np.clip(r + dy, 0, lo.shape[0] - 1), np.clip(c + dx, 0, lo.shape[1] - 1)]; ok = q >= 0; rows.append(idx[r, c][ok]); cols.append(q[ok])
    A = sp.diags([4.0], shape=(n, n)) - sp.coo_matrix((np.ones(sum(map(len, rows))), (np.concatenate(rows), np.concatenate(cols))), (n, n)); u = np.zeros(lo.shape); u[lo] = spsolve(A.tocsc(), np.ones(n))
    u = nd.gaussian_filter(nd.zoom(u, 2, order=1)[:mask.shape[0], :mask.shape[1]], 4); m = u > .03 * u.max(); h = np.sqrt(2 * np.clip(u - .03 * u.max(), 0, None)) * 2 * puff; px = width / mask.shape[1]
    vid = -np.ones(m.shape, int); vid[m] = np.arange(m.sum()); r, c = np.nonzero(m); v = np.stack([(c - m.shape[1] / 2) * px + center[0], (m.shape[0] / 2 - r) * px + center[1], h[m] * px], 1)
    a, b, d, e = vid[:-1, :-1], vid[1:, :-1], vid[1:, 1:], vid[:-1, 1:]; ok = (a >= 0) & (b >= 0) & (d >= 0) & (e >= 0); f = np.stack([a[ok], b[ok], d[ok], e[ok]], 1)
    me = bpy.data.meshes.new('puff'); me.from_pydata(v, [], f); me.shade_smooth(); o = bpy.data.objects.new('puff', me); sc.collection.objects.link(o); me.materials.append(mat); return o
def word(text, font, box, px=1400, track=.03):              # letters stretched to fill a box (x, y, w, h) in scene units, with gaps so they don't merge
    f = ImageFont.truetype(font, 900); x, parts = 0, []
    for ch in text: parts.append((ch, x)); x += f.getlength(ch) + 900 * track
    im = Image.new('L', (int(x) + 200, 1400)); d = ImageDraw.Draw(im); [d.text((100 + p, 100), ch, font=f, fill=255) for ch, p in parts]; im = im.crop(im.getbbox()).resize((px, int(px * box[3] / box[2])), Image.LANCZOS)
    im = np.pad(np.asarray(im) / 255.0, 8); im = im[:im.shape[0] // 2 * 2, :im.shape[1] // 2 * 2]; return inflate(im, box[2] * im.shape[1] / px, box[:2], mat=chrome)
chrome, cb = mat('chrome', (.93, .94, .97), 1, .06, Thin_Film_Thickness=420, Thin_Film_IOR=1.45)
vw, vh = (5.77, 5.77 * H / W) if W >= H else (5.77 * W / H, 5.77)      # what the camera sees, in scene units
wide, GAP = .88 * vw, .028 * vh; tall = (.79 * vh - GAP * (len(LINES) - 1)) / len(LINES)      # the lines fill the frame and leave a strip at the bottom for small text
for i, line in enumerate(LINES): word(line, FONT, (0, .47 * vh - tall / 2 - i * (tall + GAP), wide, tall))
floor, fb = mat('paint', (.015, .012, .03), 0, .3, Sheen_Weight=.6)
nt = floor.node_tree; n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.1; n.inputs['Distortion'].default_value = 1.6
ramp = nt.nodes.new('ShaderNodeValToRGB'); e = ramp.color_ramp.elements; e[0].position, e[0].color = .38, (.30, .0, .10, 1); e[1].position, e[1].color = .62, (.9, .06, .01, 1)
nt.links.new(n.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], fb.inputs['Base Color'])
bpy.ops.mesh.primitive_grid_add(x_subdivisions=400, y_subdivisions=400, size=14, location=(0, 0, -.75)); g = bpy.context.object; g.data.materials.append(floor); bpy.ops.object.shade_smooth()
ft = bpy.data.textures.new('folds', 'DISTORTED_NOISE'); ft.noise_scale = 2.2; ft.distortion = 1.4; fd = g.modifiers.new('f', 'DISPLACE'); fd.texture = ft; fd.strength = 1.1; fd.mid_level = .5; g.modifiers.new('fs', 'SMOOTH').iterations = 12
light((-3.2, 3.4, 3.2), (3.2, .7), 300, (1, .97, .92)); light((3.6, 1.2, 2.4), (.5, 4), 260, (.55, .7, 1)); light((0, -4.6, 1.4), (5, .5), 160, (1, .3, .6)); light((0, 0, 6), (.5, .5), 40, (1, 1, 1))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; wn = w.node_tree; bg = wn.nodes['Background']
# striped sky seen only in reflections: light, dark horizon, light again. An empty world makes chrome look like black plastic
tc = wn.nodes.new('ShaderNodeTexCoord'); sep = wn.nodes.new('ShaderNodeSeparateXYZ'); cr = wn.nodes.new('ShaderNodeValToRGB'); ns = wn.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.5
ad = wn.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .5; mr = wn.nodes.new('ShaderNodeMath'); mr.operation = 'MULTIPLY_ADD'; mr.inputs[1].default_value = .35; mr.inputs[2].default_value = 0
wn.links.new(tc.outputs['Generated'], sep.inputs[0]); wn.links.new(tc.outputs['Generated'], ns.inputs[0]); wn.links.new(ns.outputs[0], mr.inputs[0]); wn.links.new(sep.outputs[1], ad.inputs[0]); wn.links.new(mr.outputs[0], ad.inputs[2])
ad2 = wn.nodes.new('ShaderNodeMath'); ad2.inputs[1].default_value = .32; wn.links.new(ad.outputs[0], ad2.inputs[0]); wn.links.new(ad2.outputs[0], cr.inputs[0])
R = cr.color_ramp; R.elements[0].position = 0; R.elements[0].color = (.9, .25, .12, 1); R.elements[1].position = 1; R.elements[1].color = (.25, .4, .8, 1)
for p, c in [(.3, (1, .8, .7)), (.42, (.02, .01, .03)), (.5, (.03, .03, .08)), (.56, (.75, .85, 1)), (.72, (1, 1, 1)), (.84, (.04, .06, .16))]: R.elements.new(p).color = (*c, 1)
wn.links.new(cr.outputs[0], bg.inputs[0]); lp = wn.nodes.new('ShaderNodeLightPath'); st = wn.nodes.new('ShaderNodeMath'); st.operation = 'MULTIPLY_ADD'; st.inputs[1].default_value = .95; st.inputs[2].default_value = .12
wn.links.new(lp.outputs['Is Glossy Ray'], st.inputs[0]); wn.links.new(st.outputs[0], bg.inputs[1])   # bright in reflections, dim as light, so color stays deep
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0, -1.6, 9.2); co.rotation_euler = (math.radians(10), 0, 0); cam.lens = 58; cam.dof.use_dof = True; cam.dof.focus_distance = 9.2; cam.dof.aperture_fstop = 1.2
sc.render.engine = 'CYCLES'; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.caustics_reflective = False
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = W, H, pct
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.render.filepath = out; bpy.ops.wm.save_as_mainfile(filepath='chrome.blend'); bpy.ops.render.render(write_still=True)
