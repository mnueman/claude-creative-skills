# Three small workers on a desk, each built around its own tool
# Put film.py, world.py and assets.py beside this file, and clock.json:
#   {"fps":24,"end":4,"shots":[{"id":"S1","at":0,"lens":44,"f":5}],"cues":{},"keys":[]}
# python assets.py american_walnut_veneer:1k painted_plaster_wall:1k potted_plant_01:1k
# python crew.py at=2 size=640x360 spp=32 out=test
from world import *
# three small workers on a desk, each built around its tool. 11 cm tall, camera at their height
wood = mat('wood', tex='american_walnut_veneer', size=.6, tint='#9a7a58'); wall = mat('wall', tex='painted_plaster_wall', size=1.6, tint='#565d66')
box('table', (1.8, .9, .04), (0, .1, -.02), wood, .006); box('back', (4, .1, 3), (0, 1.3, 1), wall)
steel = mat('steel', '#8d9196', .38, 1); dark = mat('dark', '#22252a', .5, .3); cream = mat('cream', '#d8cdb4', .42); red = mat('red', '#a8402c', .45); teal = mat('teal', '#3b6a68', .45); paper = mat('paper', '#e9e3d2', .9)
def lit(name, c, s): m = mat(name, c); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*hexc(c), 1); b.inputs['Emission Strength'].default_value = s; return m
eye = lit('eye', '#ffd59a', 9); done = lit('done', '#8dff9a', 5); wait_ = lit('wait', '#ff8a4a', 4)
for m in (cream, red, teal, steel): dust(m, .28)
def part(o, p): o.parent = p; return o
def worker(x, y, turn, body, wide=.05):
    e = link('w', None, (x, y, 0)); e.rotation_euler.z = math.radians(turn)
    for s in (-1, 1): part(box('foot', (.016, .026, .009), (s * .014, -.003, .0045), dark, .003), e); part(lathe('leg', [(.0045, 0), (.0045, .02)], (s * .014, 0, .008), steel, 20), e)
    part(box('torso', (wide, .036, .042), (0, 0, .048), body, .008, 5), e); part(box('belt', (wide + .002, .038, .005), (0, 0, .031), dark, .002), e); part(box('plate', (.018, .002, .012), (0, -.0185, .05), steel, .001), e)
    part(lathe('neck', [(.007, 0), (.007, .008)], (0, 0, .068), steel, 24), e); h = part(link('head', None, (0, 0, .076)), e); part(box('skull', (.04, .032, .028), (0, 0, .014), body, .009, 5), h); part(box('face', (.032, .003, .016), (0, -.0155, .014), dark, .004), h)
    for s in (-1, 1): q = part(lathe('eye', [(0, 0), (.0042, .0005), (.0042, .002), (0, .0026)], (s * .008, -.0165, .0145), eye, 24), h); q.rotation_euler.x = math.radians(90)
    part(lathe('mast', [(.0011, 0), (.0011, .016)], (.012, .004, .026), steel, 12), h); part(lathe('tip', [(0, 0), (.003, .002), (.003, .004), (0, .006)], (.012, .004, .04), eye, 20), h); return e, h
def arm(e, side, hand, w=.05):                                            # a tube from the shoulder to the hand, through a bent elbow
    a = Vector((side * (w / 2 + .003), 0, .06)); b = Vector(hand); m = (a + b) / 2 + Vector((side * .012, .004, -.012)); cu = bpy.data.curves.new('arm', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0038; cu.bevel_resolution = 5; s = cu.splines.new('NURBS'); s.points.add(3); s.use_endpoint_u = True; s.order_u = 3
    for p, v in zip(s.points, (a, mix(a, m, .9), mix(b, m, .5), b)): p.co = (*v, 1)
    part(link('arm', cu, m=dark), e); part(lathe('shoulder', [(0, -.006), (.006, -.003), (.006, .003), (0, .006)], a, steel, 24), e); part(box('hand', (.011, .012, .011), b, steel, .003), e)
# 1. the one who stamps: a press, a stack of papers, the stamp coming down
e1, h1 = worker(-.115, .0, 24, cream); arm(e1, 1, (.040, -.030, .052)); arm(e1, -1, (-.026, -.03, .04)); h1.rotation_euler = (math.radians(16), 0, math.radians(14))
box('block', (.075, .06, .022), (-.062, -.062, .011), dark, .004)
for i in range(7): q = box('sheet', (.05, .038, .0009), (-.062 + .001 * math.sin(i * 3), -.062, .0228 + i * .0011), paper, .0002, 1); q.rotation_euler.z = math.radians(4 * math.sin(i * 2.3))
bpy.context.view_layer.update(); hp = e1.matrix_world @ Vector((.040, -.030, .052))
lathe('stamp', [(.013, 0), (.013, .005), (.005, .009), (.004, .022), (.008, .029), (0, .034)], hp - Vector((0, .004, .026)), red, 40, smooth=4)
# 2. the one who pulls the big switch, its lamp just gone green
e2, h2 = worker(.075, .03, -18, red, .056); arm(e2, 1, (.050, -.014, .092), .056); arm(e2, -1, (-.034, -.006, .03), .056); h2.rotation_euler = (math.radians(-14), 0, math.radians(20))
box('panel', (.07, .03, .125), (.172, .032, .0625), steel, .006); box('slot', (.012, .004, .05), (.147, .0165, .08), dark, .002)
bpy.context.view_layer.update(); hp = e2.matrix_world @ Vector((.050, -.014, .092)); foot = Vector((.145, .016, .07)); tip = hp + (hp - foot).normalized() * .012
q = lathe('lever', [(.003, 0), (.003, (tip - foot).length - .01), (.007, (tip - foot).length - .008), (.007, (tip - foot).length), (0, (tip - foot).length + .003)], foot, red, 24); q.rotation_euler = (tip - foot).to_track_quat('Z', 'Y').to_euler()
for i, m in enumerate((done, done, done, wait_)): q = lathe('lamp', [(0, 0), (.0055, .001), (.005, .004), (0, .006)], (.19, .0165, .045 + i * .019), m, 28); q.rotation_euler.x = math.radians(90)
# 3. the one behind who carries the finished pile away
e3, h3 = worker(-.01, .17, 68, teal); arm(e3, 1, (.022, -.034, .048)); arm(e3, -1, (-.022, -.034, .048)); h3.rotation_euler = (math.radians(8), 0, 0)
for i in range(9): part(box('pile', (.05, .036, .0035), (.001 * math.sin(i * 2), -.045, .054 + i * .0037), paper, .0006, 2), e3)
model('potted_plant_01', (-.42, .42, 0), scale=.8); mug = lathe('mug', [(0, .003), (.036, .003), (.04, .012), (.04, .095), (.037, .095), (.036, .014), (0, .01)], (.34, .28, 0), cream, 64)
key = light('AREA', 'key', (-.5, -.35, .6), 9, (1, .74, .48), (.16, .16), look=(0, 0, .05)); rim = light('AREA', 'rim', (.5, .75, .5), 9, (.5, .68, 1), (.5, .2), look=(0, 0, .06)); fill = light('AREA', 'fill', (.1, -1, .25), 1.1, (.8, .88, 1), (.8, .4), look=(0, 0, .05)); fill.visible_glossy = False
back = light('AREA', 'wash', (-.9, .9, .9), 16, (1, .66, .4), (.3, .3), look=(-.2, 1.3, .25))
haze(9, skip=('eye', 'done', 'wait'), col='#1a2028'); glow(.3, .5, 1.6)
def pose(t, s, cam): aim(cam, Vector((-.06, -.52, .062)).lerp(Vector((.0, -.47, .06)), t / 4), (.03, 0, .056), (.05, .0, .07))
shoot(pose, [])
