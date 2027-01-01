# A record half out of its sleeve. The poster's words are printed on the sleeve and the label.
# python record.py sleeve.png label.png OUT.png WIDTH HEIGHT SAMPLES
import sys, os, math, bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../skills/y2k-visual-styles/scripts'))
from kit import *
sleeve_png, label_png, out = map(os.path.abspath, sys.argv[1:4]); W, H, spp = map(int, sys.argv[4:7])
s = new_scene()
def image(m, b, path, rough=None):
    t = m.node_tree; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(path); i.extension = 'EXTEND'; c = t.nodes.new('ShaderNodeTexCoord'); t.links.new(c.outputs['UV'], i.inputs[0]); t.links.new(i.outputs[0], b.inputs['Base Color']); return t
# paper under everything
paper, pb = mat('paper', (.80, .085, .022), 0, .75); t = paper.node_tree
n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 160; n.inputs['Detail'].default_value = 6; bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .12; bp.inputs['Distance'].default_value = .01; t.links.new(n.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], pb.inputs['Normal'])
bpy.ops.mesh.primitive_plane_add(size=14, location=(0, 0, -.03)); bpy.context.object.data.materials.append(paper)
# vinyl: brushed rings around the centre, smoother bands between the songs
vinyl, vb = mat('vinyl', (.006, .006, .008), 0, .3, Specular_IOR_Level=.9, Anisotropic=.93); t = vinyl.node_tree; N, L = t.nodes, t.links
tg = N.new('ShaderNodeTangent'); tg.direction_type = 'RADIAL'; tg.axis = 'Z'; L.new(tg.outputs[0], vb.inputs['Tangent'])
tc = N.new('ShaderNodeTexCoord'); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(tc.outputs['Object'], ln.inputs[0]); rad = ln.outputs['Value']
cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'; mr = N.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value = 1.5; L.new(rad, mr.inputs[0]); L.new(mr.outputs[0], cr.inputs[0])
E = cr.color_ramp.elements; E[0].position, E[0].color = 0, (.10, .10, .10, 1); E[1].position, E[1].color = .40, (.27, .27, .27, 1)
for a, b in ((.52, .530), (.645, .655), (.735, .746), (.86, .870), (.972, 1)):
    E.new(a).color = (.07, .07, .07, 1)
    if b < 1: E.new(b).color = (.24 + .05 * ((a * 100) % 2), .27, .27, 1)
L.new(cr.outputs[0], vb.inputs['Roughness'])
cmb = N.new('ShaderNodeCombineXYZ'); L.new(rad, cmb.inputs[0]); rn = N.new('ShaderNodeTexNoise'); rn.inputs['Scale'].default_value = 70; rn.inputs['Detail'].default_value = 5; L.new(cmb.outputs[0], rn.inputs['Vector'])
bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .22; bp.inputs['Distance'].default_value = .012; L.new(rn.outputs[0], bp.inputs['Height']); L.new(bp.outputs[0], vb.inputs['Normal'])
def disc(name, prof, m, n=360):                                   # spin a profile (radius, height) around Z
    v = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for r, z in prof for i in range(n)]
    f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)]
    return mesh(name, v, f, m)
rec = link(bpy.data.objects.new('rec', None))
a = disc('vinyl', [(1.49, -.004), (1.503, .002), (1.503, .012), (1.495, .018), (1.46, .0165), (.55, .0165), (.53, .012), (.036, .012), (.036, -.01)], vinyl)
lab, lb = mat('label', (1, 1, 1), 0, .55); image(lab, lb, label_png)
k = 200; me = disc('label', [(.50, .0165), (.498, .0185), (.037, .0185), (.036, .012)], lab); uv = me.data.uv_layers.new()
for l in me.data.loops: p = me.data.vertices[l.vertex_index].co; uv.data[l.index].uv = (.5 + p.x / 1.0, .5 + p.y / 1.0)
a.parent = me.parent = rec; rec.location = (.16, 1.86, .03); rec.rotation_euler = (0, 0, math.radians(14))
# sleeve: two sheets of card with the record between them
card, cdb = mat('card', (1, 1, 1), 0, .5, Coat_Weight=.25, Coat_Roughness=.35); t = image(card, cdb, sleeve_png)
n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 7; n.inputs['Detail'].default_value = 8; bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .10; bp.inputs['Distance'].default_value = .02; t.links.new(n.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], cdb.inputs['Normal'])
bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=3.14, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(card)
for v in g.data.vertices:                                        # the card bulges over the record and lifts a little at the open edge
    x, y = v.co.x, v.co.y; d = math.hypot(x - .16, y - 1.86); v.co.z = .062 + .035 * max(0, 1 - (d / 1.75) ** 4) * (1 if y < 1.5 else .9) + .03 * max(0, y / 1.57) ** 6 * (1 - (x / 1.57) ** 2)
    e = min(1.57 - abs(x), y + 1.57); v.co.z -= .05 * max(0, 1 - e / .09) ** 2
so = g.modifiers.new('t', 'SOLIDIFY'); so.thickness = .012; bpy.ops.object.shade_smooth()
back, _ = mat('back', (.72, .62, .46), 0, .7); bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0)); q = bpy.context.object; q.scale = (3.13, 3.13, .012); q.data.materials.append(back)
slv = link(bpy.data.objects.new('slv', None)); g.parent = q.parent = slv; rec.parent = slv
slv.location = (.02, -.95, 0); slv.rotation_euler = (0, 0, math.radians(6))
# one window from the upper left, striped so the vinyl has something to reflect
sky([(0, (.5, .45, .42)), (.35, (1, .95, .88)), (.46, (.05, .04, .04)), (.56, (.05, .04, .04)), (.66, (1, .97, .92)), (1, (.55, .6, .7))], dim=.2, bright=1.1, wobble=.2)
light((-3.4, 5.4, 4.6), (1.4, 2.2), 430, (1, .94, .85)); light((3.2, 5.6, 5.5), (.7, 2.6), 230, (1, .9, .8)); light((4.4, 2.2, 3.0), (.5, 2.4), 120, (.8, .9, 1)); light((0, -5, 5), (5, 2), 95, (1, .95, .9))
camera((0, -1.1, 11.2), (.02, -.03, 0), 72)
s.view_settings.exposure = .15
render(out, W, H, spp, 0, None, 1, lambda q: None, look='None', bounces=6, view='Khronos PBR Neutral')
