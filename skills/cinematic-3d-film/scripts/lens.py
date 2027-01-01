# python lens.py FRAMES FPS OUT.mp4 [grain=.018 edge=.22 fringe=.0007 soft=.5 cool=.0 start=0 sound=x.wav] : what a real lens and sensor add. Only for films that should look filmed
import subprocess as S, sys, json, glob, os
import numpy as np
A = [a for a in sys.argv[1:] if '=' not in a]; O = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a); val = lambda k, d: float(O.get(k, d)); folder, fps, out = A
names = sorted(glob.glob(folder + '/*.png')); start = int(O.get('start', os.path.basename(names[0])[:-4])); J = json.loads(S.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=width,height', '-of', 'json', names[0]]))['streams'][0]; W, H = J['width'], J['height']
if len(names) != int(os.path.basename(names[-1])[:-4]) - start + 1: sys.exit('Frames are missing. Render them first.')
y, x = np.mgrid[0:H, 0:W].astype(np.float32); u, v = (x - W / 2 + .5) / (W / 2), (y - H / 2 + .5) / (W / 2); r2 = (u * u + v * v) / (1 + (H / W) ** 2); dark = 1 - val('edge', .22) * r2 ** 1.25; weight = (val('soft', .5) * np.clip(r2 * 1.5 - .35, 0, 1))[..., None]
def move(c, s):                                                           # one color a hair larger or smaller than the others, as glass does toward the corners
    X, Y = np.clip((x - W / 2) * s + W / 2, 0, W - 1.001), np.clip((y - H / 2) * s + H / 2, 0, H - 1.001); i, j = X.astype(int), Y.astype(int); a, b = X - i, Y - j; return (c[j, i] * (1 - a) + c[j, i + 1] * a) * (1 - b) + (c[j + 1, i] * (1 - a) + c[j + 1, i + 1] * a) * b
def blur(a): return (a + np.roll(a, 1, 0) + np.roll(a, -1, 0) + np.roll(a, 1, 1) + np.roll(a, -1, 1)) / 5
src = S.Popen(['ffmpeg', '-v', 'error', '-framerate', fps, '-start_number', str(start), '-i', folder + '/%04d.png', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-'], stdout=S.PIPE)
snd = ['-i', O['sound'], '-c:a', 'aac', '-b:a', '256k', '-shortest'] if 'sound' in O else []
dst = S.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb48le', '-s', f'{W}x{H}', '-r', fps, '-i', '-', *snd, '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p10le' if O.get('ten') else 'scale=out_color_matrix=bt709:out_range=tv:sws_dither=ed,format=yuv420p', '-c:v', 'libx264', '-crf', O.get('crf', '14'), '-preset', 'slow', '-tune', 'grain', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', out], stdin=S.PIPE)
g = val('grain', .018); fr = val('fringe', .0007); cool = val('cool', 0); size = max(1, round(H / 1080)); f = 0
while len(b := src.stdout.read(W * H * 6)) == W * H * 6:
    a = np.frombuffer(b, '<u2').reshape(H, W, 3).astype(np.float32) / 65535; R = np.random.default_rng(f)
    a = np.dstack([move(a[..., 0], 1 - fr), a[..., 1], move(a[..., 2], 1 + fr)]); a = a * (1 - weight) + np.dstack([blur(blur(a[..., i])) for i in range(3)]) * weight; a *= dark[..., None]; l = a @ np.float32([.21, .72, .07])
    if cool: s = np.clip(1 - l * 2.2, 0, 1)[..., None] * l[..., None] * cool; a += s * np.float32([-.35, .0, .5])
    n = R.normal(0, 1, (H // size + 1, W // size + 1, 4)).astype(np.float32).repeat(size, 0).repeat(size, 1)[:H, :W]; n = np.dstack([blur(n[..., i]) for i in range(4)]) * 1.9; n = n[..., 3:] * .8 + n[..., :3] * .45   # mostly shared, a little of its own in each color, new every frame
    a += n * (g * np.sqrt(np.clip(l, .01, 1)) * (1.25 - l))[..., None]; dst.stdin.write((np.clip(a, 0, 1) * 65535 + .5).astype('<u2').tobytes()); f += 1
dst.stdin.close(); sys.exit(dst.wait() or print(f'{f} frames, {W}x{H}, {out}'))
