// node capture.mjs page.html out.mp4 SECONDS FPS WxH [WORKERS] [START]
import {createRequire} from 'node:module'; import {execSync, spawn} from 'node:child_process';
import fs from 'node:fs'; import http from 'node:http'; import path from 'node:path';
const [page, out, sec, fps, size, jobs = '3', start = '0'] = process.argv.slice(2), [width, height] = size.split('x').map(Number);
let pw; for (const r of [process.cwd() + '/node_modules', execSync('npm root -g').toString().trim()])
  try { pw ??= createRequire(import.meta.url)(path.join(r, 'playwright')); } catch {}
if (!pw) throw Error('Run: npm i -D playwright@1.66.1 && npx playwright@1.66.1 install chromium');
// Serve only the page's own folder, on this computer only, so the page can draw its images but can't read other files.
const root = fs.realpathSync(path.dirname(path.resolve(page)));
const types = {html: 'text/html; charset=utf-8', js: 'text/javascript', mjs: 'text/javascript', css: 'text/css', json: 'application/json', svg: 'image/svg+xml', png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', gif: 'image/gif', mp4: 'video/mp4', wasm: 'application/wasm', woff2: 'font/woff2', woff: 'font/woff', ttf: 'font/ttf', otf: 'font/otf'};
const server = http.createServer((req, res) => {
  try {
    if (req.headers.host !== host) throw 0;
    const file = fs.realpathSync(path.join(root, decodeURIComponent(req.url.split('?')[0]))), rel = path.relative(root, file);
    if (rel.startsWith('..') || path.isAbsolute(rel) || /(^|[\\/])\./.test(rel) || !fs.statSync(file).isFile()) throw 0;
    res.writeHead(200, {'Content-Type': types[path.extname(file).slice(1).toLowerCase()] ?? 'application/octet-stream'}); res.end(fs.readFileSync(file));
  } catch { res.writeHead(404); res.end(); }
});
await new Promise(ok => server.listen(0, '127.0.0.1', ok));
const host = `127.0.0.1:${server.address().port}`, missing = new Set();
const total = Math.round(sec * fps), first = Math.round(start * fps), n = Math.min(Number(jobs), total);
async function part(w) {
  const a = first + Math.floor(total * w / n), b = first + Math.floor(total * (w + 1) / n), file = `${out}.${w}.mp4`;
  const browser = await pw.chromium.launch({args: ['--enable-unsafe-swiftshader']});
  const tab = await browser.newPage({viewport: {width, height}});
  let bad; tab.on('pageerror', e => bad ??= e);
  await tab.addInitScript(() => { window.__capture = true; });
  tab.on('response', r => { if (r.status() >= 400 && !r.url().endsWith('/favicon.ico')) missing.add(r.url()); });
  tab.on('requestfailed', r => missing.add(r.url()));
  await tab.goto(`http://${host}/${encodeURIComponent(path.basename(page))}`);
  try { await tab.waitForFunction(() => typeof window.renderFrame === 'function'); }
  catch { throw Error(['The page never set window.renderFrame.', bad?.message, missing.size && 'It could not load:\n' + [...missing].join('\n')].filter(Boolean).join(' ')); }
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
const parts = await Promise.all(Array.from({length: n}, (_, w) => part(w))); server.close();
if (missing.size) console.warn('Files the page could not load (keep them in the same folder as the page):\n' + [...missing].join('\n'));
fs.writeFileSync(out + '.txt', parts.map(p => `file '${path.resolve(p)}'`).join('\n'));
execSync(`ffmpeg -v error -y -f concat -safe 0 -i "${out}.txt" -c copy -movflags +faststart "${out}"`);
for (const p of [...parts, out + '.txt']) fs.unlinkSync(p); console.log(out, total, 'frames');
