# Frutiger Aero: glossy gel lettering on a grass hill, soap bubbles, blue sky. Loops in 4 seconds at 24 fps.
# Still: python frutiger_aero.py FONT.ttf "LINE ONE|LINE TWO" out.png 1080 1350 48
# Loop:  python frutiger_aero.py FONT.ttf "LINE ONE|LINE TWO" frames 720 900 16 0 95
from kit import *
FONT, LINES, OUT, W, H, SPP, A, Z = args('python frutiger_aero.py FONT.ttf "LINE ONE|LINE TWO" OUT WIDTH HEIGHT SAMPLES [FIRST LAST]')
FRAMES = 96; sc = new_scene(); TAU = math.tau; rng = np.random.default_rng(5)
vh = 5.6; vw = vh * W / H

gel, gb = mat('gel', (.0, .42, .95), 0, .04, Coat_Weight=1, Coat_Roughness=.02, IOR=1.5)
nt = gel.node_tree                     # deep blue at the top, bright cyan at the foot, like an aqua button
tc, sep, cr = nt.nodes.new('ShaderNodeNewGeometry'), nt.nodes.new('ShaderNodeSeparateXYZ'), nt.nodes.new('ShaderNodeValToRGB')
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .2; mr.inputs[2].default_value = .2 + .66 * vh
nt.links.new(tc.outputs['Position'], sep.inputs[0]); nt.links.new(sep.outputs[2], mr.inputs[0]); nt.links.new(mr.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], gb.inputs['Base Color'])
e = cr.color_ramp.elements; e[0].position, e[0].color = 0, (.10, .75, .01, 1); e[1].position, e[1].color = 1, (.0, .03, .62, 1); cr.color_ramp.elements.new(.42).color = (.0, .42, .85, 1)

group = link(bpy.data.objects.new('group', None)); wide, gap = .84 * vw, .02 * vh; tall = (.62 * vh - gap * (len(LINES) - 1)) / len(LINES)
for i, line in enumerate(LINES):
    o = word(line, FONT, (0, .62 * vh - tall / 2 - i * (tall + gap), wide, tall), gel, puff=1.1); o.parent = group; o.rotation_euler = (math.radians(90), 0, 0)

hill = lambda x, y: .35 * np.exp(-((x - 1.2) ** 2 + (y - 2.5) ** 2) / 9) + .10 * np.sin(x * .9 + 1) * np.cos(y * .6) - .02 * np.clip(y - 5, 0, None) ** 1.5 + .02
n = 160; X, Y = np.meshgrid(np.linspace(-14, 14, n), np.linspace(-5, 20, n)); soil, _ = mat('soil', (.03, .16, .01), 0, .9)
ix = np.arange(n * n).reshape(n, n); mesh('hill', np.stack([X, Y, hill(X, Y) - .02], -1).reshape(-1, 3), np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4), soil)
grass, gr = mat('grass', (.16, .62, .03), 0, .35, Subsurface_Weight=0, Coat_Weight=.3); nt = grass.node_tree
at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'tint'; nt.links.new(at.outputs['Color'], gr.inputs['Base Color'])
K = 260000; d = rng.random(K) ** 1.7 * 15; y = -3.2 + d; x = (rng.random(K) - .5) * (3.6 + (y + 9) * .75); z = hill(x, y); L = (.13 + .15 * rng.random(K)); w = .006 + .0011 * (y + 4); a = rng.random(K) * TAU; b = rng.normal(0, .35, (K, 2))
P = np.stack([x, y, z], 1); S = np.stack([np.cos(a) * w, np.sin(a) * w, 0 * a], 1); up = lambda f, k: np.stack([b[:, 0] * L * f ** 2, b[:, 1] * L * f ** 2, L * f], 1)
V = np.stack([P - S, P + S, P + up(.55, 0) + S * .8, P + up(.55, 0) - S * .8, P + up(1, 0)], 1).reshape(-1, 3); i0 = np.arange(K) * 5
me = bpy.data.meshes.new('grass'); me.from_pydata(V, [], [*np.stack([i0, i0 + 1, i0 + 2, i0 + 3], 1).tolist(), *np.stack([i0 + 3, i0 + 2, i0 + 4], 1).tolist()]); me.materials.append(grass); link(bpy.data.objects.new('grass', me))
t = rng.random(K)[:, None]; col = (1 - t) * [.05, .42, .015] + t * [.42, .85, .05]; c = np.ones((K, 5, 4)); c[..., :3] = col[:, None] * np.array([.35, .35, .8, .8, 1.15])[None, :, None]
me.color_attributes.new('tint', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', c.ravel().astype('f'))

bub = bpy.data.materials.new('bubble'); bub.use_nodes = True; nt = bub.node_tree; nt.nodes.clear(); N, Lk = nt.nodes, nt.links       # soap film: clear in the middle, bright and coloured at the rim
o_, mix, tr, gl, lw, fr = [N.new('ShaderNode' + s) for s in ('OutputMaterial', 'MixShader', 'BsdfTransparent', 'BsdfGlossy', 'LayerWeight', 'ValToRGB')]; gl.inputs['Roughness'].default_value = .02; lw.inputs[0].default_value = .35
ma = N.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = .85; ma.inputs[2].default_value = .16; Lk.new(lw.outputs['Facing'], ma.inputs[0]); pw = N.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.7; Lk.new(ma.outputs[0], pw.inputs[0])
Lk.new(pw.outputs[0], mix.inputs[0]); Lk.new(tr.outputs[0], mix.inputs[1]); Lk.new(gl.outputs[0], mix.inputs[2]); Lk.new(mix.outputs[0], o_.inputs[0]); Lk.new(lw.outputs['Facing'], fr.inputs[0]); Lk.new(fr.outputs[0], gl.inputs[0])
R = fr.color_ramp; R.elements[0].color = (1, 1, 1, 1); R.elements[1].color = (.7, .9, 1, 1); R.elements.new(.45).color = (.6, 1, .85, 1); R.elements.new(.62).color = (1, .7, .95, 1); R.elements.new(.8).color = (1, .95, .6, 1)
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=1, location=(0, 0, -90)); ball = bpy.context.object; ball.data.shade_smooth(); ball.data.materials.append(bub); B = []
for i in range(40):
    y = rng.uniform(-3.4, 5); r = [.42, .30, .20, .13, .09][i % 5] * rng.uniform(.8, 1.2); x = rng.uniform(-.55, .55) * vw * (y + 12.5) / 12
    if y < -.6 and abs(x) < .30 * vw: x = math.copysign(.36 * vw, x + 1e-3)                    # keep the big near ones off the words
    q = link(bpy.data.objects.new('b', ball.data)); q.scale = (r, r, r); B.append((q, x, y, rng.random(), 1 if r > .2 else 2, rng.random() * TAU))

# sky: blue to white with soft clouds, seen by the camera and by every reflection
w_ = bpy.data.worlds.new('w'); sc.world = w_; w_.use_nodes = True; t_ = w_.node_tree; N, Lk = t_.nodes, t_.links; bg = N['Background']
tc, sep, cr, mp, ns, cl, mx = [N.new('ShaderNode' + s) for s in ('TexCoord', 'SeparateXYZ', 'ValToRGB', 'Mapping', 'TexNoise', 'ValToRGB', 'MixRGB')]
Lk.new(tc.outputs['Generated'], sep.inputs[0]); Lk.new(sep.outputs[2], cr.inputs[0]); Lk.new(tc.outputs['Generated'], mp.inputs[0]); mp.inputs['Scale'].default_value = (1, 1, 2.6); Lk.new(mp.outputs[0], ns.inputs[0]); ns.inputs['Scale'].default_value = 3.2; ns.inputs['Detail'].default_value = 9; ns.inputs['Roughness'].default_value = .55
R = cr.color_ramp; R.elements[0].position, R.elements[0].color = 0, (.75, .95, 1, 1); R.elements[1].position, R.elements[1].color = .55, (.0, .05, .55, 1); R.elements.new(.18).color = (.02, .33, .95, 1)
cl.color_ramp.elements[0].position = .52; cl.color_ramp.elements[1].position = .70; Lk.new(ns.outputs[0], cl.inputs[0]); Lk.new(cl.outputs[0], mx.inputs[0]); Lk.new(cr.outputs[0], mx.inputs[1]); mx.inputs[2].default_value = (1, 1, 1, 1); Lk.new(mx.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .8
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.4; sun.angle = .03; sun.color = (1, .95, .82); so = link(bpy.data.objects.new('sun', sun)); so.rotation_euler = (math.radians(48), 0, math.radians(-38))
light((-2.5, -6, 6.5), (4, 1.2), 260, (1, 1, 1), (0, 0, 2)); camera((0, -11.6, 1.75), (0, 0, 2.28), 72, 2.8, 11.4)

def pose(t):
    a = TAU * t; group.rotation_euler = (0, 0, .10 * math.sin(a)); group.location = (0, 0, .05 * math.sin(a * 2) + .03)
    for q, x, y, p, sp_, ph in B: q.location = (x + .10 * math.sin(a * sp_ + ph), y, -.9 + ((p + sp_ * t) % 1) * 8.2)
render(OUT, W, H, SPP, A, Z, FRAMES, pose, 'None', 8, 'Standard')
