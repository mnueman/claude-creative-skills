// probe.mjs URL --do "click #open" [--watch ".menu"] [--undo "press Escape"] [--size 1280x800] [--out strip.png]
// Runs one interaction in a real browser and reports what moved, how long, what it cost, and what breaks.
import { createRequire } from 'module';
const { chromium } = createRequire(process.cwd() + '/')('playwright');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };
const url = process.argv[2], act = arg('do'), undo = arg('undo', act), watch = arg('watch'), out = arg('out', 'strip.png');
const [width, height] = arg('size', '1280x800').split('x').map(Number);
const LAYOUT = /^(width|height|(min|max)-(width|height)|top|left|right|bottom|inset|margin|padding|font-size|line-height|gap|flex-basis|all)/;
const PAINT = /^(box-shadow|filter|backdrop-filter|border-radius|grid-template)/;
const dash = s => s.replace(/[A-Z]/g, c => '-' + c.toLowerCase());
const b = await chromium.launch();
const open = async (o = {}) => { const p = await (await b.newContext({ viewport: { width, height }, ...o })).newPage(); await p.goto(url, { waitUntil: 'load' }); await p.waitForTimeout(600); return p; };
const run = async (p, s) => { const [v, ...r] = s.split(' '), t = r.join(' ');
  if (v === 'click') await p.click(t); else if (v === 'hover') await p.hover(t); else if (v === 'press') await p.keyboard.press(t); else if (v === 'scroll') await p.mouse.wheel(0, +t); else if (v === 'focus') await p.focus(t); else throw Error('unknown step ' + v); };
const list = p => p.evaluate(() => document.getAnimations().map(a => { const e = a.effect, t = e.getComputedTiming(), k = e.getKeyframes(), el = e.target;
  return { el: el ? el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (typeof el.className === 'string' && el.className ? '.' + el.className.trim().split(/\s+/)[0] : '') + (e.pseudoElement || '') : '?', props: [...new Set(k.flatMap(f => Object.keys(f)))].filter(x => !['offset', 'easing', 'composite', 'computedOffset'].includes(x)), ms: +t.duration, delay: t.delay, ease: t.easing !== 'linear' ? t.easing : k[0]?.easing, loop: t.iterations === Infinity }; }));
const note = []; const flag = (l, m) => note.push(`${l}  ${m}`);

// 1. what runs
let p = await open(); const before = await list(p); await run(p, act); await p.waitForTimeout(30);
const on = (await list(p)).filter(a => !a.loop); let end = 0, said = new Map();
if (!on.length) flag('WARN', 'no CSS or Web Animation started. Either nothing animates, or a script moves it each frame: judge it from the strip');
for (const a of on) { const props = a.props.map(dash); end = Math.max(end, Math.round(a.ms + a.delay)); const k = `${a.el}  ${props.join(', ')}  ${a.ms} ms  ${a.ease}`; said.set(k, [...(said.get(k) || []), Math.round(a.delay)]);
  for (const x of props) if (LAYOUT.test(x)) flag('FAIL', `${a.el} animates ${x}, which re-lays out the page every frame`); else if (PAINT.test(x)) flag('WARN', `${a.el} animates ${x}, which redraws every frame: fine when small, costly when big`);
  if (a.ease === 'ease-in') flag('FAIL', `${a.el} uses ease-in, so it starts late and feels slow`); }
for (const [k, d] of said) console.log(k + (d.some(Boolean) ? `  after ${[...new Set(d)].join(', ')} ms` : ''));
if (end > 500) flag('WARN', `the whole thing takes ${end} ms. Most interface motion should be done by 300, a big sheet by 500`);
for (const a of before.filter(a => a.loop)) flag('WARN', `${a.el} loops forever: needs a reason and a way to stop`);

// 2. the strip: the same animation frozen at six points
const box = watch ? await p.locator(watch).first().boundingBox() : null, shots = [], N = [0, .1, .25, .5, .75, 1];
for (const f of N) { await p.evaluate(([f, end]) => document.getAnimations().forEach(a => { if (a.effect.getComputedTiming().iterations === Infinity) return; a.pause(); a.currentTime = Math.min(f * end, a.effect.getComputedTiming().endTime - .01); }), [f, end]);
  const pad = 40, c = box && { x: Math.max(0, box.x - pad), y: Math.max(0, box.y - pad) }; if (c) { c.width = Math.min(width - c.x, box.width + 2 * pad); c.height = Math.min(height - c.y, box.height + 2 * pad); }
  shots.push((await p.screenshot(c ? { clip: c } : {})).toString('base64')); }
await p.setContent(`<body style="margin:0;background:#888;display:grid;align-content:start;grid-template-columns:repeat(3,1fr);gap:8px;padding:8px;font:16px sans-serif">${shots.map((s, i) => `<div>${Math.round(N[i] * end)} ms<br><img style="width:100%" src="data:image/png;base64,${s}"></div>`).join('')}`); await p.waitForTimeout(150); await p.screenshot({ path: out, fullPage: true }); await p.context().close();

// 3. catch it halfway and turn it around: does it jump?
if (watch && end) { p = await open(); await p.evaluate(sel => { window.__s = []; const f = () => { const e = document.querySelector(sel); if (e) { const r = e.getBoundingClientRect(); if (r.width || r.height) __s.push([performance.now(), r.x, r.y, r.width, r.height, +getComputedStyle(e).opacity]); } requestAnimationFrame(f); }; f(); }, watch);
  await run(p, act); await p.waitForTimeout(end * .4); await p.evaluate(() => window.__cut = performance.now()); await run(p, undo); await p.waitForTimeout(end + 300);
  const { s, cut } = await p.evaluate(() => ({ s: __s, cut: __cut })); const d = (a, b) => Math.max(...[1, 2, 3, 4].map(i => Math.abs(a[i] - b[i])), 100 * Math.abs(a[5] - b[5]));
  const i = s.findIndex(x => x[0] > cut), near = s.slice(Math.max(1, i - 1), i + 6), jump = Math.max(0, ...near.map((x, j) => d(x, s[Math.max(1, i - 1) + j - 1]) / Math.max(1, (x[0] - s[Math.max(1, i - 1) + j - 1][0]) / 16.7)));
  const usual = Math.max(1, ...s.slice(1, i).map((x, j) => d(x, s[j]) / Math.max(1, (x[0] - s[j][0]) / 16.7)));
  console.log(`turned around halfway: biggest step ${jump.toFixed(1)}, normal step ${usual.toFixed(1)}`); if (jump > 3 * usual && jump > 12) flag('FAIL', 'it jumps when interrupted. Use a transition or a spring, not a keyframe animation'); await p.context().close(); }

// 4. reduced motion, and no script at all
p = await open({ reducedMotion: 'reduce' }); await run(p, act); await p.waitForTimeout(30);
for (const a of await list(p)) if (a.props.some(x => /^(transform|translate|scale|rotate|top|left|width|height)$/.test(x)) && a.ms > 80) flag('FAIL', `${a.el} still moves with reduced motion on`); await p.context().close();
p = await open({ javaScriptEnabled: false }); const gone = await p.$$eval('main *, body > *', els => els.filter(e => e.innerText?.trim() && e.checkVisibility({ visibilityProperty: true }) && getComputedStyle(e).opacity === '0').length).catch(() => 0);
if (gone) flag('WARN', `${gone} blocks of text are invisible until a script runs`);
await b.close(); console.log(note.length ? [...new Set(note)].join('\n') : 'nothing flagged'); console.log('look at', out); process.exit(note.some(n => n.startsWith('FAIL')) ? 1 : 0);
