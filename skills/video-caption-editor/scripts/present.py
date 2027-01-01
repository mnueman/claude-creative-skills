"""You talking, with graphics that land on your words. Needs ffmpeg, and: pip install opencv-python-headless pillow
present.py IN OUT.mp4 --font BOLD.ttf --cards cards.json [--words words.json] [--size 1080x1920] [--accent 6A3FD6] [--paper F6F4EE] [--ink 08080B] [--face 0.5,0.38] [--still 3.2]
cards.json: [{"at": "three", "until": 9.5, "title": "Three rules", "items": [{"text": "Be exact", "on": "exact"}, ...]}, {"at": 12, "until": 15, "big": "60 fps"}, {"at": 16, "until": 20, "image": "shot.png", "title": "..."}]
A time is a second, or a word that is spoken: "three", or "three#2" for the second time it's said. Words come from words.json: [{"w": "Hello", "s": 0.32, "e": 0.61}, ...]"""
import argparse, json, re, subprocess as sp, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
A = argparse.ArgumentParser(); a = A.add_argument
a('src'); a('out'); a('--font', required=True); a('--cards', required=True); a('--words'); a('--size', default='1080x1920'); a('--accent', default='6A3FD6'); a('--paper', default='F6F4EE'); a('--ink', default='08080B'); a('--face', default='0.5,0.38'); a('--still', type=float); o = A.parse_args()
W, H = map(int, o.size.split('x')); hexa = lambda h: tuple(int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)); ACC, PAPER, INK = map(hexa, (o.accent, o.paper, o.ink)); U = min(W, H); tall = H > W; fx, fy = map(float, o.face.split(','))
info = json.loads(sp.check_output(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', o.src])); v = next(s for s in info['streams'] if s['codec_type'] == 'video'); sound = any(s['codec_type'] == 'audio' for s in info['streams']); dur = float(info['format']['duration'])
if v.get('color_transfer') in ('arib-std-b67', 'smpte2084'): sys.exit('This is HDR. Run it through cut.py first, which converts it.')
n, d = map(int, v['avg_frame_rate'].split('/')); fps = min(60, round(n / d)); rot = next((abs(int(q['rotation'])) for q in v.get('side_data_list', []) if 'rotation' in q), 0); sw, sh = (v['height'], v['width']) if rot in (90, 270) else (v['width'], v['height'])
words = json.load(open(o.words)) if o.words else []; clean = lambda w: re.sub(r'[^\w]', '', w.lower())
def when(x):
    if isinstance(x, (int, float)): return float(x)
    w, _, nth = x.partition('#'); hit = [q['s'] for q in words if clean(q['w']) == clean(w)]
    if len(hit) < int(nth or 1): sys.exit(f'"{x}" is not in the transcript. Use another word or a time in seconds.')
    return hit[int(nth or 1) - 1]
font = lambda s: ImageFont.truetype(o.font, int(s))
def lay(text, size, width, lines=2, low=.6):                              # the biggest size that fits, on as few lines as it can
    for s in np.linspace(size, size * low, 9):
        f = font(s); out = ['']
        for w in text.split():
            if out[-1] and f.getlength(out[-1] + ' ' + w) > width: out.append(w)
            else: out[-1] = (out[-1] + ' ' + w).strip()
        if len(out) <= lines and all(f.getlength(q) <= width for q in out):
            if len(out) == 2: T = text.split(); out = min(([' '.join(T[:i]), ' '.join(T[i:])] for i in range(1, len(T))), key=lambda q: max(map(f.getlength, q)))   # two even lines, not one long and one word
            return f, out
    sys.exit(f'Too long for its card, shorten it: "{text}"')
def plate(w, h, r, fill): m = Image.new('RGBA', (int(w * 2), int(h * 2))); ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=fill); return m.resize((int(w), int(h)), Image.LANCZOS)
def lift(im, k=.016):                                                     # a soft shadow, so the card sits above the page
    p = int(U * .05); q = Image.new('RGBA', (im.width + 2 * p, im.height + 2 * p)); sh_ = Image.new('RGBA', q.size); sh_.paste((*INK, 46), (p, p + int(U * k)), im.split()[3]); q = Image.alpha_composite(q, sh_.filter(ImageFilter.GaussianBlur(U * .018))); q.alpha_composite(im, (p, p)); return q, p
def write(text, size, width, col, lines=2):
    f, L = lay(text, size, width, lines); step = f.size * 1.12; im = Image.new('RGBA', (int(width), int(step * len(L) + f.size * .25))); q = ImageDraw.Draw(im)
    for i, t in enumerate(L): q.text((width / 2, i * step), t, font=f, fill=(*col, 255), anchor='ma')
    return im
# where things go: cards in the upper part, you below (or beside, when the video is wide)
box = (W * .06, H * .475, W * .88, H * .37) if tall else (W * .56, H * .09, W * .40, H * .82); zone = (W * .07, H * .10, W * .86, H * .35) if tall else (W * .05, H * .10, W * .46, H * .74)
CARDS = []
for c in json.load(open(o.cards)):
    s, e = when(c['at']), when(c['until']); X, Y, ZW, ZH = zone; parts = []
    if e - s < 1: sys.exit(f'A card needs at least a second on screen: {c}')
    if c.get('big'): im = write(c['big'], U * .30, ZW, ACC, 1 if len(c['big'].split()) == 1 else 2); parts.append([im, 0, s])
    if c.get('title'): parts.insert(0, [write(c['title'], U * .082, ZW, INK), 0, s])
    for i, it in enumerate(c.get('items', [])):
        t = when(it['on']) if 'on' in it else s + .35 + .3 * i; f, L = lay(it['text'], U * .052, ZW - U * .19); h = max(U * .112, f.size * 1.18 * len(L) + U * .05); im = plate(ZW, h, U * .032, (255, 255, 255, 255)); q = ImageDraw.Draw(im); k = U * .062; b = plate(k, k, k * .32, (*ACC, 255)); im.alpha_composite(b, (int(U * .03), int((h - k) / 2)))
        q.text((U * .03 + k / 2, h / 2), str(i + 1), font=font(k * .58), fill=(255, 255, 255, 255), anchor='mm')
        for j, x in enumerate(L): q.text((U * .125, h / 2 + (j - (len(L) - 1) / 2) * f.size * 1.18), x, font=f, fill=(*INK, 255), anchor='lm')
        parts.append([*lift(im), t])
    if c.get('image'):
        im = Image.open(c['image']).convert('RGBA'); room = ZH - sum(p[0].height + U * .02 for p in parts); z = min(ZW / im.width, room / im.height); im = im.resize((int(im.width * z), int(im.height * z)), Image.LANCZOS); m = plate(im.width, im.height, U * .032, (255, 255, 255, 255)); m.paste(im, (0, 0), Image.composite(im.split()[3], Image.new('L', im.size), m.split()[3])); parts.append([*lift(m), s + .3])
    gap = U * .022; tot = sum(p[0].height - 2 * p[1] for p in parts) + gap * (len(parts) - 1)
    if tot > ZH * 1.03: sys.exit(f'These cards are too tall for their space, use fewer or shorter ones: {c.get("title") or c}')
    y = Y + (ZH - tot) / 2
    for p in parts: im, pad, t = p; p += [int(X + (ZW - im.width) / 2), int(y - pad)]; y += im.height - 2 * pad + gap
    late = [p[2] for p in parts if p[2] > e - .6]
    if late: sys.exit(f'Something in this card arrives at {max(late):.1f} s, too late to be read before {e:.1f} s: {c.get("title") or c}')
    CARDS.append((s, e, [(np.asarray(p[0], np.float32), *p[2:]) for p in parts]))
CARDS.sort(key=lambda c: c[0])
LINES = []                                                                # captions: two to four words, the spoken one in the accent color
for w in words:
    if LINES and len(LINES[-1]) < 4 and sum(len(x['w']) + 1 for x in LINES[-1]) + len(w['w']) <= 20 and w['s'] - LINES[-1][-1]['e'] < .5 and not re.search(r'[.,?!]$', LINES[-1][-1]['w']): LINES[-1].append(w)
    else: LINES.append([w])
CAP = {}
def caption(i, j):
    if (i, j) not in CAP:
        L = LINES[i]; f = font(U * .078); sp_ = f.getlength(' '); tw = sum(f.getlength(x['w']) for x in L) + sp_ * (len(L) - 1); p = int(U * .03); im = Image.new('RGBA', (int(tw) + 4 * p, int(f.size * 1.25) + 2 * p)); q = ImageDraw.Draw(im); x = 2 * p
        for k, w in enumerate(L):
            g = f.getlength(w['w'])
            if k == j: im.alpha_composite(plate(g + p, f.size * 1.16, U * .018, (*ACC, 255)), (int(x - p / 2), int(p + f.size * .05)))
            q.text((x, p + f.size * .99), w['w'], font=f, anchor='ls', fill=(255, 255, 255, 255), stroke_width=0 if k == j else max(2, int(U * .005)), stroke_fill=(10, 10, 12, 255)); x += g + sp_
        if im.width > W * .9: im = im.resize((int(W * .9), int(im.height * W * .9 / im.width)), Image.LANCZOS)
        CAP[i, j] = np.asarray(im, np.float32)
    return CAP[i, j]
ease = lambda p: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, p))); out3 = lambda p: 1 - (1 - min(1, max(0, p))) ** 3
def put(img, s, x, y, al=1.):
    x, y = int(round(x)), int(round(y)); x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + s.shape[1]), min(H, y + s.shape[0])
    if x1 > x0 and y1 > y0 and al > 0: q = s[y0 - y:y1 - y, x0 - x:x1 - x]; m = q[..., 3:] * (al / 255); img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - m) + q[..., :3] * m
def frame(src, t):
    p = max([0] + [ease((t - s + .28) / .42) * (1 - ease((t - e) / .42)) for s, e, _ in CARDS])            # 0: you fill the picture, 1: you are in the window
    for (s, e, _), (s2, _, _) in zip(CARDS, CARDS[1:]):
        if s2 - e < 1.2 and e - .1 < t < s2 + .2: p = 1                                                   # no jumping out and back in between close cards
    x, y, w, h = (q * p + z * (1 - p) for q, z in zip(box, (0, 0, W, H))); r = U * .045 * p; asp = w / h; cw = min(sw, sh * asp); ch = cw / asp; q = 1 + .3 * p * (sw > sh); cw /= q; ch /= q; cx = min(max(fx * sw - cw / 2, 0), sw - cw); cy = min(max(fy * sh - ch * .38, 0), sh - ch); k = w / cw
    M = np.float32([[k, 0, x - cx * k], [0, k, y - cy * k]])
    if k < .6: f_ = max(1, int(round(.8 / k))); src = cv2.blur(src, (f_, f_))
    sub = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_CUBIC if k > 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    if p > 0:
        gx, gy = np.abs(np.arange(W) + .5 - x - w / 2) - w / 2 + r, np.abs(np.arange(H) + .5 - y - h / 2) - h / 2 + r; dist = np.hypot(np.maximum(gx, 0)[None], np.maximum(gy, 0)[:, None]) + np.minimum(np.maximum(gx[None], gy[:, None]), 0) - r; m = np.clip(.5 - dist, 0, 1)[..., None].astype(np.float32); sub = sub * m + np.float32(PAPER) * (1 - m)
    for s, e, parts in CARDS:
        if s - .1 < t < e + .2:
            for im, at, px, py in parts: q = out3((t - at + .06) / .34); gone = ease((t - e) / .18); put(sub, im, px, py + (1 - q) * U * .05 - gone * U * .03, min(1, q * 1.6) * (1 - gone))
    for i, L in enumerate(LINES):
        end = min(L[-1]['e'] + .3, LINES[i + 1][0]['s'] if i + 1 < len(LINES) else 1e9)
        if L[0]['s'] <= t < end: c = caption(i, max([j for j, x in enumerate(L) if x['s'] <= t])); cxm = W / 2 * (1 - p) + (x + w / 2) * p; put(sub, c, min(max(cxm - c.shape[1] / 2, W * .03), W * .97 - c.shape[1]), H * ((.70 * (1 - p) + .775 * p) if tall else .80) - c.shape[0] / 2)
    return np.clip(sub, 0, 255).astype(np.uint8)
rd = sp.Popen(['ffmpeg', '-v', 'error', *(['-ss', str(o.still)] if o.still is not None else []), '-i', o.src, '-vf', f'fps={fps}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=sp.PIPE); get = lambda: rd.stdout.read(sw * sh * 3)
if o.still is not None: Image.fromarray(frame(np.frombuffer(get(), np.uint8).reshape(sh, sw, 3), o.still)).save(o.out); rd.kill(); sys.exit()
wr = sp.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', *(['-i', o.src, '-map', '0:v', '-map', '1:a:0', '-c:a', 'aac', '-b:a', '192k'] if sound else []), '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', o.out], stdin=sp.PIPE); f = 0
while len(b := get()) == sw * sh * 3: wr.stdin.write(frame(np.frombuffer(b, np.uint8).reshape(sh, sw, 3), f / fps).tobytes()); f += 1
wr.stdin.close(); wr.wait(); print(f'{f} frames, {f / fps:.1f} s, {len(CARDS)} cards, {W}x{H}: {o.out}')
