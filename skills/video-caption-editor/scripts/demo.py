"""demo.py DIR OUT.mp4 [--size 1920x1080] [--bg 101418] [--font FILE.ttf] [--zoom 1.7] [--speed 1]
Turns what record.mjs saved into a film: the camera moves to what matters, the cursor is drawn large and smooth, captions sit under the window."""
import argparse, json, subprocess as sp, pathlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
A = argparse.ArgumentParser(); a = A.add_argument; a('dir'); a('out'); a('--size', default='1920x1080'); a('--bg', default='101418'); a('--font'); a('--zoom', type=float, default=1.7); a('--speed', type=float, default=1)
o = A.parse_args(); D = pathlib.Path(o.dir); J = json.loads((D / 'log.json').read_text()); W, H = map(int, o.size.split('x')); w, h = J['width'], J['height']; fps = 60
bg = tuple(int(o.bg[i:i + 2], 16) for i in (4, 2, 0)); dark = sum(bg) < 380; steps = [l for l in J['log'] if l['do'] == 'step']; aims = [l for l in J['log'] if l['do'] == 'aim']; says = any(s.get('say') for s in steps)
pad = round(.055 * min(W, H)); foot = round(.11 * H) if says else 0; fit = min((W - 2 * pad) / w, (H - 2 * pad - foot) / h); cw, ch = round(w * fit), round(h * fit); ox, oy = (W - cw) // 2, (H - foot - ch) // 2
# the camera: a spring that chases whatever is being used or looked at
def aim(t):
    cur = [s for s in aims if s['t'] <= t]
    if not cur or not cur[-1]['box'] or t > steps[-1]['end'] - .2: return 1, w / 2, h / 2
    b = cur[-1]['box']; z = max(1, min(o.zoom, .8 * w / b['width'], .8 * h / b['height'])); cx, cy = b['x'] + b['width'] / 2, b['y'] + b['height'] / 2
    return z, np.clip(cx, w / 2 / z, w - w / 2 / z), np.clip(cy, h / 2 / z, h - h / 2 / z)
def cursor(t):
    pos = None
    for l in J['log']:
        if l['do'] != 'move': continue
        if pos is None: pos = l['from']
        if t >= l['end']: pos = l['to']
        elif t >= l['t']: u = (t - l['t']) / (l['end'] - l['t']); e = 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2; return [l['from'][i] + (l['to'][i] - l['from'][i]) * e for i in (0, 1)]
    return pos
S = 4; arrow = np.array([(0, 0), (0, 17), (4, 13.3), (6.7, 19.4), (9.4, 18.2), (6.8, 12.3), (12.3, 12.3)]); k = H / 1080 * 1.9
im = Image.new('RGBA', (int(16 * k * S), int(23 * k * S))); d = ImageDraw.Draw(im); pts = [tuple((q + 1.5) * k * S) for q in arrow]
d.polygon(pts, fill='black'); d.line(pts + pts[:2], fill='white', width=int(1.4 * k * S), joint='curve'); cur_im = np.array(im.resize((im.width // S, im.height // S), Image.LANCZOS)).astype(np.float32)
def paste(f, im, x, y, al=1):
    x, y = int(round(x)), int(round(y)); hh, ww = im.shape[:2]; x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + ww), min(H, y + hh)
    if x0 >= x1 or y0 >= y1: return
    q = im[y0 - y:y1 - y, x0 - x:x1 - x]; m = q[..., 3:] / 255 * al; f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - m) + q[..., 2::-1] * m
cards = {}
def card(txt):
    if txt not in cards:
        size = round(.042 * H); F = ImageFont.truetype(o.font, size) if o.font else ImageFont.load_default(size)
        while F.getlength(txt) > W - 2 * pad and size > 12: size -= 2; F = ImageFont.truetype(o.font, size) if o.font else ImageFont.load_default(size)
        c = Image.new('RGBA', (int(F.getlength(txt)) + 8, int(size * 1.5))); ImageDraw.Draw(c).text((4, size * .15), txt, font=F, fill='white' if dark else '#111'); cards[txt] = np.array(c).astype(np.float32)
    return cards[txt]
mask = np.zeros((ch, cw), np.float32); r = round(.012 * H); cv2.rectangle(mask, (r, 0), (cw - r, ch), 1, -1); cv2.rectangle(mask, (0, r), (cw, ch - r), 1, -1); [cv2.circle(mask, c, r, 1, -1, cv2.LINE_AA) for c in [(r, r), (cw - r - 1, r), (r, ch - r - 1), (cw - r - 1, ch - r - 1)]]
base = np.zeros((H, W, 3), np.float32); base[:] = bg; sh = np.zeros((H, W), np.float32); sh[oy + r:oy + r + ch, ox:ox + cw] = mask[:min(ch, H - oy - r)]; base *= 1 - .45 * cv2.GaussianBlur(sh, (0, 0), 2.2 * r)[..., None]
ff = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', o.out], stdin=sp.PIPE)
cam = np.array([1, w / 2, h / 2], float); vel = np.zeros(3); i, shot, last = 0, None, -1; N = int(J['len'] / o.speed * fps); sub = 4
for n in range(N):
    t = n / fps * o.speed; goal = np.array(aim(t + .1), float)
    for _ in range(sub): dt = 1 / fps / sub; vel += ((goal - cam) * 42 - vel * 13) * dt; cam += vel * dt      # no overshoot, about 0.7 s to arrive
    while i + 1 < len(J['frames']) and J['frames'][i + 1][1] <= t: i += 1
    if i != last: shot = cv2.imread(str(D / 'f' / J['frames'][i][0])); last = i
    q = shot.shape[1] / w; z = max(1, cam[0]); vw, vh = w / z, h / z; x0, y0 = np.clip(cam[1] - vw / 2, 0, w - vw), np.clip(cam[2] - vh / 2, 0, h - vh); s = cw / vw
    M = np.array([[s / q, 0, -x0 * s], [0, s / q, -y0 * s]], np.float32); small = shot if s / q > .6 else cv2.GaussianBlur(shot, (0, 0), .45 * q / s)
    win = cv2.warpAffine(small, M, (cw, ch), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); f = base.copy(); m = mask[..., None]
    c = cursor(t); click = [l for l in J['log'] if l['do'] == 'click' and 0 <= t - l['t'] < .45]
    f[oy:oy + ch, ox:ox + cw] = f[oy:oy + ch, ox:ox + cw] * (1 - m) + win * m
    if click: g = (t - click[-1]['t']) / .45; X, Y = (click[-1]['at'][0] - x0) * s + ox, (click[-1]['at'][1] - y0) * s + oy; ring = f.copy(); cv2.circle(ring, (int(X), int(Y)), int(H * (.012 + .03 * (1 - (1 - g) ** 3))), (255, 160, 60), max(2, H // 300), cv2.LINE_AA); f += (ring - f) * (1 - g)
    px, py = (c[0] - x0) * s, (c[1] - y0) * s; typed = [l['t'] for l in J['log'] if l['do'] == 'key' and l['t'] <= t]; moved = max([l['t'] for l in J['log'] if l['do'] == 'move' and l['t'] <= t], default=0)
    hide = min(1, (t - min([x for x in typed if x > moved], default=9e9)) / .25) if typed else 0         # out of the way while typing
    if 0 <= px < cw and 0 <= py < ch and hide < 1: paste(f, cur_im, px + ox - 1.5 * k, py + oy - 1.5 * k, 1 - max(0, hide))
    for s_ in steps:
        if s_.get('say') and s_['t'] <= t < s_['end'] + .1: al = min(1, (t - s_['t']) / .2, max(0, (s_['end'] + .1 - t) / .2)); im = card(s_['say']); paste(f, im, (W - im.shape[1]) / 2, oy + ch + (H - oy - ch - im.shape[0]) / 2, al)
    ff.stdin.write(f.clip(0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait(); fx = [dict(t=round(l['t'] / o.speed, 3), kind=l['do']) for l in J['log'] if l['do'] in ('click', 'key')]; pathlib.Path(o.out).with_suffix('.sounds.json').write_text(json.dumps(fx))
words = [(s['say'], s['end'] - s['t']) for s in steps if s.get('say')]; [print(f'caption too short to read ({d / o.speed:.1f} s): {x}') for x, d in words if d / o.speed < .5 + .27 * len(x.split())]
print(f'{N / fps:.1f} s, {W}x{H}, {len(fx)} sound marks')
