# Y2K chrome: inflated chrome lettering on blue quilted vinyl, with chrome sparkles. Loops in 4 seconds at 24 fps.
# Still: python y2k_chrome.py FONT.ttf "LINE ONE|LINE TWO" out.png 1080 1350 48
# Loop:  python y2k_chrome.py FONT.ttf "LINE ONE|LINE TWO" frames 720 900 16 0 95
from kit import *
FONT, LINES, OUT, W, H, SPP, A, Z = args('python y2k_chrome.py FONT.ttf "LINE ONE|LINE TWO" OUT WIDTH HEIGHT SAMPLES [FIRST LAST]')
FRAMES = 96; new_scene(); TAU = math.tau
chrome, _ = mat('chrome', (.93, .95, .99), 1, .05, Thin_Film_Thickness=460, Thin_Film_IOR=1.4)
pink, _ = mat('pink', (1, .05, .32), .55, .12, Coat_Weight=1)
vinyl, vb = mat('vinyl', (.01, .13, .85), 0, .16, Coat_Weight=1, Coat_Roughness=.03, Subsurface_Weight=.25)
vb.inputs['Subsurface Radius'].default_value = (.1, .3, 1)

vh = 5.6; vw = vh * W / H                                       # what the camera sees, in scene units
wide, gap = .86 * vw, .02 * vh; tall = (.74 * vh - gap * (len(LINES) - 1)) / len(LINES)
group = link(bpy.data.objects.new('group', None))
for i, line in enumerate(LINES):
    o = word(line, FONT, (0, .37 * vh - tall / 2 - i * (tall + gap), wide, tall), chrome); o.parent = group

n = 700; s = 11; g = np.linspace(-s / 2, s / 2, n); X, Y = np.meshgrid(g, g); cell = .92      # quilted vinyl: diamonds pulled down at the buttons
u, v = (X + Y) / cell, (X - Y) / cell
puff = (np.abs(np.sin(np.pi * u / 1.0)) * np.abs(np.sin(np.pi * v / 1.0))) ** .42; Zs = -1.25 + .34 * puff + .012 * nd.gaussian_filter(np.random.default_rng(3).normal(size=X.shape), 9) * 9
ix = np.arange(n * n).reshape(n, n); F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
mesh('vinyl', np.stack([X, Y, Zs], -1).reshape(-1, 3), F, vinyl)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=.075); stud = bpy.context.object; stud.data.materials.append(chrome); stud.data.shade_smooth()
for a in range(-9, 10):
    for b in range(-9, 10):
        p = ((a + b) * cell / 2, (a - b) * cell / 2)
        if abs(p[0]) < 4 and abs(p[1]) < 4.2: q = link(bpy.data.objects.new('stud', stud.data)); q.location = (*p, -1.2)
stud.location = (0, 0, -50)

q = np.mgrid[-1:1:500j, -1:1:500j]; star = ((np.abs(q[0]) + 1e-6) ** .5 + (np.abs(q[1]) + 1e-6) ** .5 < .97).astype(float)         # four-point sparkle
stars = []
for (x, y, z, size, m) in [(-.38, .41, 1.1, 1.05, chrome), (.37, -.37, 1.3, 1.4, chrome), (-.40, -.43, .8, .6, pink), (.41, .43, .8, .55, pink)]:
    o = inflate(star, size, (0, 0), m, .8); o.location = (x * vw, y * vh, z); stars.append(o)

light((-3.4, 3.6, 3.4), (3.4, .7), 520, (1, 1, 1)); light((3.8, .6, 2.6), (.5, 4.4), 230, (.6, .8, 1)); light((0, -4.6, 1.8), (5, .5), 150, (1, .25, .6)); light((-1, 1, 7), (3, 3), 120, (.8, .9, 1))
turn = sky([(0, (1, .12, .5)), (.24, (1, .55, .8)), (.36, (1, 1, 1)), (.43, (.01, .02, .12)), (.49, (.02, .06, .22)), (.53, (.6, .85, 1)), (.70, (1, 1, 1)), (.84, (.03, .10, .35)), (1, (.3, .6, 1))])
camera((0, -1.3, 9.6), (0, 0, 0), 60, 2.0, 9.2)

def pose(t):
    a = TAU * t; group.rotation_euler = (.07 * math.cos(a), .20 * math.sin(a), 0); turn.inputs['Rotation'].default_value = (.16 * math.cos(a), 0, .22 * math.sin(a))
    for i, o in enumerate(stars): o.rotation_euler = (0, .5 * math.sin(a + i), (1 if i % 2 else -1) * TAU / 4 * t); f = 1 + .10 * math.sin(a * 2 + i * 1.7); o.scale = (f, f, f)
render(OUT, W, H, SPP, A, Z, FRAMES, pose, 'None', 6, 'Khronos PBR Neutral')
