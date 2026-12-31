// node capture.mjs page.html out.mp4 SECONDS FPS WxH [WORKERS] [START]
import {createRequire} from 'node:module'; import {execSync, spawn} from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path'; import {pathToFileURL} from 'node:url';
const [page, out, sec, fps, size, jobs = '3', start = '0'] = process.argv.slice(2), [width, height] = size.split('x').map(Number);
let pw; for (const r of [process.cwd() + '/node_modules', execSync('npm root -g').toString().trim()])
  try { pw ??= createRequire(import.meta.url)(path.join(r, 'playwright')); } catch {}
if (!pw) throw Error('Run: npm i -D playwright && npx playwright install chromium');
const total = Math.round(sec * fps), first = Math.round(start * fps), n = Math.min(Number(jobs), total);
async function part(w) {
  const a = first + Math.floor(total * w / n), b = first + Math.floor(total * (w + 1) / n), file = `${out}.${w}.mp4`;
  const browser = await pw.chromium.launch({args: ['--enable-unsafe-swiftshader']});
  const tab = await browser.newPage({viewport: {width, height}});
  let bad; tab.on('pageerror', e => bad ??= e);
  await tab.addInitScript(() => { window.__capture = true; });
  await tab.goto(pathToFileURL(path.resolve(page)).href);
  await tab.waitForFunction(() => typeof window.renderFrame === 'function');
  await tab.evaluate(() => document.fonts.ready.then(() => 0));
  if (!w) { const r = await tab.evaluate(() => window.reel ?? null); if (r) fs.writeFileSync('reel.json', JSON.stringify(r)); }
  const ff = spawn('ffmpeg', ['-v','error','-y','-f','image2pipe','-framerate',fps,'-c:v','mjpeg','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-crf','18','-maxrate','24M','-bufsize','48M',file], {stdio: ['pipe','inherit','inherit']});
  const done = new Promise((ok, no) => ff.on('close', c => c ? no(Error('ffmpeg failed')) : ok()));
  for (let f = a; f < b; f++) {
    await tab.evaluate(([f, r]) => window.renderFrame(f, r), [f, Number(fps)]); if (bad) throw bad;
    if (!ff.stdin.write(await tab.screenshot({type: 'jpeg', quality: 95}))) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await done; await browser.close(); return file;
}
const parts = await Promise.all(Array.from({length: n}, (_, w) => part(w)));
fs.writeFileSync(out + '.txt', parts.map(p => `file '${path.resolve(p)}'`).join('\n'));
execSync(`ffmpeg -v error -y -f concat -safe 0 -i "${out}.txt" -c copy -movflags +faststart "${out}"`);
for (const p of [...parts, out + '.txt']) fs.unlinkSync(p); console.log(out, total, 'frames');
