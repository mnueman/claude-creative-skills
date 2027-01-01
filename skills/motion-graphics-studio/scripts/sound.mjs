// node sound.mjs reel.json out.wav : drums, riser, hits and whooshes made from maths, on the same beat grid as the picture
import fs from 'node:fs';
const {bpm, seconds, cues, drums = [0, 0]} = JSON.parse(fs.readFileSync(process.argv[2])), R = 48000, B = 60 / bpm, n = Math.ceil(seconds * R), L = new Float32Array(n), Rr = new Float32Array(n);
let z = 7; const noise = () => ((z = Math.imul(z, 1664525) + 1013904223 | 0) / 2 ** 31), T = Math.PI * 2;
const add = (at, len, gain, pan, f) => { const s = Math.round(at * R); for (let i = 0; i < len * R; i++) { const j = s + i; if (j < 0) continue; if (j >= n) break; const v = f(i / R, i) * gain; L[j] += v * (1 - Math.max(0, pan)); Rr[j] += v * (1 + Math.min(0, pan)); } };
const lp = () => { let y = 0; return (v, c) => y += c * (v - y); };                       // one-pole low-pass, c 0..1
const S = {
  kick: t => add(t, .32, .85, 0, u => Math.sin(T * (48 * u + 9 * (1 - Math.exp(-u * 28)))) * Math.exp(-u * 11)),
  hat: (t, p) => { let a = 0; add(t, .05, .13, p, u => { const v = noise(), h = v - a; a = v; return h * Math.exp(-u * 90); }); },
  clap: t => { const f = lp(); add(t, .18, .4, 0, u => { const v = noise(); return (v - f(v, .15)) * Math.exp(-u * 24); }); },
  bass: (t, f) => { const q = lp(); add(t, B * .9, .3, 0, u => q(((u * f) % 1) * 2 - 1, .05 + .12 * Math.exp(-u * 9)) * Math.min(1, u * 200) * Math.exp(-u * 3.2)); },
  tick: t => add(t, .09, .3, 0, u => Math.sin(T * 1400 * u) * Math.exp(-u * 60)),
  hit: t => { const f = lp(); add(t, 1.1, .8, 0, u => (Math.sin(T * (38 * u + 7 * (1 - Math.exp(-u * 14)))) + .8 * f(noise(), .5 * Math.exp(-u * 7))) * Math.exp(-u * 3.6)); },
  drop: t => add(t, 1.4, .5, 0, u => Math.sin(T * (55 * u + 22 * (1 - Math.exp(-u * 3)))) * Math.exp(-u * 2.2)),
  rise: t => { const f = lp(), D = B; add(t, D, .4, 0, u => { const p = u / D, v = noise(); return (v - f(v, .5 - .45 * p)) * p * p * Math.min(1, (1 - p) * 40); }); },      // ends on the next beat
  whoosh: t => { const f = lp(), g = lp(); add(t - .18, .5, .8, 0, u => { const p = u / .5; return g(f(noise(), .04 + .3 * Math.sin(p * Math.PI)), .5) * Math.sin(p * Math.PI) ** 2; }); }};
for (let b = drums[0]; b < drums[1]; b += .5) { const i = Math.round((b - drums[0]) * 2); if (i % 2 === 0) S.kick(b * B); S.hat((b + (i % 2 ? 0 : .25)) * B, i % 4 < 2 ? -.3 : .3); if (i % 4 === 2) S.clap(b * B); S.bass(b * B, [55, 55, 65.4, 49][(i >> 3) % 4] * (i % 4 === 3 ? 2 : 1)); }
for (const [b, name] of cues) S[name](b * B);
const o = Buffer.alloc(44 + n * 4); o.write('RIFF'); o.writeUInt32LE(36 + n * 4, 4); o.write('WAVEfmt ', 8); o.writeUInt32LE(16, 16); o.writeUInt16LE(1, 20); o.writeUInt16LE(2, 22); o.writeUInt32LE(R, 24); o.writeUInt32LE(R * 4, 28); o.writeUInt16LE(4, 32); o.writeUInt16LE(16, 34); o.write('data', 36); o.writeUInt32LE(n * 4, 40);
for (let i = 0; i < n; i++) { const e = Math.min(1, (n - i) / (.25 * R)); o.writeInt16LE(Math.round(Math.tanh(L[i]) * e * 32000), 44 + i * 4); o.writeInt16LE(Math.round(Math.tanh(Rr[i]) * e * 32000), 46 + i * 4); }
fs.writeFileSync(process.argv[3], o);
