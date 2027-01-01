// node render_motion_canvas.mjs [TIMEOUT_SECONDS] : run in the project folder. Renders a Motion Canvas project to output/NAME.mp4 without showing a window
import {createRequire} from 'node:module'; import {execSync, spawn} from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path';
const limit = Number(process.argv[2] ?? 300) * 1000, wait = ms => new Promise(r => setTimeout(r, ms));
let pw; for (const r of [process.cwd() + '/node_modules', execSync('npm root -g').toString().trim()]) try { pw ??= createRequire(import.meta.url)(path.join(r, 'playwright')); } catch {}
if (!pw) throw Error('Playwright is missing. Run: npm i -D playwright@1.66.1 && npx playwright@1.66.1 install chromium');
const server = spawn(process.execPath, ['node_modules/vite/bin/vite.js', '--port', '9000', '--strictPort', '--host', '127.0.0.1'], {stdio: ['ignore', 'pipe', 'inherit']});
await new Promise((ok, no) => { server.stdout.on('data', d => /9000/.test(d) && ok()); server.on('close', () => no(Error('vite stopped, is port 9000 busy?'))); });
const browser = await pw.chromium.launch(), started = Date.now(), errors = [];
try {
  const tab = await browser.newPage({viewport: {width: 1600, height: 900}});
  tab.on('pageerror', e => errors.push(e.message)); tab.on('console', m => m.type() === 'error' && errors.push(m.text()));
  await tab.goto('http://127.0.0.1:9000/');
  await tab.locator('#render').click({timeout: 20000});
  await tab.locator('#render[data-rendering="true"]').waitFor({timeout: 5000}).catch(() => {});
  const newest = () => fs.existsSync('output') ? fs.readdirSync('output').filter(f => f.endsWith('.mp4')).map(f => 'output/' + f).find(f => fs.statSync(f).mtimeMs > started) : null;
  for (;;) { if (Date.now() - started > limit) throw Error('timed out\n' + errors.join('\n')); await wait(500); const f = newest(); if (!f) continue; try { execSync(`ffprobe -v error "${f}"`, {stdio: 'pipe'}); console.log(f); break; } catch {} }
} finally { await browser.close(); server.removeAllListeners('close'); server.kill(); }
