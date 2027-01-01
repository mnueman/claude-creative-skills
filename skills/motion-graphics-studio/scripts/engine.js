// ---- engine: keep as is ----
const Q = new URLSearchParams(location.search), $ = (w, h) => Object.assign(document.createElement('canvas'), {width: w, height: h});
const S = innerWidth / W, cv = $(innerWidth, innerHeight), x = cv.getContext('2d', {willReadFrequently: true}); x.textRendering = 'geometricPrecision';
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), mix = (a, b, p) => a + (b - a) * p, TAU = Math.PI * 2;
const E = {out: p => p >= 1 ? 1 : 1 - 2 ** (-10 * p), in: p => p <= 0 ? 0 : 2 ** (10 * p - 10), io: p => p < .5 ? 16 * p ** 5 : 1 - (2 - 2 * p) ** 5 / 2,
  back: p => 1 + 2.7 * (p - 1) ** 3 + 1.7 * (p - 1) ** 2, spring: p => p >= 1 ? 1 : 1 - Math.exp(-7 * p) * Math.cos(11 * p)};
const k = (t, start, dur, ease = E.out) => ease(clamp((t - start) / dur));          // progress 0..1 of one move, in beats
const rnd = i => { let n = Math.imul(i + 1, 0x9E3779B1); n ^= n >>> 15; n = Math.imul(n, 0x85EBCA6B); n ^= n >>> 13; return (n >>> 0) / 2 ** 32; };
const fill = c => { x.fillStyle = c; x.fillRect(0, 0, W, H); };
function glyphs(str, size, font, track = 0) {                                         // per-letter x positions, centred on 0
  x.font = `${size}px ${font}`; let w = 0; const g = [...str].map((ch, i) => { const a = x.measureText(str.slice(0, i)).width + i * track * size, cw = x.measureText(ch).width; w = a + cw; return {ch, x: a, w: cw}; });
  g.forEach(o => o.x -= w / 2); g.w = w; return g; }
const fit = (str, font, width, track = 0) => 100 * width / glyphs(str, 100, font, track).w;   // size that makes the line exactly this wide
function points(str, size, font, n, cx = W / 2, cy = H / 2, track = 0) {              // n points inside the letters
  const c = $(W, H), q = c.getContext('2d'), g = glyphs(str, size, font, track); q.font = x.font; q.textBaseline = 'middle'; g.forEach(o => q.fillText(o.ch, cx + o.x, cy));
  const d = q.getImageData(0, 0, W, H).data, on = []; for (let i = 3; i < d.length; i += 4) if (d[i] > 128) on.push(i >> 2);
  return Array.from({length: n}, (_, i) => { const p = on[Math.floor(rnd(i * 3) * on.length)]; return [p % W + rnd(i * 3 + 1), Math.floor(p / W) + rnd(i * 3 + 2)]; }); }
let SCENES, dotBuf, dotOn = false, PROBE = null;                                             // plot(list) adds light, so dense areas glow
function plot(n, fn) { if (PROBE) return; dotOn = true; dotBuf ??= new ImageData(cv.width, cv.height); const d = dotBuf.data; d.fill(0); const Z = S >= .75 ? 2 : 1;
  const p = [0, 0, 0, 0, 0]; for (let i = 0; i < n; i++) { fn(i, p); const X = p[0] * S | 0, Y = p[1] * S | 0; if (X < 0 || Y < 0 || X > cv.width - Z || Y > cv.height - Z) continue;
    for (let j = 0; j < Z; j++) for (let l = 0; l < Z; l++) { const o = ((Y + j) * cv.width + X + l) * 4; d[o] += p[2]; d[o + 1] += p[3]; d[o + 2] += p[4]; d[o + 3] = 255; } } }
// Backgrounds and glows are worked out by the shader with full precision. Drawn on the 8-bit canvas they show steps.
const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16) / 255); let GR, GL;
const ground = (a, b, X = W / 2, Y = H / 2, r = 1200) => { GR = [...rgb(a), X, ...rgb(b), Y, r]; };
const halo = (X, Y, w, h, rad, c, alpha, size) => { if (alpha > .002 && GL.length < 6) GL.push([[X, Y, w / 2, h / 2], [rad, size, alpha, 0], [...rgb(c), 0]]); };   // soft light around a rounded box, under everything drawn on the canvas
// How far does the fastest thing move while the shutter is open? That decides how many samples the blur needs, so it never shows as stacked copies, and still frames stay perfectly sharp.
const spy = {}; for (const m of ['fillText', 'fillRect', 'fill', 'stroke', 'drawImage', 'moveTo', 'lineTo', 'arc', 'rect', 'roundRect']) { const f = spy[m] = x[m].bind(x); x[m] = (...a) => { if (!PROBE) return f(...a);
  const T = x.getTransform(), put = (k, X, Y) => { const q = (PROBE.m[k] ??= []); q.push(x.globalAlpha < .02 ? null : [T.a * X + T.c * Y + T.e, T.b * X + T.d * Y + T.f]); };
  if (m === 'fillText') { const z = parseFloat(x.font), w = x.measureText(a[0]).width, l = x.textAlign === 'center' ? -w / 2 : 0; put('t' + a[0], a[1] + l, a[2] - z / 2); put('u' + a[0], a[1] + l + w, a[2] + z / 2); }
  else if (m === 'fillRect' || m === 'roundRect' || m === 'rect') { put(m, a[0], a[1]); put(m + 2, a[0] + a[2], a[1] + a[3]); } else if (m === 'drawImage') { put('d', a[1], a[2]); put('e', a[1] + a[3], a[2] + a[4]); }
  else if (m === 'fill' || m === 'stroke') { if (a[0]) { put('p', 0, 0); put('q', 130, 100); } } else put(m, a[0], a[1]); }; }
function travel(sc, b0, b1) { const at = b => { PROBE = {m: {}}; x.setTransform(S, 0, 0, S, 0, 0); x.globalAlpha = 1; x.textBaseline = 'middle'; x.textAlign = 'left'; GL = []; x.save(); sc.draw(b - sc.at, b); x.restore(); const m = PROBE.m; PROBE = null; return m; }, A = at(b0), C = at(b1); let far = 0;
  const inside = p => p[0] > -.2 * cv.width && p[0] < 1.2 * cv.width && p[1] > -.2 * cv.height && p[1] < 1.2 * cv.height;
  for (const k in A) { const P = A[k], Q = C[k]; if (!Q || Q.length !== P.length) continue; P.forEach((p, i) => { const q = Q[i]; if (p && q && (inside(p) || inside(q))) far = Math.max(far, Math.hypot(p[0] - q[0], p[1] - q[1])); }); } return far; }
const VS = '#version 300 es\nvoid main(){vec2 p=vec2(gl_VertexID%2,gl_VertexID/2)*4.-1.;gl_Position=vec4(p,0,1);}';
function program(gl, fs) { const p = gl.createProgram(); for (const [ty, src] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, '#version 300 es\nprecision highp float;out vec4 o;' + fs]]) { const s = gl.createShader(ty); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s)); gl.attachShader(p, s); } gl.linkProgram(p); return p; }
const run = (gl, p, u) => { gl.useProgram(p); for (const n in u) { const l = gl.getUniformLocation(p, n), v = u[n]; Array.isArray(v) ? gl['uniform' + v.length + 'f'](l, ...v) : n[0] === 'i' ? gl.uniform1i(l, v) : gl.uniform1f(l, v); } gl.drawArrays(gl.TRIANGLES, 0, 3); };
function shader(fs, w, h) { const c = $(w, h), gl = c.getContext('webgl2', {premultipliedAlpha: false, preserveDrawingBuffer: true}), p = program(gl, 'uniform vec2 R;' + fs); return u => { gl.viewport(0, 0, w, h); run(gl, p, {R: [w, h], ...u}); return c; }; }
const out = $(innerWidth, innerHeight), gl = out.getContext('webgl2', {preserveDrawingBuffer: true}); document.body.append(out); gl.getExtension('EXT_color_buffer_float');
const tex = () => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, w, gl.CLAMP_TO_EDGE); return t; };
const src = tex(), dots = tex(), acc = tex(), LV = Math.floor(Math.log2(Math.max(out.width, out.height))) + 1; gl.texStorage2D(gl.TEXTURE_2D, LV, gl.RGBA16F, out.width, out.height); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, acc, 0);
const deep = gl.createFramebuffer(); { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorage(gl.RENDERBUFFER, gl.RGB10_A2, out.width, out.height); gl.bindFramebuffer(gl.FRAMEBUFFER, deep); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.RENDERBUFFER, r); }
const add = program(gl, `uniform sampler2D iT,iD;uniform vec2 R;uniform float n,sc,dot1;uniform vec4 ga,gb;uniform float gr;uniform vec4 b0[6],b1[6],b2[6];uniform int iN;
void main(){vec2 p=vec2(gl_FragCoord.x,R.y-gl_FragCoord.y)/sc;float q=distance(p,vec2(ga.w,gb.w))/gr;vec3 c=mix(gb.rgb,ga.rgb,exp(-2.6*q*q));
for(int i=0;i<iN;i++){vec2 e=abs(p-b0[i].xy)-b0[i].zw+b1[i].x;float d=max(length(max(e,0.))+min(max(e.x,e.y),0.)-b1[i].x,0.)/b1[i].y;c=mix(c,b2[i].rgb,b1[i].z*exp(-2.2*d)*exp(-d*d*.35));}
vec4 t=texelFetch(iT,ivec2(gl_FragCoord),0);c=t.rgb+c*(1.-t.a);if(dot1>0.)c+=texelFetch(iD,ivec2(gl_FragCoord),0).rgb;o=vec4(pow(c,vec3(2.2))*n,1);}`);
const post = program(gl, `uniform sampler2D iT;uniform vec2 R;uniform float bloom,seed,lod;
float h(vec2 p){p=fract(p*vec2(.1031,.1030)+seed*.137);p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
void main(){vec2 u=gl_FragCoord.xy/R;vec3 c=texelFetch(iT,ivec2(gl_FragCoord),0).rgb;if(bloom>0.){vec3 b=vec3(0);
for(float l=2.;l<7.;l++){float q=l+lod;vec2 e=exp2(q)/R*.6;for(int i=0;i<4;i++)b+=textureLod(iT,u+e*vec2(i%2*2-1,i/2*2-1),q).rgb;}b/=20.;c+=b*b/(b+.25)*bloom*(1.-clamp(c,0.,1.));}
c=pow(clamp(c,0.,1.),vec3(1./2.2));vec3 g=vec3(h(gl_FragCoord.xy)+h(gl_FragCoord.xy+71.7),h(gl_FragCoord.xy+17.3)+h(gl_FragCoord.xy+43.1),h(gl_FragCoord.xy+29.9)+h(gl_FragCoord.xy+91.3))-1.;o=vec4(c+g/255.,1);}`);   // the noise is one step of an 8-bit screen: too fine to see, enough to hide steps
const FX = {bloom: 0, shutter: .25, step: 1.5, most: 96};                            // shutter: part of a frame. step: pixels between blur samples
const ONE = new Float32Array(4); let LAST = 1; const render = (frame, fps, keep) => {
  const t0 = frame / fps, sc = [...SCENES].reverse().find(s => t0 / B >= s.at - 1e-6) ?? SCENES[0], fx = {...FX, ...sc.fx}, N = LAST = Q.has('draft') ? 1 : Math.min(fx.most, Math.max(typeof fx.sub === 'function' ? fx.sub(t0 / B - sc.at) : fx.sub ?? 1, Math.ceil(travel(sc, t0 / B, (t0 + fx.shutter / fps) / B) / fx.step)));
  gl.viewport(0, 0, out.width, out.height); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
  for (let s = 0; s < N; s++) { const beat = (t0 + s / N * fx.shutter / fps) / B; GL = []; GR = [0, 0, 0, 0, 0, 0, 0, 0, 1]; dotOn = false; x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, cv.width, cv.height); x.setTransform(S, 0, 0, S, 0, 0); x.globalAlpha = 1; x.textBaseline = 'middle'; x.textAlign = 'left'; x.save(); sc.draw(beat - sc.at, beat); x.restore();
    gl.useProgram(add); if (dotOn) { gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, dots); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, dotBuf); gl.activeTexture(gl.TEXTURE0); } [0, 1, 2].forEach(j => { const l = gl.getUniformLocation(add, 'b' + j); if (GL.length) gl.uniform4fv(l, GL.flatMap(g => g[j])); });
    gl.bindTexture(gl.TEXTURE_2D, src); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, cv); run(gl, add, {iT: 0, iD: 1, iN: GL.length, R: [out.width, out.height], n: 1 / N, sc: S, dot1: dotOn ? 1 : 0, ga: GR.slice(0, 4), gb: GR.slice(4, 8), gr: GR[8]}); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.FLOAT, ONE); }
  gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, keep ? deep : null); gl.bindTexture(gl.TEXTURE_2D, acc); if (fx.bloom) gl.generateMipmap(gl.TEXTURE_2D); run(gl, post, {iT: 0, R: [out.width, out.height], bloom: fx.bloom, seed: frame % 97 + 1.5, lod: Math.max(0, Math.log2(S))}); };
window.sendFrame = async (frame, fps, url) => { await window.ready?.(frame / fps / B); render(frame, fps, true); const d = window.PX ??= new Uint32Array(out.width * out.height); gl.readPixels(0, 0, out.width, out.height, gl.RGBA, gl.UNSIGNED_INT_2_10_10_10_REV, d); const e = gl.getError(); if (e) throw Error('readPixels ' + e); const r = await fetch(url, {method: 'POST', body: d}); if (!r.ok) throw Error('send failed'); return LAST; };   // 10 bits a channel, nothing compressed on the way
Promise.all(FONTS.map(f => document.fonts.load('99px ' + f))).then(r => { if (r.some(a => !a.length)) throw Error('font missing'); SCENES = scenes(); window.renderFrame = render; if (window.__capture) return; const z = performance.now(), f = n => { render(Math.floor((n - z) / 1000 * 30) % (30 * SECONDS), 30); requestAnimationFrame(f); }; requestAnimationFrame(f); });
// ---- end engine ----
