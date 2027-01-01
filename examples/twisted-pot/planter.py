# A twisted, scalloped plant pot that prints without supports. Millimetres.  python planter.py planter.stl
import sys, numpy as np, trimesh
H, WALL, FLOOR, HOLE, N, M = 92.0, 2.5, 3.0, 5.0, 480, 124
th = np.linspace(0, 2 * np.pi, N, endpoint=False)
def outer(z):
    q = z / H; base = 37 + 13 * np.sin(np.pi * (.12 + .62 * q)); twist = .55 * np.sin(np.pi * q)
    lobes = np.abs(np.sin(6 * (th + twist))) ** .8; return base + 3.6 * lobes
def ring(r, z): return np.stack([r * np.cos(th), r * np.sin(th), np.full(N, z)], 1)
zs = np.linspace(0, H, M); R = [ring(np.full(N, HOLE), 0.0)] + [ring(outer(z), z) for z in zs]
inner = [z for z in zs[::-1] if z > FLOOR + .2] + [FLOOR]
R += [ring(outer(z) - WALL, z) for z in inner] + [ring(np.full(N, HOLE), FLOOR)]
v = np.concatenate(R); f = []; i = np.arange(N); j = (i + 1) % N; K = len(R)
for k in range(K):
    a, b = k * N, ((k + 1) % K) * N; f += [np.stack([a + i, b + j, a + j], 1), np.stack([a + i, b + i, b + j], 1)]
m = trimesh.Trimesh(v, np.concatenate(f), process=False); 
if m.volume < 0: m.invert()
n = m.face_normals; c = m.triangles_center; down = (n[:, 2] < -.5) & (c[:, 2] > .3)
steep = np.degrees(np.arcsin(np.clip(-n[c[:, 2] > .3, 2], -1, 1))).max()
print('watertight', m.is_watertight, 'bodies', m.body_count, 'size', m.extents.round(1), 'cm3', round(m.volume / 1000, 1), 'steepest overhang from vertical', round(float(steep), 1))
m.export(sys.argv[1])
