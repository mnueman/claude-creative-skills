// ---- engine: keep as is ----
const Q = new URLSearchParams(location.search), $ = (w, h) => Object.assign(document.createElement('canvas'), {width: w, height: h});
const S = innerWidth / W, cv = $(innerWidth, innerHeight), x = cv.getContext('2d', {willReadFrequently: true});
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
let SCENES, dotBuf, dotCv;                                                                    // plot(list) adds light, so dense areas glow
function plot(n, fn) { dotCv ??= $(cv.width, cv.height); const q = dotCv.getContext('2d'); dotBuf ??= q.createImageData(cv.width, cv.height); const d = dotBuf.data; d.fill(0); const Z = S >= .75 ? 2 : 1;
  const p = [0, 0, 0, 0, 0]; for (let i = 0; i < n; i++) { fn(i, p); const X = p[0] * S | 0, Y = p[1] * S | 0; if (X < 0 || Y < 0 || X > cv.width - Z || Y > cv.height - Z) continue;
    for (let j = 0; j < Z; j++) for (let l = 0; l < Z; l++) { const o = ((Y + j) * cv.width + X + l) * 4; d[o] += p[2]; d[o + 1] += p[3]; d[o + 2] += p[4]; d[o + 3] = 255; } }
  q.putImageData(dotBuf, 0, 0); x.save(); x.globalCompositeOperation = 'lighter'; x.drawImage(dotCv, 0, 0, W, H); x.restore(); }
const VS = '#version 300 es\nvoid main(){vec2 p=vec2(gl_VertexID%2,gl_VertexID/2)*4.-1.;gl_Position=vec4(p,0,1);}';
function program(gl, fs) { const p = gl.createProgram(); for (const [ty, src] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, '#version 300 es\nprecision highp float;out vec4 o;' + fs]]) { const s = gl.createShader(ty); gl.shaderSource(s, src); gl.compileShader(s); if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(s)); gl.attachShader(p, s); } gl.linkProgram(p); return p; }
const run = (gl, p, u) => { gl.useProgram(p); for (const n in u) { const l = gl.getUniformLocation(p, n), v = u[n]; Array.isArray(v) ? gl['uniform' + v.length + 'f'](l, ...v) : Number.isInteger(v) && n[0] === 'i' ? gl.uniform1i(l, v) : gl.uniform1f(l, v); } gl.drawArrays(gl.TRIANGLES, 0, 3); };
function shader(fs, w, h) { const c = $(w, h), gl = c.getContext('webgl2', {premultipliedAlpha: false, preserveDrawingBuffer: true}), p = program(gl, 'uniform vec2 R;' + fs); return u => { gl.viewport(0, 0, w, h); run(gl, p, {R: [w, h], ...u}); return c; }; }
const out = $(innerWidth, innerHeight), gl = out.getContext('webgl2', {preserveDrawingBuffer: true}); document.body.append(out); gl.getExtension('EXT_color_buffer_float');
const tex = () => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, w, gl.CLAMP_TO_EDGE); return t; };
const src = tex(), acc = tex(), LV = Math.floor(Math.log2(Math.max(out.width, out.height))) + 1; gl.texStorage2D(gl.TEXTURE_2D, LV, gl.RGBA16F, out.width, out.height); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, acc, 0);
const add = program(gl, 'uniform sampler2D iT;uniform float n;void main(){vec3 c=texelFetch(iT,ivec2(gl_FragCoord),0).rgb;o=vec4(pow(c,vec3(2.2))*n,1);}');
const post = program(gl, `uniform sampler2D iT;uniform vec2 R;uniform float bloom,split,vig,grain,seed;
float h(vec2 p){uint a=uint(p.x)+uint(p.y)*7919u+uint(seed)*1000003u;for(int i=0;i<3;i++){a*=2654435769u;a^=a>>15;}return float(a&65535u)/65535.;}   // film grain: scrambles the pixel number three times
void main(){vec2 u=gl_FragCoord.xy/R,d=(u-.5)*split;vec3 c=vec3(texture(iT,u+d).r,texture(iT,u).g,texture(iT,u-d).b),b=vec3(0);
for(float l=2.;l<7.;l++){vec2 e=exp2(l)/R*.6;for(int i=0;i<4;i++)b+=textureLod(iT,u+e*vec2(i%2*2-1,i/2*2-1),l).rgb;}b/=20.;
c+=b*b/(b+.25)*bloom;c*=1.-vig*smoothstep(.35,.95,length((u-.5)*vec2(R.x/R.y,1.)));c=pow(max(c,0.),vec3(1./2.2));
o=vec4(c+(h(gl_FragCoord.xy)-.5)*grain,1);}`);
const FX = {bloom: .5, split: .0012, vig: .35, grain: .035, sub: 8};                  // sub = motion blur samples per frame
const render = (frame, fps) => {
  const t0 = frame / fps, sc = [...SCENES].reverse().find(s => t0 / B >= s.at - 1e-6) ?? SCENES[0], fx = {...FX, ...sc.fx}, N = Q.has('draft') ? 1 : fx.sub;
  gl.viewport(0, 0, out.width, out.height); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true);
  for (let s = 0; s < N; s++) { const beat = (t0 + s / N * .5 / fps) / B; x.setTransform(S, 0, 0, S, 0, 0); x.globalAlpha = 1; x.textBaseline = 'middle'; x.textAlign = 'left'; x.save(); sc.draw(beat - sc.at, beat); x.restore();
    gl.bindTexture(gl.TEXTURE_2D, src); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, cv); run(gl, add, {iT: 0, n: 1 / N}); }
  gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.bindTexture(gl.TEXTURE_2D, acc); gl.generateMipmap(gl.TEXTURE_2D); run(gl, post, {iT: 0, R: [out.width, out.height], bloom: fx.bloom, split: fx.split, vig: fx.vig, grain: fx.grain, seed: frame % 97 + 1}); };
Promise.all(FONTS.map(f => document.fonts.load('99px ' + f))).then(r => { if (r.some(a => !a.length)) throw Error('font missing'); SCENES = scenes(); window.renderFrame = render; if (window.__capture) return; const z = performance.now(), f = n => { render(Math.floor((n - z) / 1000 * 30) % (30 * SECONDS), 30); requestAnimationFrame(f); }; requestAnimationFrame(f); });
// ---- end engine ----
