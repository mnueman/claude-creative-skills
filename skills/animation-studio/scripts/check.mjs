// node check.mjs video.mp4 [BPM] : flags blank frames, frozen stretches, unsafe flashing; saves strips.png, the frames around every cut
import {execFileSync} from 'node:child_process';
const [file, bpm] = process.argv.slice(2), sh = (c, a) => execFileSync(c, a, {maxBuffer: 2 ** 30});
const fps = eval(sh('ffprobe', ['-v','error','-select_streams','v','-show_entries','stream=r_frame_rate','-of','csv=p=0', file]).toString()), P = 32 * 18;
const d = sh('ffmpeg', ['-v','error','-i',file,'-vf','scale=32:18:flags=area,format=gray','-f','rawvideo','-']), n = d.length / P, lum = v => (v / 255) ** 2.2, say = (...a) => console.log(...a);
const C = 40, e = sh('ffmpeg', ['-v','error','-i',file,'-vf','scale=8:5:flags=area,format=gray','-f','rawvideo','-']);
const diff = (a, b) => { let s = 0; for (let i = 0; i < P; i++) s += Math.abs(d[a * P + i] - d[b * P + i]); return s / P; }, cuts = [], still = []; let run = 0;
for (let f = 0; f < n; f++) { const q = d.subarray(f * P, f * P + P); if (Math.max(...q) - Math.min(...q) < 6 && (f === 0 || f === n - 1)) say('BLANK frame', f);
  if (!f) continue; const c = diff(f, f - 1); if (c > 28 && !(cuts.length && f - cuts.at(-1) < 4)) cuts.push(f); if (c < .15) run++; else { if (run > fps) still.push([((f - run) / fps).toFixed(2), (run / fps).toFixed(2) + 's']); run = 0; } }
const flips = Array.from({length: C}, () => []); for (let i = 0; i < C; i++) { let lo = lum(e[i]), hi = lo, dir = 0; for (let f = 1; f < n; f++) { const v = lum(e[f * C + i]); hi = Math.max(hi, v); lo = Math.min(lo, v);
  if (dir <= 0 && v - lo > .1 && lo < .8) { flips[i].push(f); dir = 1; hi = v; lo = v; } else if (dir >= 0 && hi - v > .1 && v < .8) { flips[i].push(f); dir = -1; lo = v; hi = v; } } }
let worst = [0, 0]; for (let f = 0; f < n; f++) { let area = 0; for (const a of flips) if (a.filter(g => g >= f && g < f + fps).length > 6) area++; if (area > worst[0]) worst = [area, f]; }
say(`cuts at ${cuts.map(c => (c / fps).toFixed(2) + (bpm ? ` (beat ${(c / fps * bpm / 60).toFixed(2)})` : '')).join(', ')}`); if (still.length) say('NOTHING MOVES', JSON.stringify(still), '(fine only for the end hold)');
say(worst[0] / C > .25 ? `UNSAFE FLASHING: more than 3 flashes a second on ${Math.round(worst[0] / C * 100)}% of the picture from ${(worst[1] / fps).toFixed(2)}s` : 'flashing ok');
const pick = cuts.slice(0, 14).flatMap(c => [-3, -2, -1, 0, 1, 2].map(o => c + o)).filter(f => f >= 0 && f < n);
if (pick.length) sh('ffmpeg', ['-v','error','-y','-i',file,'-vf',`select='${pick.map(f => `eq(n,${f})`).join('+')}',scale=320:-2,tile=6x${Math.ceil(pick.length / 6)}:padding=4`,'-fps_mode','vfr','-frames:v','1','strips.png']);
