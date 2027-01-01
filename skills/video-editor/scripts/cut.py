"""Cut, reframe, caption and level recorded footage in one pass. Needs ffmpeg; opencv only for --frame.
cut.py IN OUT [--keep 0-12.5,20-41] [--words words.json] [--gap 0.45] [--frame 1080x1920] [--face 0.5]
       [--captions FONT.ttf "Family Name"] [--accent FFD400] [--title "TEXT"] [--lufs -14]"""
import argparse, json, re, subprocess as sp, sys, tempfile, pathlib
A = argparse.ArgumentParser(); a = A.add_argument
a('src'); a('out'); a('--keep'); a('--words'); a('--gap', type=float, default=.45); a('--frame')
a('--face', type=float); a('--captions', nargs=2); a('--accent', default='FFD400'); a('--title')
a('--lufs', type=float, default=-14); o = A.parse_args()
def run(*c): return sp.run([str(x) for x in c], capture_output=True, text=True)
def ff(*c):
    r = run('ffmpeg', '-hide_banner', '-nostdin', '-y', *c)
    if r.returncode: sys.exit(r.stderr[-1500:])
    return r.stderr
info = json.loads(run('ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', o.src).stdout)
v = next(s for s in info['streams'] if s['codec_type'] == 'video'); dur = float(info['format']['duration'])
sound = any(s['codec_type'] == 'audio' for s in info['streams'])
tmp = pathlib.Path(tempfile.mkdtemp()); W, H = v['width'], v['height']
rot = next((abs(int(d['rotation'])) for d in v.get('side_data_list', []) if 'rotation' in d), 0)
if rot in (90, 270): W, H = H, W                      # phones store portrait video sideways
n, d = map(int, v['avg_frame_rate'].split('/')); fps = min(60, round(n / d)) if d and n else 30
hdr = v.get('color_transfer') in ('arib-std-b67', 'smpte2084')
words = json.load(open(o.words)) if o.words else []   # [{"w": "Hello", "s": 0.32, "e": 0.61}, ...]

# 1. what stays: the ranges asked for, minus dead air
keep = [tuple(map(float, k.split('-'))) for k in o.keep.split(',')] if o.keep else [(0, dur)]
if words:
    talk = []
    for w in words:
        if talk and w['s'] - talk[-1][1] <= o.gap: talk[-1][1] = max(talk[-1][1], w['e'])
        else: talk.append([w['s'], w['e']])
    talk = [(max(0, s - .10), min(dur, e + .20)) for s, e in talk]
elif sound and o.gap:
    log = ff('-i', o.src, '-af', f'silencedetect=noise=-35dB:d={o.gap}', '-f', 'null', '-')
    quiet = list(zip(map(float, re.findall(r'silence_start: (-?[\d.]+)', log)), map(float, re.findall(r'silence_end: ([\d.]+)', log) + [dur])))
    talk, at = [], 0
    for s, e in quiet: talk.append((at, s + .15)); at = max(0, e - .10)
    talk.append((at, dur))
else: talk = [(0, dur)]
segs = [(max(s, x), min(e, y)) for s, e in keep for x, y in talk if min(e, y) - max(s, x) > .2]
merged = []
for s, e in segs:
    if merged and merged[-1][0] <= s <= merged[-1][1]: merged[-1] = (merged[-1][0], max(e, merged[-1][1]))
    else: merged.append((s, e))
segs = [(round(s * fps) / fps, round(e * fps) / fps) for s, e in merged]
if not segs: sys.exit('nothing left to keep')

# 2. one still crop per segment, centred on the face
fw, fh = map(int, o.frame.split('x')) if o.frame else (W // 2 * 2, H // 2 * 2)
scale = max(fw / W, fh / H); vw, vh = fw / scale, fh / scale
def face(s, e):
    if o.face is not None: return o.face
    if not o.frame or vw >= W - 2: return .5
    import cv2
    det = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'); cap = cv2.VideoCapture(o.src); xs = []
    for i in range(9):
        cap.set(cv2.CAP_PROP_POS_MSEC, 1000 * (s + (e - s) * (i + .5) / 9)); ok, im = cap.read()
        if not ok: continue
        k = 640 / im.shape[1]; g = cv2.cvtColor(cv2.resize(im, None, fx=k, fy=k), cv2.COLOR_BGR2GRAY)
        f = det.detectMultiScale(g, 1.1, 6, minSize=(40, 40))
        if len(f): x, y, w, h = max(f, key=lambda r: r[2]); xs.append((x + w / 2) / 640)
    return sorted(xs)[len(xs) // 2] if len(xs) > 2 else None
xs, last = [], None
for s, e in segs:
    x = face(s, e)
    if x is None: print(f'no face found {s:.1f}-{e:.1f}: using {"the last position" if last else "the middle"}')
    last = x if x is not None else (last or .5)
    if xs and abs(last - xs[-1]) < .04: last = xs[-1]  # ignore tiny moves, they read as a mistake
    xs.append(last)

# 3. captions, timed to the cut
def t(x): return f'{int(x // 3600)}:{int(x // 60 % 60):02}:{x % 60:05.2f}'
def bgr(h): return f'&H{h[4:6]}{h[2:4]}{h[0:2]}&'
subs = None
if o.captions or o.title:
    font, fam = o.captions or (None, 'Sans'); u = min(fw, fh); out, at = [], 0
    for s, e in segs:
        out += [dict(w=w['w'].strip(), s=w['s'] - s + at, e=w['e'] - s + at) for w in words if w['s'] >= s - .05 and w['e'] <= e + .05]; at += e - s
    lines = []
    for w in out:
        L = lines[-1] if lines else None
        if L and len(L) < 4 and sum(len(x['w']) + 1 for x in L) + len(w['w']) <= 18 and w['s'] - L[-1]['e'] < .5 and not re.search(r'[.,?!]$', L[-1]['w']): L.append(w)
        else: lines.append([w])
    side = int(.08 * fw); low = int((.27 if fh > fw else .08) * fh); ev = []   # clear of the app's buttons and text
    if o.captions:
        for i, L in enumerate(lines):
            end = min(L[-1]['e'] + .35, lines[i + 1][0]['s'] if i + 1 < len(lines) else at)
            for j, w in enumerate(L):
                txt = ' '.join(f'{{\\c{bgr(o.accent)}}}{x["w"]}{{\\c&HFFFFFF&}}' if x is w else x['w'] for x in L)
                ev.append(f'Dialogue: 0,{t(w["s"] if j else L[0]["s"])},{t(L[j + 1]["s"] if j + 1 < len(L) else end)},Cap,,0,0,0,,{txt}')
    if o.title: ev.append(f'Dialogue: 1,0:00:00.00,{t(min(3, at))},Top,,0,0,0,,{{\\fad(0,200)}}{o.title}')
    st = lambda name, size, al, mv: f'Style: {name},{fam},{size},&HFFFFFF&,&HFFFFFF&,&H101010&,&H90000000&,0,0,0,0,100,100,0,0,1,{u * .006:.1f},{u * .002:.1f},{al},{side},{side},{mv},1'
    subs = tmp / 'c.ass'; subs.write_text('\n'.join(['[Script Info]', f'PlayResX: {fw}', f'PlayResY: {fh}', 'WrapStyle: 0', '[V4+ Styles]',
        'Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding',
        st('Cap', int(u * .11), 2, low), st('Top', int(u * .095), 8, int(.16 * fh if fh > fw else .07 * fh)), '[Events]',
        'Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text', *ev]), encoding='utf-8')
    if font: (tmp / 'f').mkdir(); (tmp / 'f' / pathlib.Path(font).name).write_bytes(open(font, 'rb').read())

# 4. one pass: trim, tone-map HDR, crop, join, captions
tone = 'zscale=t=linear:npl=203,format=gbrpf32le,tonemap=mobius:desat=0,zscale=p=bt709:t=bt709:m=bt709:r=tv,' if hdr else ''
g = []
for i, ((s, e), x) in enumerate(zip(segs, xs)):
    cx = min(max(x * W - vw / 2, 0), W - vw)
    g.append(f'[0:v]fps={fps},trim={s}:{e},setpts=PTS-STARTPTS,{tone}crop={int(vw)}:{int(vh)}:{int(cx)}:{int((H - vh) * .4)},scale={fw}:{fh}:flags=lanczos,setsar=1,format=yuv420p[v{i}]')
    if sound: g.append(f'[0:a:0]atrim={s}:{e},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={max(0, e - s - .012):.3f}:d=0.012[a{i}]')
k = len(segs); g.append(''.join(f'[v{i}]' + (f'[a{i}]' if sound else '') for i in range(k)) + f'concat=n={k}:v=1:a={int(sound)}[v]' + ('[a]' if sound else ''))
if subs: g.append(f"[v]ass={subs}:fontsdir={tmp / 'f'}[vo]")
(tmp / 'g').write_text(';\n'.join(g)); mid = tmp / 'mid.mkv'
ff('-i', o.src, '-filter_complex_script', tmp / 'g', '-map', '[vo]' if subs else '[v]', *(['-map', '[a]', '-c:a', 'pcm_s16le', '-ar', 48000] if sound else []),
   '-c:v', 'libx264', '-crf', 17, '-preset', 'medium', '-pix_fmt', 'yuv420p', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', mid)

# 5. measure loudness, then set it
lev = f'loudnorm=I={o.lufs}:TP=-1.5:LRA=11'
if sound:
    m = json.loads(re.findall(r'\{[^{}]+\}', ff('-i', mid, '-af', lev + ':print_format=json', '-f', 'null', '-'))[-1])
    lev += f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
ff('-i', mid, '-c:v', 'copy', *(['-af', lev, '-ar', 48000, '-c:a', 'aac', '-b:a', '192k'] if sound else []), '-movflags', '+faststart', o.out)

# 6. check what was written
r = json.loads(run('ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', o.out).stdout); L = float(r['format']['duration'])
print(f'{dur:.1f}s -> {L:.1f}s, {k} pieces, {fw}x{fh} {fps} fps' + (', HDR converted' if hdr else ''))
if sound: print('loudness', re.findall(r'I:\s+(-?[\d.]+) LUFS', ff('-i', o.out, '-af', 'ebur128', '-f', 'null', '-'))[-1], 'LUFS')
sheet = str(pathlib.Path(o.out).with_suffix('')) + '-sheet.jpg'
ff('-i', o.out, '-vf', f'fps=12/{L},scale=300:-2,tile=6x2', '-frames:v', 1, '-update', 1, sheet); print('look at', sheet)
