// hold(button, 1200, () => remove()): the timer decides, never the end of the fill
export function hold(btn, ms, done) {
  let t; const stop = () => { clearTimeout(t); delete btn.dataset.holding; };
  const go = e => { if (e.button || e.repeat || (e.key && e.key !== 'Enter' && e.key !== ' ')) return;
    e.preventDefault(); stop(); if (e.pointerId) btn.setPointerCapture(e.pointerId); btn.style.setProperty('--hold', ms + 'ms'); btn.dataset.holding = ''; t = setTimeout(() => { stop(); done(); }, ms); };
  btn.addEventListener('pointerdown', go); btn.addEventListener('keydown', go);
  for (const n of ['pointerup', 'pointercancel', 'keyup', 'blur']) btn.addEventListener(n, stop);
  btn.addEventListener('pointermove', e => { const r = btn.getBoundingClientRect();   // a finger that slid off changed its mind
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) stop(); });
}
// swipe(sheet, () => close()): down is away. Pass sign -1 for something that leaves upward
export function swipe(el, close, sign = 1) {
  let id = null, from, pos = 0, v = 0, at = 0, raf, moving = false; const calm = matchMedia('(prefers-reduced-motion: reduce)');
  const put = p => { pos = p; el.style.transform = p ? `translateY(${p}px)` : ''; };
  const settle = (to, then) => { const w = .018; let now = performance.now();          // a spring that keeps the speed it was let go with
    const end = () => { put(to); v = 0; then?.(); }; if (calm.matches) return end();
    const step = n => { const dt = Math.min(Math.max(n - now, 0), 32), x = pos - to, c = v + w * x, e = Math.exp(-w * dt); now = n;
      put(to + (x + c * dt) * e); v = (v - w * c * dt) * e; Math.abs(pos - to) < .5 && Math.abs(v) < .02 ? end() : raf = requestAnimationFrame(step); };
    raf = requestAnimationFrame(step); };
  const gone = () => { el.style.transition = 'none'; close(); put(0); el.offsetHeight; el.style.transition = ''; };   // no second exit on top of the swipe
  el.addEventListener('pointerdown', e => { if (id !== null || e.button) return;        // a second finger is ignored
    cancelAnimationFrame(raf); id = e.pointerId; from = e.clientY - pos; at = e.timeStamp; v = 0; moving = pos !== 0; });
  el.addEventListener('pointermove', e => { if (e.pointerId !== id) return; let p = e.clientY - from;
    if (!moving) { if (Math.abs(p) < 5) return; moving = true; } el.setPointerCapture(id);
    if (p * sign < 0) p = -sign * Math.abs(p) ** .7;                                     // the wrong way: it gives, less and less
    v = (p - pos) / Math.max(e.timeStamp - at, 8); at = e.timeStamp; put(p); });
  const up = e => { if (e.pointerId !== id) return; id = null; if (!moving) return; moving = false;
    if (e.timeStamp - at > 60) v = 0;                                                    // rested before letting go, so no throw
    const size = el.offsetHeight, land = (pos + v * 150) * sign;                         // where it was heading, not where it was
    e.type === 'pointerup' && land > size * .4 ? settle(sign * (size + 40), gone) : settle(0); };
  el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
}
