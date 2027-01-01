// record.mjs story.json OUTDIR : drives a real web app and saves sharp frames plus a log of what happened when
// story: { "url": "...", "size": [1440, 900], "steps": [ {"click": "#new", "say": "Start a run"}, {"type": ["#name", "Night run"]}, {"scroll": 600}, {"press": "Enter"}, {"wait": 800} ] }
// any step can have "say" (caption), "look": "#result" (what to zoom to after it), "hold": ms (how long to rest on the result), and "down": ms to keep the button pressed
import { createRequire } from 'module'; import fs from 'fs';
const { chromium } = createRequire(process.cwd() + '/')('playwright');
const [, , file, dir] = process.argv, story = JSON.parse(fs.readFileSync(file)), [width, height] = story.size || [1440, 900], K = 2;
fs.mkdirSync(dir + '/f', { recursive: true });
const b = await chromium.launch({ args: ['--force-device-scale-factor=2'] }), ctx = await b.newContext({ viewport: { width, height }, deviceScaleFactor: K, ...(story.login ? { storageState: story.login } : {}) });
const p = await ctx.newPage(); await p.goto(story.url, { waitUntil: 'load' }); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(story.settle ?? 800);
for (const sel of story.hide || []) await p.addStyleTag({ content: `${sel}{visibility:hidden!important}` });
const cdp = await ctx.newCDPSession(p), frames = [], log = []; let t0 = 0, n = 0; const now = () => (Date.now() - t0) / 1000;
cdp.on('Page.screencastFrame', e => { const name = String(n++).padStart(5, '0') + '.jpg'; fs.writeFileSync(`${dir}/f/${name}`, Buffer.from(e.data, 'base64')); frames.push([name, e.metadata.timestamp]); cdp.send('Page.screencastFrameAck', { sessionId: e.sessionId }).catch(() => {}); });
let at = [width * .5, height * .6]; await p.mouse.move(...at); t0 = Date.now();
await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: width * K, maxHeight: height * K }); await p.waitForTimeout(900);
const box = async s => { const l = p.locator(s).first(); await l.scrollIntoViewIfNeeded(); const r = await l.boundingBox(); log.push({ do: 'aim', t: now(), box: r }); return r; };
const go = async (x, y) => { const [a, c] = at, far = Math.hypot(x - a, y - c), ms = Math.min(900, 260 + far * .7), from = now(), steps = Math.max(2, Math.round(ms / 16)); // one smooth reach, like a hand
  for (let i = 1; i <= steps; i++) { const u = i / steps, e = u < .5 ? 4 * u ** 3 : 1 - (-2 * u + 2) ** 3 / 2; await p.mouse.move(a + (x - a) * e, c + (y - c) * e); const due = t0 + from * 1000 + ms * u; if (Date.now() < due) await p.waitForTimeout(due - Date.now()); }
  log.push({ do: 'move', t: from, end: now(), from: at, to: [x, y] }); at = [x, y]; };
for (const s of story.steps) { const start = now(); let r = null;
  try {
    if (s.click || s.hover) { r = await box(s.click || s.hover); await go(r.x + r.width / 2, r.y + r.height / 2); if (s.click) { await p.waitForTimeout(120); log.push({ do: 'click', t: now(), at }); await p.mouse.down(); await p.waitForTimeout(s.down || 70); await p.mouse.up(); } }
    else if (s.type) { r = await box(s.type[0]); await go(r.x + Math.min(40, r.width / 2), r.y + r.height / 2); log.push({ do: 'click', t: now(), at }); await p.mouse.click(...at); for (const ch of s.type[1]) { log.push({ do: 'key', t: now() }); await p.keyboard.type(ch); await p.waitForTimeout(45 + 50 * Math.abs(Math.sin(ch.charCodeAt(0) * 7 + n))); } }
    else if (s.press) { log.push({ do: 'key', t: now() }); await p.keyboard.press(s.press); }
    else if (s.scroll) { const k = 50; for (let i = 0; i < k; i++) { await p.mouse.wheel(0, s.scroll * (Math.cos(Math.PI * i / k) - Math.cos(Math.PI * (i + 1) / k)) / 2); await p.waitForTimeout(16); } }
    if (s.look) { await p.locator(s.look).first().waitFor({ state: 'visible', timeout: 15000 }); r = await box(s.look); }
  } catch (e) { console.error(`step ${JSON.stringify(s)} failed: ${e.message.split('\n')[0]}`); await b.close(); process.exit(1); }
  log.push({ do: 'step', t: start, done: now(), say: s.say }); if (s.wide) log.push({ do: 'aim', t: start, box: null }); await p.waitForTimeout(s.wait ?? s.hold ?? 1100); log.findLast(l => l.do === 'step').end = now(); }
await p.waitForTimeout(500); await cdp.send('Page.stopScreencast'); const len = now(); await b.close();
fs.writeFileSync(dir + '/log.json', JSON.stringify({ width, height, K, len, t0: t0 / 1000, frames: frames.map(([f, t]) => [f, +(t - t0 / 1000).toFixed(3)]), log }, null, 1));
console.log(`${frames.length} frames over ${len.toFixed(1)} s, ${log.filter(l => l.do === 'step').length} steps`);
