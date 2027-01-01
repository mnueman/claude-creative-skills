# One old thing in a dark room: a warm flame against cool window light
# Put film.py, world.py and assets.py beside this file, and clock.json:
#   {"fps":24,"end":4,"shots":[{"id":"S1","at":0,"lens":58,"f":2.2}],"cues":{},"keys":[]}
# python assets.py vintage_oil_lamp:1k american_walnut_veneer:1k painted_plaster_wall:1k
# python lamp.py at=3.5 size=640x360 spp=32 out=test
from world import *
wood = mat('wood', tex='american_walnut_veneer', size=.6, tint='#8a6a4c'); wall = mat('wall', tex='painted_plaster_wall', size=1.6, tint='#6d7680')
box('table', (1.6, .7, .04), (0, 0, -.02), wood, .006); box('back', (4, .1, 3), (0, 1.1, 1), wall); box('side', (.1, 4, 3), (-1.5, 0, 1), wall)
lamp = model('vintage_oil_lamp', (.06, 0, 0), turn=25, scale=.45)
for m in bpy.data.materials:
    if 'lamp' in m.name and 'glass' not in m.name.lower(): dust(m, .45)
for o in list(sc.objects):
    if 'flame' in o.name: bpy.data.objects.remove(o)
    elif 'glass' in o.name: o.data.materials[0] = mat('chimney', '#ffffff', .05, Transmission_Weight=1, IOR=1.12, Specular_IOR_Level=.6); o.visible_shadow = False
fl = mat('flame', '#ff9a3c'); b = fl.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .42, .10, 1); b.inputs['Emission Strength'].default_value = 60
lathe('flame', [(0, 0), (.0055, .006), (.0065, .012), (.004, .024), (0, .036)], (.06, 0, .214), fl, 32, smooth=6)
warm = light('POINT', 'warm', (.06, 0, .214 + .02), 5.5, (1, .52, .2), .012); warm.visible_camera = False
win = light('AREA', 'window', (-1.3, .25, .75), 34, (.45, .62, 1), (.5, .9), look=(0, 0, .1)); win.visible_camera = False
book = mat('cover', '#3c1f1c', .7); page = mat('pages', '#cbb893', .9)
for i, (x, y, r, h, w, d) in enumerate(((-.19, .05, 12, .034, .15, .21), (-.185, .055, -6, .026, .135, .19))):
    z = 0 if i == 0 else .034
    for nm, s, m, dz in (('a', (w, d, .003), book, .0015), ('b', (w, d, .003), book, h - .0015), ('p', (w - .008, d - .01, h - .006), page, h / 2)): q = box(nm, s, (x, y, z + dz), m, .001); q.rotation_euler.z = math.radians(r)
haze(26, skip=('flame',), col='#141c2a'); glow(.35, .6, 1.5)
def pose(t, s, cam):
    warm.data.energy = 5.5 * (1 + .06 * math.sin(t * 11) + .04 * math.sin(t * 23)); aim(cam, Vector((-.34, -1.05, .23)).lerp(Vector((-.27, -.9, .22)), t / 4), (-.02, 0, .15), (.05, -.04, .17))
shoot(pose, [])
