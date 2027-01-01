"""Soundtrack kit: place recorded sounds and orchestra notes on a beat grid, then mix and master.
from mixer import *; start(bpm=120, beats=16); fx('cinematic-slam-big', 4); play('cello', [36, 48], 4, 4); finish('mix.wav')"""
import glob, json, os, re, subprocess, numpy as np
from scipy import signal as sg
from scipy.ndimage import minimum_filter1d, uniform_filter1d
R, LIB, rng, db = 48000, os.environ.get('SOUNDS', 'sounds'), np.random.default_rng(3), lambda x: 10 ** (x / 20)
def start(bpm, beats, tail=1.5):
    global B, N, BUS, SEND, KICKS, HITS, USED, KIT, NOTES, cache, turn
    B = 60 / bpm; N = int((beats * B + tail) * R); BUS = {b: np.zeros((N, 2)) for b in ('drums', 'music', 'fx', 'hits')}; SEND = np.zeros((N, 2)); KICKS, HITS, USED, NOTES, cache, turn = [], [], set(), {}, {}, {}
    KIT = {s['id']: s for s in json.load(open(LIB + '/sfx-kit/sounds.json'))['sounds']}
def filt(a, kind, hz, order=2): return sg.sosfilt(sg.butter(order, hz / (R / 2), kind, output='sos'), a, axis=0)
def rate(a, r): q = np.linspace(0, len(a) - 1, int(len(a) / r)); return np.stack([np.interp(q, np.arange(len(a)), a[:, c]) for c in (0, 1)], 1)
def read(p, trim=False):
    USED.add(p); a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(R), '-'], capture_output=True, check=True).stdout, 'f4').reshape(-1, 2).astype(float)
    if trim: k = np.abs(a).max(1); a = a[max(0, np.argmax(k > k.max() * .02) - 96):]
    return a
def put(a, t, bus, g=0, pan=0, room=None):                       # t in seconds, g in dB, room is the reverb send in dB
    a = a * db(g) * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * 1.414; i = int(round(t * R)); a = a[max(0, -i):]; i = max(0, i); a = a[:max(0, N - i)]
    BUS[bus][i:i + len(a)] += a
    if room is not None: SEND[i:i + len(a)] += a * db(room)
def fx(name, beat, g=0, r=1, bus='fx', pan=0, room=-14, fade=None):   # a named sound from the kit: its sync point lands on the beat
    s = KIT[name]; a = cache.setdefault(name, None); a = cache[name] = read(LIB + '/sfx-kit/' + s['file']) if a is None else a; a = rate(a, r)
    if fade: n = min(len(a), int(fade * R)); a = a[:n] * np.linspace(1, 0, n)[:, None] ** 1.5
    put(a, beat * B - (s['sync'].get('at') or 0) / r, bus, g, pan, room)
def hit(name, beat, g=3, r=1, breath=.07): fx(name, beat, g, r, 'hits', room=-12); HITS.append((beat, breath))   # big moments: everything ducks for a breath, then it lands
def rec(path, beat, g=-6, r=1, bus='hits', room=-8, end=False, fade=None):   # any other file; end=True puts its loudest point on the beat, for swells
    a = read(sorted(glob.glob(LIB + '/' + path, recursive=True))[0], True); a = rate(a / np.abs(a).max() * .5, r); at = uniform_filter1d(np.abs(a).mean(1), 2400).argmax() if end else 0
    if end: a = a[:at + 2400].copy(); a[-2400:] *= np.linspace(1, 0, 2400)[:, None]
    if fade: n = min(len(a), int(fade * R)); a = a[:n] * np.linspace(1, 0, n)[:, None] ** 1.5
    put(a, beat * B - at / R, bus, g, 0, room)
def kick(beat, g=0): KICKS.append(beat); t = np.arange(int(.3 * R)) / R; a = np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 28)))) * np.exp(-t * 11) * .7; put(np.repeat(a[:, None], 2, 1), beat * B, 'drums', g)
V = 'VSCO-2-CE/'; INST = {k: (V + 'Strings/' + d, lag, pan) for k, d, lag, pan in (('cello', 'Cello Section/susvib', .11, .3), ('cello_short', 'Cello Section/spic', 0, .3), ('viola', 'Viola Section/susvib', .1, .1), ('viola_short', 'Viola Section/spic', 0, .1), ('violin', 'Violin Section/susVib', .09, -.35), ('violin_short', 'Violin Section/Spic', 0, -.35), ('violin_tremolo', 'Violin Section/Trem', .05, -.35), ('bass', 'Solo Contrabass/SusVib', .12, .4))}
INST.update({k: (V + 'Brass/' + d, lag, pan) for k, d, lag, pan in (('horn', 'F Horn/sus', .05, -.25), ('trombone', 'Tenor Trombone/sus', .04, .25), ('trombone_short', 'Tenor Trombone/stac', 0, .25), ('tuba', 'Tuba/sus', .05, .15))}); PC = {n: i for i, n in enumerate('C C# D D# E F F# G G# A A# B'.split())}
def takes(inst):                                                 # this library's C2 is MIDI 60, two octaves off the usual count
    if inst not in NOTES: NOTES[inst] = [(int(q[2]) * 12 + PC[q[1]] + 24, int(q[3]), p) for p in sorted(glob.glob(f'{LIB}/{INST[inst][0]}/*.wav')) if (q := re.search(r'_([A-G]#?)(-?\d)_v(\d)', p))]
    return NOTES[inst]
def play(inst, notes, beat, beats, g=-16, loud=.7, rel=.4, swell=None, room=-8):   # notes are MIDI numbers, 60 is middle C. swell fades in over that many beats
    for m in [notes] if isinstance(notes, int) else notes:
        T = takes(inst); d = min(abs(t[0] - m) for t in T); c = [t for t in T if abs(t[0] - m) == d]; vs = sorted({t[1] for t in c}); v = vs[round(loud * (len(vs) - 1))]; c = [t for t in c if t[1] == v]; k = (inst, m); turn[k] = turn.get(k, -1) + 1; n0, _, p = c[turn[k] % len(c)]
        if (p, m) not in cache: a = rate(read(p, True)[:9 * R], 2 ** ((m - n0) / 12)); cache[p, m] = a / np.sqrt((a[:int(.8 * R)] ** 2).mean()) * .1
        n = min(len(cache[p, m]), int((beats * B + rel) * R)); a = cache[p, m][:n].copy(); q = min(n, int(rel * R)); a[-q:] *= np.linspace(1, 0, q)[:, None] ** 1.6
        if swell: z = min(n, int(swell * B * R)); a[:z] *= np.linspace(.04, 1, z)[:, None] ** 1.7
        put(a, beat * B - (0 if swell else INST[inst][1]) + rng.normal(0, .003), 'music', g + 6, INST[inst][2], room)
def finish(out, lufs=-14):
    g = np.random.default_rng(1); n = int(2.6 * R); t = np.arange(n)[:, None] / R; w = g.normal(size=(n, 2)); ir = filt(filt(w, 'lowpass', 4500, 1) * np.exp(-t * 2.6) + w * .2 * np.exp(-t * 6), 'highpass', 180); ir /= np.sqrt((ir ** 2).sum(0)).mean()
    wet = np.stack([sg.fftconvolve(SEND[:, c], ir[:, c])[:N] for c in (0, 1)], 1); duck = np.ones(N)
    for b in KICKS: i = int(b * B * R); e = min(N, i + int(.26 * R)); duck[i:e] = np.minimum(duck[i:e], 1 - .55 * np.exp(-np.arange(e - i) / (.085 * R)))
    mix = BUS['drums'] + BUS['hits'] + filt(BUS['fx'], 'highpass', 45) + (filt(BUS['music'], 'highpass', 35) + wet * .8) * duck[:, None]
    for b, d in HITS: i = int(b * B * R) - 120; j = i - int(d * R); k = int(.02 * R); mix[max(0, j):i] *= .25; mix[i:i + 100] *= np.linspace(.25, 1, 100)[:, None]; mix[max(0, j - k):j] *= np.linspace(1, .25, k)[-j if j < 0 else 0:][:max(0, j - max(0, j - k)), None]
    low = filt(mix, 'lowpass', 120); mix += low.mean(1, keepdims=True) - low; mix *= .45 / np.sqrt(np.sort((mix ** 2).mean(1))[-N // 20:].mean()) * .8; mix = np.tanh(mix); la = 192   # lows to the middle, soft clip, limiter
    need = np.minimum(1, .84 / np.maximum(np.abs(sg.resample_poly(mix, 2, 1, axis=0)).max(1)[::2][:N], 1e-9)); mix *= uniform_filter1d(minimum_filter1d(need, 2 * la), la)[:, None]; k = int(.8 * R); mix[-k:] *= np.linspace(1, 0, k)[:, None]
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'f64le', '-ar', str(R), '-ac', '2', '-i', '-', '-af', f'loudnorm=I={lufs}:TP=-1.5:LRA=20', '-ar', str(R), out], stdin=subprocess.PIPE); p.communicate(mix.astype('<f8').tobytes()); json.dump(sorted(USED), open(out + '.sources.json', 'w'), indent=1); print(len(USED), 'recordings used, limiter works', f'{100 * (need < .97).mean():.0f}% of the time (keep it under 10)')
