// node capture.mjs page.html out.mkv SECONDS FPS WxH [WORKERS] [START] : 10 bits a channel from the page to the file, no JPEG in between
// node capture.mjs page.html out.png 0 FPS WxH 1 TIME : one still, 16-bit PNG
import {createRequire} from 'node:module'; import {execSync, spawn} from 'node:child_process'; import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const [page, out, sec, fps, size, jobs = '3', start = '0'] = process.argv.slice(2), [width, height] = size.split('x').map(Number), still = out.endsWith('.png');
let pw; for (const r of [process.cwd() + '/node_modules', execSync('npm root -g').toString().trim()]) try { pw ??= createRequire(import.meta.url)(path.join(r, 'playwright')); } catch {}
if (!pw) throw Error('Run: npm i -D playwright@1.66.1 && npx playwright@1.66.1 install chromium');
const root = fs.realpathSync(path.dirname(path.resolve(page))), missing = new Set(), total = still ? 1 : Math.round(sec * fps), first = Math.round(start * fps), n = Math.min(Number(jobs), total), enc = [];
const types = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.gif': 'image/gif', '.mp4': 'video/mp4', '.wasm': 'application/wasm', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf', '.otf': 'font/otf'};
// Serves only the page's own folder, on this computer only, so the page can draw its images but can't read other files.
const server = http.createServer(async (q, r) => {
  if (q.headers.host !== host) { r.statusCode = 404; return r.end(); }
  if (q.method === 'POST') { const e = enc[+q.url.slice(2)]; for await (const c of q) if (!e.stdin.write(c)) await new Promise(ok => e.stdin.once('drain', ok)); return r.end('ok'); }
  let f; try { f = fs.realpathSync(path.join(root, decodeURIComponent(q.url.split('?')[0]))); const rel = path.relative(root, f); if (rel.startsWith('..') || path.isAbsolute(rel) || /(^|[\\/])\./.test(rel) || !fs.statSync(f).isFile()) throw 0; } catch { r.statusCode = 404; return r.end(); }
  r.setHeader('Content-Type', types[path.extname(f).toLowerCase()] ?? 'application/octet-stream'); fs.createReadStream(f).pipe(r); });
await new Promise(ok => server.listen(0, '127.0.0.1', ok)); const host = `127.0.0.1:${server.address().port}`, base = `http://${host}`;
const color = 'scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p10le,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=iec61966-2-1';
const CHUNK = 30, dir = out + '.parts', todo = []; if (still) todo.push([first, first + 1]); else { fs.mkdirSync(dir, {recursive: true}); for (let f = first; f < first + total; f += CHUNK) todo.push([f, Math.min(f + CHUNK, first + total)]); }
const name = a => still ? out : `${dir}/${String(a).padStart(5, '0')}.mkv`, queue = todo.filter(([a]) => still || !fs.existsSync(name(a)));
async function chunk(w, a, b) {   // a fresh browser for every second of film, because its memory grows. Finished chunks are kept, so a stopped job carries on
  const browser = await pw.chromium.launch({args: process.env.GPU ? ['--use-angle=' + process.env.GPU, '--enable-gpu', '--ignore-gpu-blocklist'] : ['--enable-unsafe-swiftshader']}); let ff;
  try {
    const tab = await browser.newPage({viewport: {width, height}}), tmp = name(a).replace(/(\.\w+)$/, '.tmp$1');
    let bad; tab.on('pageerror', e => bad ??= e); await tab.addInitScript(() => { window.__capture = true; }); tab.on('response', r => { if (r.status() >= 400 && !r.url().endsWith('/favicon.ico')) missing.add(r.url()); }); tab.on('requestfailed', r => missing.add(r.url()));
    await tab.goto(`${base}/${encodeURIComponent(path.basename(page))}`);
    try { await tab.waitForFunction(() => typeof window.renderFrame === 'function', null, {timeout: 120000}); } catch { throw Error(['The page never set window.renderFrame.', bad?.message, missing.size && 'It could not load: ' + [...missing].join(' ')].filter(Boolean).join(' ')); }
    if (a === first && !still) { const r = await tab.evaluate(() => window.reel ?? null); if (r) fs.writeFileSync('reel.json', JSON.stringify(r)); }
    const deep = await tab.evaluate(() => !!window.sendFrame);   // the reel engine hands over raw 10-bit frames, other pages are photographed as PNG
    ff = enc[w] = spawn('ffmpeg', ['-v', 'error', '-y', ...(deep ? ['-f', 'rawvideo', '-pixel_format', 'x2bgr10le', '-video_size', size] : ['-f', 'image2pipe', '-c:v', 'png']), '-framerate', fps, '-i', '-', ...(still ? ['-vf', (deep ? 'vflip,' : '') + 'format=rgb48be', '-frames:v', '1'] : ['-vf', (deep ? 'vflip,' : '') + color, '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '6', '-threads', '2', '-g', '30']), tmp], {stdio: ['pipe', 'inherit', 'inherit']});
    const done = new Promise((ok, no) => ff.on('close', c => c ? no(Error('ffmpeg failed')) : ok()));
    for (let f = a; f < b; f++) { const t = Date.now(); let s = 1; if (deep) s = await tab.evaluate(([f, r, u]) => window.sendFrame(f, r, u), [f, Number(fps), '/?' + w]); else { await tab.evaluate(([f, r]) => window.renderFrame(f, r), [f, Number(fps)]); if (!ff.stdin.write(await tab.screenshot({type: 'png'}))) await new Promise(ok => ff.stdin.once('drain', ok)); } if (bad) throw bad; if (process.env.LOG) console.log(f, 'samples', s, Date.now() - t, 'ms'); }
    ff.stdin.end(); await done; fs.renameSync(tmp, name(a));
  } catch (e) { ff?.kill(); throw e; } finally { await browser.close().catch(() => {}); }
}
await Promise.all(Array.from({length: n}, async (_, w) => { for (let c; (c = queue.shift());) for (let k = 0; ; k++) try { await chunk(w, ...c); break; } catch (e) { if (k === 2) throw e; console.log('again', c, String(e).split('\n')[0]); } })); server.close();
if (!still) { fs.writeFileSync(out + '.txt', todo.map(([a]) => `file '${path.resolve(name(a))}'`).join('\n')); execSync(`ffmpeg -v error -y -f concat -safe 0 -i "${out}.txt" -c copy "${out}"`); fs.unlinkSync(out + '.txt'); }
if (missing.size) console.warn('Files the page could not load (keep them in the same folder as the page):\n' + [...missing].join('\n'));
console.log(out, total, 'frames');
