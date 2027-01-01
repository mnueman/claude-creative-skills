# An old television left in a stony field switches itself on at dusk
# Put film.py, world.py and assets.py beside this file, and clock.json:
#   {"fps":24,"end":5,"shots":[{"id":"S1","at":0,"lens":40,"f":2.8}],"cues":{},"keys":[]}
# python assets.py Television_01:2k qwantani_dusk_2_puresky:4k rocky_trail:2k namaqualand_stones_01:1k grass_medium_01:1k wild_rooibos_bush:1k dry_branches_medium_01:1k
# node shots.mjs tv.html screen 5 24 640x480 && python dusk.py at=4 size=640x360 spp=32 out=test
# The model has a maker's name printed on it. Paint it out of the three pictures in assets/Television_01/textures first
from world import *
KW = dict(bumps=.07, hills=70, flat=.9)
sky('qwantani_dusk_2_puresky', glow=60, strength=.2)
soil = patchy(mat('soil', tex='rocky_trail', size=2.2, bump=1.1)); ground(soil, **KW)
tv = model('Television_01', (0, 0, -.012), turn=-14); tv.rotation_euler.x = math.radians(1.6); tv.rotation_euler.y = math.radians(-2.2)
m = next(x for x in bpy.data.materials if 'elevision' in x.name); n = m.node_tree; b = n.nodes['Principled BSDF']
uv = n.nodes.new('ShaderNodeUVMap'); mp = n.nodes.new('ShaderNodeMapping'); U0, U1, V0, V1 = .035, .349, .050, .285
mp.inputs['Scale'].default_value = (-1 / (U1 - U0), -1 / (V1 - V0), 1); mp.inputs['Location'].default_value = (U1 / (U1 - U0), V1 / (V1 - V0), 0)
i = n.nodes.new('ShaderNodeTexImage'); im = bpy.data.images.load(os.path.abspath('screen/0000.png')); im.source = 'SEQUENCE'; i.image = im; i.extension = 'CLIP'; iu = i.image_user; iu.frame_start = 0; iu.frame_offset = -1; iu.frame_duration = len(os.listdir('screen')); iu.use_auto_refresh = True
n.links.new(uv.outputs[0], mp.inputs[0]); n.links.new(mp.outputs[0], i.inputs[0]); n.links.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 2.; dust(m, .75)
spill = light('AREA', 'spill', (0, 0, 0), 0, (1, .62, .4), size=(.3, .24)); spill.parent = tv; spill.location = (-.07, -.28, .24); spill.rotation_euler = (math.radians(-90), 0, 0); spill.visible_camera = False; spill.visible_glossy = False
stones = parts('namaqualand_stones_01'); grass = parts('grass_medium_01', '#c9a877'); bush = parts('wild_rooibos_bush', '#b89f80'); twigs = parts('dry_branches_medium_01')
lane = [(0, 0, .42), (.0, -.75, .38), (.15, -1.5, .34), (.25, -2.3, .5)]
scatter(stones, 500, .4, 9, (.25, 1.1), lane, .02, seed=3, **KW); scatter(stones, 700, .35, 5, (.08, .3), lane[:1], .0, seed=4, **KW)
plants = scatter(grass, 1500, .5, 26, (.7, 1.35), lane, .01, clump=.5, seed=5, **KW); scatter(grass, 2600, 14, 90, (1, 1.8), (), .01, clump=.2, seed=6, **KW)
plants += scatter(bush, 190, 2.4, 60, (.8, 2.), lane, .02, clump=.3, seed=7, **KW); scatter(twigs, 16, .6, 6, (.5, 1.), lane, .0, seed=8, **KW)
haze(150, low=.35, skip=(m.name,)); glow(.3, .6, 1.2)
plants = [o for o in plants if o.location.y > -1.7 and o.location.length < 6]
def pose(t, s, cam):
    wind(plants, t)
    p = k(t, 0, 5.6, 'io') * .9 + t * .02; h = handheld(t, .004)
    aim(cam, Vector((.42, -2.55, .30)).lerp(Vector((.26, -1.72, .27)), p) + h, Vector((.06, 0, .30)) + h * .4, focus=(-.02, -.24, .25), roll=.5 * math.sin(t * .8))
    on = clamp((t - 1.2) / .3); rnd = random.Random(int(t * FPS)); spill.data.energy = 2.6 * on * (1 + .25 * (rnd.random() - .5) * (1 if t < 2.6 else .25))
    c = k(t, 1.9, .9); spill.data.color = (1, mix(.95, .55, c), mix(1.05, .32, c))
shoot(pose, plants)
