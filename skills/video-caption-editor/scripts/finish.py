"""finish.py VIDEO OUT [--music song.mp3] [--drop 12.5] [--hit 41.2] [--voice voice.json] [--sounds marks.json] [--lufs -14]
Fits a song to the exact length on bar lines, sets narration on its steps, puts sounds on exact frames, ducks and levels the mix.
--drop  second of the video where the song's big moment should land. --hit  where that moment is in the song (found if left out)
voice.json [{"file": "1.wav", "at": 0.4, "until": 6.0}]    marks.json [{"t": 1.25, "kind": "click"}]   kinds: click key pop whoosh hit, or "file": "x.wav" """
import argparse, json, re, subprocess as sp, sys, tempfile, pathlib
import numpy as np
A = argparse.ArgumentParser(); a = A.add_argument; a('video'); a('out'); a('--music'); a('--drop', type=float); a('--hit', type=float); a('--voice'); a('--sounds'); a('--lufs', type=float, default=-14); a('--bed', type=float, default=-20); o = A.parse_args()
R = 48000; sh = lambda *c: sp.run([str(x) for x in c], capture_output=True)
def load(f, *extra):
    x = np.frombuffer(sh('ffmpeg', '-v', 'error', '-i', f, *extra, '-f', 'f32le', '-ac', 2, '-ar', R, '-').stdout, np.float32); return x.reshape(-1, 2).astype(np.float64)
rms = lambda x: np.sqrt((x ** 2).mean() + 1e-12); db = lambda d: 10 ** (d / 20)
def loud(x): h = rms(x.reshape(-1, 2)); w = x[:len(x) // 4800 * 4800].reshape(-1, 4800, 2); l = np.sqrt((w ** 2).mean((1, 2))); l = l[l > h * .3]; return np.sqrt((l ** 2).mean()) if len(l) else h
T = float(sh('ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', o.video).stdout); N = round(T * R); mix = np.zeros((N, 2))
own = load(o.video, '-map', '0:a:0?') if b'audio' in sh('ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type', '-of', 'csv=p=0', o.video).stdout else np.zeros((0, 2))
mix[:min(N, len(own))] += own[:N]
def put(x, t, g=1): i = round(t * R); x = x[max(0, -i):]; i = max(0, i); x = x[:max(0, N - i)]; mix[i:i + len(x)] += x * g
# narration: silence trimmed, each line on its step, never running into the next
if o.voice:
    L = json.loads(open(o.voice).read()); here = pathlib.Path(o.voice).parent
    for k, l in enumerate(L):
        x = load(here / l['file']); e = np.abs(x).max(1) > max(.01, .03 * np.abs(x).max()); i = np.where(e)[0]; x = x[max(0, i[0] - 1200):i[-1] + 4800]; end = l.get('until', L[k + 1]['at'] - .15 if k + 1 < len(L) else T - .2); room = end - l['at']; d = len(x) / R
        if d > room:
            sp_ = min(1.1, d / room); tmp = tempfile.mktemp('.wav'); sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(R), '-i', '-', '-af', f'atempo={sp_:.4f}', tmp], input=x.astype(np.float32).tobytes()); x = load(tmp)
            print(f'line {k + 1}: {d:.1f} s into {room:.1f} s, sped up {100 * (sp_ - 1):.0f}%' + ('' if len(x) / R <= room + .05 else f'. STILL {len(x) / R - room:.1f} s TOO LONG: shorten the words or hold the picture'))
        put(x, l['at'], db(-20) / loud(x))
speech = mix.copy()
# sounds: made here, so nothing to license. About 10 dB under whatever is playing
if o.sounds:
    rng = np.random.default_rng(3); t_ = lambda d: np.arange(int(d * R)) / R; here = pathlib.Path(o.sounds).parent
    def band(x, lo, hi): F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / R); F[(f < lo) | (f > hi)] = 0; return np.fft.irfft(F, len(x))
    def make(kind):
        if kind == 'click': t = t_(.05); x = band(rng.normal(size=len(t)), 1800, 6500) * np.exp(-t * 190) + .5 * np.sin(6.283 * 320 * t) * np.exp(-t * 130)
        elif kind == 'key': t = t_(.04); x = band(rng.normal(size=len(t)), 1200 + 900 * rng.random(), 5200) * np.exp(-t * 230) * .5
        elif kind == 'pop': t = t_(.12); x = np.sin(6.283 * (420 * t + 1500 * t * t)) * np.exp(-t * 38) * np.minimum(1, t * 400)
        elif kind == 'whoosh': t = t_(.5); x = band(rng.normal(size=len(t)), 250, 3200) * np.sin(np.pi * t / .5) ** 3
        elif kind == 'hit': t = t_(.9); x = np.sin(6.283 * (48 * t + 14 * np.exp(-t * 16) * -1)) * np.exp(-t * 6) + .25 * band(rng.normal(size=len(t)), 90, 1800) * np.exp(-t * 28)
        else: sys.exit(f'unknown sound {kind}')
        x[-240:] *= np.linspace(1, 0, 240); return np.repeat((x / np.abs(x).max())[:, None], 2, 1)
    for m in json.loads(open(o.sounds).read()): x = load(here / m['file']) if 'file' in m else make(m['kind']); lead = .25 if m.get('kind') == 'whoosh' else .012; put(x, m['t'] - lead, db({'click': -21, 'key': -29, 'pop': -22, 'whoosh': -25, 'hit': -14}.get(m.get('kind'), -18) + m.get('db', 0)))
# music: keep the real beginning and the real ending, join them once or more where two bars sound alike
if o.music:
    import librosa
    S = load(o.music); S = S[np.argmax(np.abs(S).max(1) > .004):]; y = librosa.resample(S.mean(1).astype(np.float32), orig_sr=R, target_sr=22050); D = len(S) / R
    on = librosa.onset.onset_strength(y=y, sr=22050); bpm, bt = librosa.beat.beat_track(onset_envelope=on, sr=22050, units='time', trim=False); gap = np.median(np.diff(bt)); low = librosa.feature.melspectrogram(y=y, sr=22050, n_mels=8, fmax=200).sum(0); at = librosa.time_to_frames(bt, sr=22050)
    ph = max(range(4), key=lambda p: low[np.minimum(at[p::4] + 1, len(low) - 1)].mean() + on[np.minimum(at[p::4], len(on) - 1)].mean() * low.mean() / on.mean()); bars = bt[ph::4]
    C = librosa.feature.chroma_cqt(y=y, sr=22050); M = librosa.feature.mfcc(y=y, sr=22050, n_mfcc=12)[1:]; E = librosa.feature.rms(y=y)[0]; n_ = min(C.shape[1], M.shape[1], len(E)); X = np.vstack([C[:, :n_], M[:, :n_] / 60, 3 * E[:n_] / E.max()])
    look = lambda t: X[:, max(0, int(librosa.time_to_frames(t, sr=22050))):][:, :int(gap * 4 * 43)].mean(1); sig = np.array([look(b) for b in bars]); be = np.array([E[int(b * 43.07):int((b + 4 * gap) * 43.07)].mean() if b < D - 1 else 0 for b in bars])
    s0 = 0.
    if o.drop is not None: hit = o.hit if o.hit is not None else bars[1:][np.argmax(np.diff(be))]; hit = bars[np.argmin(np.abs(bars - hit))] if o.hit is None else o.hit; s0 = hit - o.drop; print(f'the song lifts at {hit:.2f} s, placed at {o.drop:.2f} s')
    lead = max(0, -s0); s0 = max(0, s0); want = T - lead; keepto = (hit + 8 * gap) if o.drop is not None else 8 * gap; segs, pos = [], s0
    while True:                                          # segs: (from, to) in the song
        left = want - sum(b - a_ for a_, b in segs); best = None
        for i, p in enumerate(bars):
            if p <= pos + gap or (not segs and p < min(keepto, D * .5)): continue
            for j, q in enumerate(bars):
                if abs(i - j) < 2 or D - q < 4 * gap: continue
                miss = abs((p - pos) + (D - q) - left); cost = np.linalg.norm(sig[i] - sig[j]) + max(0, miss - .05) * (.9 if miss < 2.5 * gap else 9)
                if best is None or cost < best[0]: best = (cost, p, q, miss)
        if abs(D - pos - left) < 2 * gap: segs.append((pos, D)); break
        if best is None: sys.exit('the song is too short or has no clear beat: pick another')
        if best[3] < 2.5 * gap: segs += [(pos, best[1]), (best[2], D)]; break
        far = bars[bars < D - 4 * gap][-1]; near = min((b for b in bars if b > s0 + 4 * gap and b < far - 8 * gap), key=lambda b: np.linalg.norm(look(b) - look(far)), default=None)
        if near is None or len(segs) > 20: sys.exit('the song is too short to loop cleanly: pick a longer one')
        segs.append((pos, far)); pos = near                # too short: go round again
    out = np.zeros((0, 2)); f = int(.03 * R)
    for a_, b in segs:
        x = S[int(a_ * R):int(b * R) + f].copy()
        if len(out): w = np.linspace(0, 1, f)[:, None]; out[-f:] = out[-f:] * np.cos(w * np.pi / 2) + x[:f] * np.sin(w * np.pi / 2); out = np.vstack([out, x[f:]])
        else: out = x
    off = len(out) / R - want; r_ = np.clip(len(out) / R / want, .97, 1.03)
    if abs(off) > .05: tmp = tempfile.mktemp('.wav'); sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(R), '-i', '-', '-af', f'atempo={r_:.5f}', tmp], input=out.astype(np.float32).tobytes()); out = load(tmp)
    if o.drop is not None and lead == 0: out[:int(.25 * R)] *= np.linspace(0, 1, int(.25 * R))[:, None]
    left = len(out) / R - want; cut = int(want * R); out = out[:cut]
    if left > .05: z = min(len(out), int(1.2 * R)); out[-z:] *= np.linspace(1, 0, z)[:, None] ** 1.5
    print(f'{60 * (len(bt) - 1) / (bt[-1] - bt[0]):.0f} bpm. Joins at ' + (', '.join(f'{lead + (sum(b - a_ for a_, b in segs[:k + 1])) / r_:.2f} s' for k in range(len(segs) - 1)) or 'none') + f'. Tempo changed {100 * (r_ - 1):+.1f}%. ' + ('Ends with a fade' if left > .05 else "Ends on the song's own ending" + (f', {-left:.1f} s before the picture does' if left < -.15 else '')))
    talk = rms(speech) > 1e-4; bed = np.zeros((N, 2)); i = round(lead * R); out = out[:N - i]; bed[i:i + len(out)] = out * db(o.bed + (6 if not talk else 0)) / loud(out)
    if talk:                                             # under the voice: 9 dB down, quick to duck and slow to come back
        w = 480; e = np.sqrt((speech[:N // w * w].reshape(-1, w, 2) ** 2).mean((1, 2))) > db(-42); g = np.zeros(len(e)); c = 0.
        ahead = np.array([e[k:k + 15].any() for k in range(len(e))])
        for k, v in enumerate(ahead): c += ((1. if v else 0.) - c) * (.18 if v else .025); g[k] = c
        bed *= db(-9 * np.interp(np.arange(N), np.arange(len(g)) * w, g))[:, None]
    mix += bed
    bt2 = [lead + sum(y_ - x_ for x_, y_ in segs[:k]) + b - a_ for k, (a_, e_) in enumerate(segs) for b in bt if a_ <= b < e_]; pathlib.Path(o.out).with_suffix('.beats.json').write_text(json.dumps([round(b / r_ if b > lead else b, 3) for b in bt2 if b < T]))
wav = tempfile.mktemp('.wav'); pk = max(1, np.abs(mix).max()); sp.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(R), '-i', '-', '-c:a', 'pcm_f32le', wav], input=(mix / pk).astype(np.float32).tobytes())
lev = f'loudnorm=I={o.lufs}:TP=-1.5:LRA=11'; m = json.loads(re.findall(r'\{[^{}]+\}', sh('ffmpeg', '-hide_banner', '-i', wav, '-af', lev + ':print_format=json', '-f', 'null', '-').stderr.decode())[-1])
lev += f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.8:level=false"
r = sh('ffmpeg', '-v', 'error', '-y', '-i', o.video, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', lev, '-ar', R, '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', o.out)
if r.returncode: sys.exit(r.stderr.decode()[-800:])
q = sh('ffmpeg', '-hide_banner', '-i', o.out, '-af', 'ebur128=peak=true', '-f', 'null', '-').stderr.decode(); print(f"{T:.1f} s, loudness {re.findall(r'I: +(-?[0-9.]+) LUFS', q)[-1]} LUFS, peak {re.findall(r'Peak: +(-?[0-9.]+)', q)[-1]} dBFS")
