"""measure.py CLIP --from 2.10 --to 2.80 [--box x,y,w,h]
Reads the length and easing of one move out of a screen recording. Needs ffmpeg, numpy, pillow.
Give it a window that starts just before the move and ends after it settles, and a box around the moving part."""
import argparse, io, subprocess as sp, sys, json
import numpy as np
from PIL import Image
A = argparse.ArgumentParser(); A.add_argument('clip'); A.add_argument('--from', dest='a', type=float, required=True)
A.add_argument('--to', dest='b', type=float, required=True); A.add_argument('--box'); o = A.parse_args()
v = json.loads(sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,avg_frame_rate', '-of', 'json', o.clip], capture_output=True, text=True).stdout)['streams'][0]
n, d = map(int, v['avg_frame_rate'].split('/')); fps = n / d; W, H = v['width'], v['height']
vf = ''
if o.box: x, y, W, H = map(int, o.box.split(',')); vf = f'crop={W}:{H}:{x}:{y},'
raw = sp.run(['ffmpeg', '-v', 'error', '-ss', str(o.a), '-i', o.clip, '-t', str(o.b - o.a), '-vf', vf + 'format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
if len(F) < 5: sys.exit('fewer than five frames: widen the window or record at 60 fps')
first, last = F[0], F[-1]
if np.abs(last - first).max() < 12: sys.exit('the first and last frames look the same: pick a window that ends before it moves back')
def edges(f):                                           # box of everything that differs from the empty start
    m = np.abs(f - first) > 14; ys, xs = np.where(m.any(1))[0], np.where(m.any(0))[0]
    return (xs[0], ys[0], xs[-1] + 1, ys[-1] + 1) if len(xs) else None
D = last - first; fade = np.array([(f - first).ravel() @ D.ravel() / (D.ravel() @ D.ravel()) for f in F])
def profile(f, ax):                                     # where the picture sits along one axis
    w = np.abs(f - np.median(f)).sum(ax); return (w * np.arange(len(w))).sum() / max(w.sum(), 1)
tracks = {'mix of fade and move': fade, 'centre x': np.array([profile(f, 0) for f in F]), 'centre y': np.array([profile(f, 1) for f in F])}
E = [edges(f) for f in F]
if all(e is not None for e in E[len(E) // 2:]):
    for i, k in enumerate(['left edge', 'top edge', 'right edge', 'bottom edge']): tracks[k] = np.array([np.nan if e is None else e[i] for e in E], float)
def bez(p, t):
    x1, y1, x2, y2 = p; u = np.linspace(0, 1, 401); c = lambda a, b: 3 * a * u * (1 - u) ** 2 + 3 * b * u * u * (1 - u) + u ** 3
    return np.interp(t, c(x1, x2), c(y1, y2))
NAMED = {'linear': (0, 0, 1, 1), 'ease': (.25, .1, .25, 1), 'ease-out': (0, 0, .58, 1), 'ease-in-out': (.42, 0, .58, 1), 'ease-in': (.42, 0, 1, 1)}
GRID = [(a, b, c, 1) for a in np.arange(0, .9, .1) for b in (0, .2, .4, .6, .8, 1) for c in np.arange(0, 1.01, .1)]
print(f'{len(F)} frames at {fps:g} fps, so times are good to about {1000 / fps:.0f} ms')
for name, s in tracks.items():
    ok = ~np.isnan(s); a, b = s[ok][0], s[ok][-1]
    if name != 'mix of fade and move' and abs(b - a) < (4 if 'centre' in name else 12): continue
    p = (s - a) / (b - a); moving = np.where(ok & (np.abs(p - np.nan_to_num(np.roll(p, 1), nan=0)) > .002))[0]; moving = moving[moving > 0]
    if len(moving) < 3: continue
    i0 = moving[0] - 1; over = np.nanmax(p); best = (9, None, 0)
    y = np.nan_to_num(p[i0:]); t = np.arange(len(y)) / fps
    for i1 in range(3, len(y) + 1):
        L = i1 / fps
        if L < .5 * (moving[-1] - i0) / fps: continue
        for q in list(NAMED.values()):
            e = np.sqrt(np.mean((bez(q, np.clip(t / L, 0, 1)) - y) ** 2))
            if e < best[0] - (.004 if best[1] in NAMED.values() else 0): best = (e, q, L)
    L0 = best[2]
    for L in np.arange(max(3, round(L0 * fps * .6)), round(L0 * fps * 2.2) + 1) / fps:
        for q in GRID:
            e = np.sqrt(np.mean((bez(q, np.clip(t / L, 0, 1)) - y) ** 2))
            if e < best[0] - (.004 if best[1] in NAMED.values() else 0): best = (e, q, L)
    label = next((k for k, q in NAMED.items() if q == best[1]), 'cubic-bezier(%s)' % ', '.join(f'{z:.1f}' for z in best[1]))
    print(f'{name:22} {a:7.1f} to {b:7.1f}  starts {o.a + i0 / fps:.2f} s  half way at {1000 * np.interp(.5, np.maximum.accumulate(y), t):.0f} ms, 90% at {1000 * np.interp(.9, np.maximum.accumulate(y), t):.0f}  best fit {1000 * best[2]:.0f} ms {label}' + (f'  overshoots {100 * (over - 1):.0f}%, so likely a spring' if over > 1.02 else '') + ('' if best[0] < .03 else f'  poor fit ({best[0]:.2f}), check by eye'))
