// Motorn: ritar 3D-scenen, håller tiden, flyttar saker mjukt och känner av tryck.
import * as T from '../lib/three.js';
import { TID, mat } from './lera.js';
import { fil } from './data.js';

export const M = { t: 0, dt: 0, fart: 1, rita: true, w: 1, h: 1, dpr: 1, lugn: matchMedia('(prefers-reduced-motion:reduce)').matches, skugga: true };
export const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
export const kl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, t) => a + (b - a) * t, rnd = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
export const heltal = (a, b) => a + Math.floor(Math.random() * (b - a + 1)), en = l => l[Math.floor(Math.random() * l.length)];
export const blanda = l => { l = [...l]; for (let i = l.length; i > 1;) { const j = Math.floor(Math.random() * i--);[l[i], l[j]] = [l[j], l[i]]; } return l; };

// ---------- Tid och avbrott ----------
// Allt som väntar hör till en omgång. När barnet går hem mitt i ett spel avbryts omgången och all väntan släpps.
export class Avbrott extends Error { }
let omg = new Set();
export const lova = start => { const p = new Promise((res, rej) => { const o = omg, q = { rej }; o.add(q); q.klar = v => { o.delete(q); res(v); }; start(q.klar, e => { o.delete(q); rej(e); }); }); p.catch(() => { }); return p; };
// Väntar på något utanför omgången: rösten eller något som laddas. Har skärmen bytts under tiden släpps väntan, annars fortsätter det gamla ovanpå det nya.
export const medan = p => lova((ja, nej) => { p.then(ja, nej); });
export function avbryt() { const o = omg; omg = new Set(); tws = tws.filter(t => !t.omg); for (const q of o) q.rej(new Avbrott()); }
addEventListener('unhandledrejection', e => { if (e.reason instanceof Avbrott) e.preventDefault(); });
let tws = []; const upd = new Set();
export const varje = f => { upd.add(f); return () => upd.delete(f); };
export const E = { lin: x => x, in: x => x * x * x, ut: x => 1 - (1 - x) ** 3, inut: x => x < .5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2, sin: x => .5 - Math.cos(x * Math.PI) / 2, back: x => 1 + 2.4 * (x - 1) ** 3 + 1.4 * (x - 1) ** 2, elast: x => x === 0 || x === 1 ? x : 2 ** (-9 * x) * Math.sin((x * 9 - .75) * 2.094) + 1, studs: x => { const n = 7.5625, d = 2.75; return x < 1 / d ? n * x * x : x < 2 / d ? n * (x -= 1.5 / d) * x + .75 : x < 2.5 / d ? n * (x -= 2.25 / d) * x + .9375 : n * (x -= 2.625 / d) * x + .984375; } };
export const tw = (s, f, e = E.sin) => lova(res => { f(0); tws.push({ t0: M.t, s: Math.max(s, .001), f, e, res, omg: 1 }); });
export const vanta = s => lova(res => { tws.push({ t0: M.t, s: Math.max(s, .001), res, omg: 1 }); });
// Mjuk förflyttning utan att höra till en omgång (kameran, menyer)
export const glid = (s, f, e = E.sin) => new Promise(res => { f(0); tws.push({ t0: M.t, s, f, e, res }); });
export function till(o, m, s = .5, e = E.inut) {
  const a = {}, g = { x: ['position', 'x'], y: ['position', 'y'], z: ['position', 'z'], rx: ['rotation', 'x'], ry: ['rotation', 'y'], rz: ['rotation', 'z'] };
  for (const k in m) a[k] = k === 's' ? o.scale.x : o[g[k][0]][g[k][1]];
  return tw(s, t => { for (const k in m) { const v = mix(a[k], m[k], t); if (k === 's') o.scale.setScalar(Math.max(v, .0001)); else o[g[k][0]][g[k][1]] = v; } }, e);
}
export const poppa = (o, s = 1, d = .45) => { o.visible = true; return till(Object.assign(o, o.scale.setScalar(.001) && {}), { s }, d, E.back); };
export const bort = async (o, d = .25) => { await till(o, { s: .001 }, d, E.in); o.removeFromParent(); };
export const hopp = (o, h = .5, d = .45) => { const y = o.userData.y0 ??= o.position.y; return tw(d, t => { o.position.y = y + Math.sin(t * Math.PI) * h; }, E.lin); };
export const skaka = (o, a = .16, d = .45) => { const x = o.userData.x0 ??= o.position.x; return tw(d, t => { o.position.x = x + Math.sin(t * 22) * a * (1 - t); }, E.lin); };
// kastar något i en båge
export const kasta = (o, m, h = 2, d = .7, snurr = 0) => { const a = o.position.clone(), r = o.rotation.z; return tw(d, t => { o.position.lerpVectors(a, m, t); o.position.y += Math.sin(t * Math.PI) * h; o.rotation.z = r + snurr * t; }, E.lin); };

// ---------- Rita ----------
export const scen = new T.Scene(), kam = new T.PerspectiveCamera(40, 1, .1, 260);
export let R = null; const sol = new T.DirectionalLight('#fff', 2.7), fyll = new T.HemisphereLight('#cfe6ff', '#8a7a55', .55); scen.add(sol, sol.target, fyll); scen.environmentIntensity = .72;
export const ljus = { sol, fyll };
export function starta(el) {
  R = new T.WebGLRenderer({ canvas: el, antialias: true, powerPreference: 'high-performance', stencil: false });
  R.toneMapping = T.NeutralToneMapping; R.toneMappingExposure = 1.02; R.shadowMap.enabled = true; R.shadowMap.type = T.PCFShadowMap;
  sol.castShadow = true; sol.shadow.mapSize.set(1536, 1536); sol.shadow.bias = -.0006; sol.shadow.normalBias = .055; sol.shadow.radius = 5; Object.assign(sol.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 50 });
  M.max = Math.min(devicePixelRatio || 1, 2); M.dpr = M.max; storlek(); addEventListener('resize', storlek); new ResizeObserver(storlek).observe(el.parentNode);
  el.addEventListener('webglcontextlost', e => { e.preventDefault(); M.borta = performance.now(); }); el.addEventListener('webglcontextrestored', () => { M.borta = 0; const l = omgNu; envs.clear(); pm = null; if (l) omgivning(...l); M.ater?.(); });
  requestAnimationFrame(ruta);
}
const lyss = new Set(); export const vidStorlek = f => { lyss.add(f); return () => lyss.delete(f); };
export function storlek() { const p = R.domElement.parentNode; M.w = Math.max(p.clientWidth, 1); M.h = Math.max(p.clientHeight, 1); R.setPixelRatio(M.dpr); R.setSize(M.w, M.h, false); kam.aspect = M.w / M.h; M.hog = kam.aspect < .8; K.satt(); for (const f of [...lyss]) f(); }
let sist = 0, seg = 0, ant = 0, sen = 0;
function ruta(nu) {
  requestAnimationFrame(ruta); const glapp = nu - sist, rdt = Math.min(glapp / 1000, .25); sist = nu; if (M.borta && glapp > 500) M.borta = nu; if (document.hidden) return; if (M.borta) { if (nu - M.borta > 5000 && R.getContext().isContextLost()) { M.borta = Infinity; location.reload(); } return; } // grafiken kan tappas när appen legat undan. Kommer den inte tillbaka laddas sidan om.
  if (M.fart > 1) { for (let i = 0; i < M.fart; i++) steg(.034); } else steg(Math.min(rdt, .05));
  if (M.rita) { R.render(scen, kam); // sänk upplösningen om enheten inte hinner
    if (rdt < .2) { seg += rdt; ant++; } if (ant >= 50) { const m = seg / ant; seg = ant = 0; if (nu - sen > 2500 && !M.fast) { if (m > .029 && M.dpr > .8) { M.dpr = Math.max(.8, M.dpr * .82); sen = nu; storlek(); } else if (m > .036 && M.skugga && M.dpr <= .85) { M.skugga = sol.castShadow = false; sen = nu; } else if (m < .0145 && M.dpr < M.max && sen) { M.dpr = Math.min(M.max, M.dpr * 1.08); sen = nu + 9000; storlek(); } } } }
}
export function steg(dt) {
  M.dt = dt; M.t += dt; TID.value = M.t;
  if (tws.length) { const l = tws; tws = []; const kvar = []; for (const w of l) { const k = kl((M.t - w.t0) / w.s); if (w.f) w.f(w.e ? w.e(k) : k); if (k >= 1) w.res(); else kvar.push(w); } tws = kvar.concat(tws); }
  for (const f of [...upd]) f(dt); K.uppdatera(dt);
}

// ---------- Kamera ----------
// Varje läge har en yta som måste synas (b × h). Bildvinkeln räknas ut så att den ryms på både telefon och dator.
export const SPEL = { p: V(0, 3.5, 12), m: V(0, 2, 0), b: 9, h: 6.6, hog: { p: V(0, 4.9, 13), m: V(0, 2.1, 0), b: 5.7, h: 9.4 } };
export const K = {
  p: V(0, 3.5, 12), m: V(0, 2, 0), b: 9, h: 6.6, sk: 0, kalla: SPEL, mal: null, lut: { x: 0, y: 0 },
  lage: SPEL,
  fov(l) { const d = l.p.distanceTo(l.m); return 2 * Math.atan(Math.max(l.h / 2, l.b / 2 / kam.aspect) / d) * 180 / Math.PI; },
  val(l) { const s = M.hog && l.hog ? { ...l, ...l.hog } : l; return { p: s.p, m: s.m, b: s.b, h: s.h }; },
  satt() { if (this.kalla) this.lage = this.val(this.kalla); if (!this.ror) Object.assign(this, { p: this.lage.p.clone(), m: this.lage.m.clone(), b: this.lage.b, h: this.lage.h }); this.mata(); },
  mata() { kam.fov = kl(this.fov(this), 12, 88); kam.position.copy(this.p); kam.lookAt(this.m); kam.updateProjectionMatrix(); kam.updateMatrixWorld(); },
  async till(l, s = 1.2, e = E.inut) {
    this.kalla = l; this.lage = this.val(l); const a = { p: this.p.clone(), m: this.m.clone(), b: this.b, h: this.h }, id = this.ror = {}, n = this.lage;
    if (s) await glid(s, t => { if (this.ror !== id) return; this.p.lerpVectors(a.p, n.p, t); this.m.lerpVectors(a.m, n.m, t); this.b = mix(a.b, n.b, t); this.h = mix(a.h, n.h, t); }, e);
    if (this.ror === id) { this.ror = null; this.satt(); }
  },
  skaka(a = .25) { if (!M.lugn) this.sk = a; },
  uppdatera(dt) {
    this.mata(); if (M.lugn) return; const t = M.t; kam.position.x += Math.sin(t * .35) * .1 + this.lut.x * .25; kam.position.y += Math.sin(t * .27) * .06 + this.lut.y * .1;
    if (this.sk > .002) { kam.position.x += (Math.random() - .5) * this.sk; kam.position.y += (Math.random() - .5) * this.sk; this.sk *= .9; } kam.lookAt(this.m); kam.updateMatrixWorld();
  },
};
// Punkt i världen för en plats på skärmen (-1…1), på ett visst avstånd från kameran. Räknas för spelets kameraläge.
const hk = new T.PerspectiveCamera(), str = new T.Raycaster();
function spelkam() { const l = K.lage; hk.fov = kl(K.fov(l), 12, 88); hk.aspect = kam.aspect; hk.position.copy(l.p); hk.lookAt(l.m); hk.updateProjectionMatrix(); hk.updateMatrixWorld(); return hk; }
export const P = (x, y, d = 8) => { const c = spelkam(), h = Math.tan(c.fov * Math.PI / 360) * d; return V(x * h * c.aspect, y * h, -d).applyMatrix4(c.matrixWorld); };
export const halvh = (d = 8) => Math.tan(spelkam().fov * Math.PI / 360) * d, halvb = (d = 8) => halvh(d) * kam.aspect;
// Punkt på marken under en plats på skärmen
export const G = (x, y, h = 0) => { const c = spelkam(); str.setFromCamera(new T.Vector2(x, y), c); const r = str.ray, t = (h - r.origin.y) / r.direction.y; return r.origin.clone().addScaledVector(r.direction, t > 0 && t < 90 ? t : 30); };
export const vridTill = (o, l = K.lage) => { o.lookAt(l.p); return o; };

// ---------- Tryck ----------
let tr = new Set(), drar = null; export const tryckbara = () => tr;
const pv = V();
// Barnfingrar är inte exakta: närmaste sak inom en generös cirkel vinner.
export function tryckbar(o, f, { r = .6, dy = 0, dra = null, rx = 0 } = {}) { const q = { o, f, r, rx: rx || r, dy, dra }; tr.add(q); o.userData.tr = q; return () => { tr.delete(q); if (o.userData.tr === q) o.userData.tr = null; }; }
export const inteTryck = o => { const q = o.userData.tr; if (q) { tr.delete(q); o.userData.tr = null; } };
export const rensaTryck = () => { tr = new Set(); drar = null; };
export function skarmpunkt(o, dy = 0) { o.updateWorldMatrix(true, false); pv.set(0, dy, 0).applyMatrix4(o.matrixWorld); const z = pv.clone().applyMatrix4(kam.matrixWorldInverse).z; pv.project(kam); return { x: (pv.x + 1) / 2 * M.w, y: (1 - pv.y) / 2 * M.h, px: M.h / 2 / Math.tan(kam.fov * Math.PI / 360) / Math.max(-z, .1), fram: z < 0 }; }
export function hitta(x, y) { let b = null, bd = 1; for (const q of tr) { if (!q.o.visible || !q.o.parent) continue; const s = skarmpunkt(q.o, q.dy); if (!s.fram) continue; const k = q.o.getWorldScale(pv).x * s.px, d = Math.hypot((x - s.x) / Math.max(q.rx * k * 1.2, 30), (y - s.y) / Math.max(q.r * k * 1.2, 30)); if (d < bd) { bd = d; b = q; } } return b; }
export const lyssna = { ner: null, flytt: null, upp: null };
export function kopplaPekare(el) {
  const pos = e => { const r = el.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  el.addEventListener('pointerdown', e => { if (drar) return; const [x, y] = pos(e); M.senast = M.t; try { el.setPointerCapture(e.pointerId); } catch { } const q = hitta(x, y); if (lyssna.ner?.(x, y, q) === false) return; if (!q) return; if (q.dra) { drar = { q, id: e.pointerId }; q.dra.start?.(x, y); } else q.f?.(x, y); });
  el.addEventListener('pointermove', e => { const [x, y] = pos(e); K.lut.x += (x / M.w * 2 - 1 - K.lut.x) * .06; K.lut.y += (1 - y / M.h * 2 - K.lut.y) * .06; M.pek = [x, y]; if (drar?.id === e.pointerId) drar.q.dra.flytt?.(x, y); else lyssna.flytt?.(x, y, e.buttons > 0); });
  const upp = e => { const [x, y] = pos(e); if (drar?.id === e.pointerId) { const d = drar; drar = null; d.q.dra.slapp?.(x, y); } else lyssna.upp?.(x, y); };
  el.addEventListener('pointerup', upp); el.addEventListener('pointercancel', upp);
}
// Strålen från en skärmpunkt till ett plan rakt framför kameran på avstånd d
export const traff = (x, y, d = 8) => { const h = Math.tan(kam.fov * Math.PI / 360) * d; return V((x / M.w * 2 - 1) * h * kam.aspect, (1 - y / M.h * 2) * h, -d).applyMatrix4(kam.matrixWorld); };
export const traffMark = (x, y, h = 0) => { str.setFromCamera(new T.Vector2(x / M.w * 2 - 1, 1 - y / M.h * 2), kam); const r = str.ray, t = (h - r.origin.y) / r.direction.y; return r.origin.clone().addScaledVector(r.direction, t > 0 && t < 90 ? t : 30); };

// ---------- Bilder ----------
const tl = new T.TextureLoader(), tex = new Map();
function hamtaBild(w) { if (!tex.has(w)) { let k; const p = new Promise(r => { k = r; }), t = tl.load(fil(w), () => k(true), undefined, () => { tex.delete(w); bm.delete(w); k(false); }); /* nästa kort med bilden försöker hämta den igen */ t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; tex.set(w, { t, p }); } return tex.get(w); }
export const textur = w => hamtaBild(w).t, forladda = l => Promise.all(l.map(w => hamtaBild(w).p));
const pg = new T.PlaneGeometry(1, 1), bm = new Map();
// En bild som står i 3D-världen. s = storlek.
export function bild(w, s = 1, { skugga = false } = {}) {
  if (!bm.has(w)) bm.set(w, new T.MeshBasicMaterial({ map: textur(w), transparent: true, alphaTest: .04, toneMapped: false, fog: false, side: T.DoubleSide }));
  const m = new T.Mesh(pg, bm.get(w)); m.scale.setScalar(s); const g = new T.Group(); g.add(m); g.userData = { ord: w, m }; if (skugga) { const k = flack(s * .9, .3); k.position.y = -s * .5 + .02; g.add(k); } return g;
}
// Mjuk rund skugga och ljussken
const rund = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff'); g.addColorStop(.35, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new T.CanvasTexture(c); })();
export function flack(s = 1, op = .35, c = '#1b1035') { const m = new T.Mesh(pg, new T.MeshBasicMaterial({ map: rund, color: c, transparent: true, opacity: op, depthWrite: false, toneMapped: false })); m.rotation.x = -Math.PI / 2; m.scale.setScalar(s); m.renderOrder = 1; return m; }
export function glod(s = 1, c = '#ffd36b', op = .7) { const m = new T.Sprite(new T.SpriteMaterial({ map: rund, color: c, transparent: true, opacity: op, depthWrite: false, blending: T.AdditiveBlending, toneMapped: false, fog: false })); m.scale.setScalar(s); return m; }

// ---------- Partiklar ----------
// Äldre webbläsare saknar rundade hörn
CanvasRenderingContext2D.prototype.roundRect ??= function (x, y, w, h, r) { this.moveTo(x + r, y); this.arcTo(x + w, y, x + w, y + h, r); this.arcTo(x + w, y + h, x, y + h, r); this.arcTo(x, y + h, x, y, r); this.arcTo(x, y, x + w, y, r); this.closePath(); };
const MAXP = 700, ark = (() => { // former på ett ark: rund, stjärna, hjärta, konfetti, gnista, flinga, bubbla, blad
  const c = document.createElement('canvas'); c.width = 512; c.height = 64; const x = c.getContext('2d'); x.fillStyle = x.strokeStyle = '#fff'; const till_ = i => { x.setTransform(1, 0, 0, 1, i * 64 + 32, 32); x.beginPath(); };
  till_(0); const g = x.createRadialGradient(0, 0, 0, 0, 0, 28); g.addColorStop(0, '#fff'); g.addColorStop(.6, 'rgba(255,255,255,.8)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.arc(0, 0, 28, 0, 7); x.fill(); x.fillStyle = '#fff';
  till_(1); for (let i = 0; i < 10; i++) { const a = i * Math.PI / 5 - Math.PI / 2, r = i % 2 ? 13 : 28; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.closePath(); x.lineJoin = 'round'; x.lineWidth = 5; x.fill(); x.stroke();
  till_(2); x.moveTo(0, 24); x.bezierCurveTo(-40, -6, -20, -34, 0, -12); x.bezierCurveTo(20, -34, 40, -6, 0, 24); x.fill(); till_(3); x.roundRect(-20, -12, 40, 24, 6); x.fill();
  till_(4); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, r = i % 2 ? 5 : 30; x.lineTo(Math.cos(a) * r, Math.sin(a) * r); } x.fill(); till_(5); x.lineWidth = 6; x.lineCap = 'round'; for (let i = 0; i < 3; i++) { const a = i * Math.PI / 3; x.moveTo(-Math.cos(a) * 24, -Math.sin(a) * 24); x.lineTo(Math.cos(a) * 24, Math.sin(a) * 24); } x.stroke();
  till_(6); x.lineWidth = 5; x.arc(0, 0, 24, 0, 7); x.globalAlpha = .9; x.stroke(); x.globalAlpha = .22; x.fill(); x.globalAlpha = 1; x.beginPath(); x.arc(-9, -10, 5, 0, 7); x.fill(); till_(7); x.ellipse(0, 0, 26, 13, .5, 0, 7); x.fill();
  const t = new T.CanvasTexture(c); t.generateMipmaps = false; t.minFilter = T.LinearFilter; return t;
})();
export const FORM = { rund: 0, stjarna: 1, hjarta: 2, konfetti: 3, gnista: 4, flinga: 5, bubbla: 6, blad: 7 };
const pa = { p: new Float32Array(MAXP * 3), c: new Float32Array(MAXP * 4), d: new Float32Array(MAXP * 3) }, liv = Array.from({ length: MAXP }, () => ({ l: 0 }));
const pgeo = new T.BufferGeometry(); pgeo.setAttribute('position', new T.BufferAttribute(pa.p, 3)); pgeo.setAttribute('col', new T.BufferAttribute(pa.c, 4)); pgeo.setAttribute('dat', new T.BufferAttribute(pa.d, 3));
const pmat = new T.ShaderMaterial({ uniforms: { ark: { value: ark }, k: { value: 1 } }, transparent: true, depthWrite: false, vertexShader: 'attribute vec4 col;attribute vec3 dat;varying vec4 vc;varying vec2 vd;uniform float k;void main(){vc=col;vd=dat.yz;vec4 m=modelViewMatrix*vec4(position,1.);gl_PointSize=dat.x*k/max(-m.z,.1);gl_Position=projectionMatrix*m;}', fragmentShader: 'uniform sampler2D ark;varying vec4 vc;varying vec2 vd;void main(){vec2 u=gl_PointCoord-.5;float s=sin(vd.y),c=cos(vd.y);u=mat2(c,-s,s,c)*u*1.3+.5;if(u.x<0.||u.x>1.||u.y<0.||u.y>1.)discard;vec4 t=texture2D(ark,vec2((vd.x+u.x)/8.,1.-u.y));if(t.a<.02)discard;gl_FragColor=vec4(vc.rgb,vc.a*t.a);\n#include <colorspace_fragment>\n}' });
const moln = new T.Points(pgeo, pmat); moln.frustumCulled = false; moln.renderOrder = 20; scen.add(moln); let pn = 0; const kc = new T.Color();
export function gnista(p, o = {}) { const q = liv[pn = (pn + 1) % MAXP]; kc.set(o.c || '#fff'); Object.assign(q, { x: p.x, y: p.y, z: p.z, vx: o.vx || 0, vy: o.vy || 0, vz: o.vz || 0, g: o.g ?? 0, l: o.l || 1, l0: o.l || 1, s: o.s || .3, f: o.f || 0, r: rnd(6.3), vr: o.vr ?? rnd(-3, 3), a: o.a ?? 1, luft: o.luft ?? .6, vag: o.vag || 0, cr: kc.r, cg: kc.g, cb: kc.b, in_: o.in_ || .08, mark: o.mark }); return q; }
varje(dt => {
  pmat.uniforms.k.value = M.h * M.dpr / (2 * Math.tan(kam.fov * Math.PI / 360));
  for (let i = 0; i < MAXP; i++) {
    const q = liv[i]; if (q.l <= 0) { pa.c[i * 4 + 3] = 0; pa.d[i * 3] = 0; continue; } q.l -= dt; q.vy -= q.g * dt; const k = Math.exp(-q.luft * dt); q.vx *= k; q.vz *= k; if (q.g > 0) q.vy *= Math.exp(-q.luft * .4 * dt); q.x += (q.vx + (q.vag ? Math.sin(M.t * 2 + i) * q.vag : 0)) * dt; q.y += q.vy * dt; q.z += q.vz * dt; q.r += q.vr * dt; if (q.mark !== undefined && q.y < q.mark) { q.y = q.mark; q.vy *= -.3; q.vx *= .6; }
    const t = 1 - q.l / q.l0; pa.p[i * 3] = q.x; pa.p[i * 3 + 1] = q.y; pa.p[i * 3 + 2] = q.z; pa.c[i * 4] = q.cr; pa.c[i * 4 + 1] = q.cg; pa.c[i * 4 + 2] = q.cb; pa.c[i * 4 + 3] = q.a * Math.min(1, t / q.in_, (1 - t) * 3); pa.d[i * 3] = q.s; pa.d[i * 3 + 1] = q.f; pa.d[i * 3 + 2] = q.r;
  }
  for (const k in pgeo.attributes) pgeo.attributes[k].needsUpdate = true;
});
const GLADA = ['#ff5a6e', '#ffc83d', '#4fc3ff', '#6fdc7a', '#b78bff', '#ff9d42'];
export const fx = {
  konfetti(p = P(0, .3, 7), n = 70, kraft = 1) { for (let i = 0; i < n; i++) gnista(p, { vx: rnd(-5, 5) * kraft, vy: rnd(3, 9) * kraft, vz: rnd(-3, 3), g: 9, l: rnd(1.6, 2.8), s: rnd(.2, .36), f: en([3, 3, 1, 0]), c: en(GLADA), vr: rnd(-9, 9), luft: 1.2 }); },
  stjarnor(p, n = 14, c = '#ffd23d') { for (let i = 0; i < n; i++) { const a = rnd(6.3), v = rnd(1.5, 4); gnista(p, { vx: Math.cos(a) * v, vy: Math.sin(a) * v, vz: rnd(-1, 1), g: 2, l: rnd(.6, 1.1), s: rnd(.2, .42), f: en([1, 4, 4]), c, luft: 2 }); } },
  hjartan(p, n = 9) { for (let i = 0; i < n; i++) gnista(V(p.x + rnd(-.7, .7), p.y + rnd(-.2, .4), p.z + .3), { vy: rnd(.8, 1.7), vx: rnd(-.3, .3), l: rnd(1.1, 1.9), s: rnd(.3, .52), f: 2, c: en(['#ff4d6d', '#ff86a0']), vr: 0, vag: .5 }); },
  puff(p, n = 10, c = '#ffffff') { for (let i = 0; i < n; i++) { const a = rnd(6.3); gnista(p, { vx: Math.cos(a) * rnd(.6, 1.9), vz: Math.sin(a) * rnd(.4, 1.3), vy: rnd(.1, .9), l: rnd(.4, .8), s: rnd(.4, .85), c, a: .75, luft: 3 }); } },
  plask(p, n = 24, c = '#bdeeff') { for (let i = 0; i < n; i++) { const a = rnd(6.3); gnista(p, { vx: Math.cos(a) * rnd(.4, 2), vz: Math.sin(a) * rnd(.4, 1.4), vy: rnd(2.5, 5.5), g: 10, l: rnd(.6, 1), s: rnd(.14, .34), c: en([c, '#ffffff']) }); } },
  smulor(p, n = 14, c = '#c98a4b') { for (let i = 0; i < n; i++) gnista(p, { vx: rnd(-2, 2), vy: rnd(1, 3.4), vz: rnd(0, 2), g: 9, l: rnd(.5, .9), s: rnd(.1, .22), c, f: en([0, 3]) }); },
  ror(p, n = 26) { for (let i = 0; i < n; i++) { const a = i / n * 6.3; gnista(V(p.x + Math.cos(a) * .3, p.y, p.z), { vx: Math.cos(a) * 2.6, vy: Math.sin(a) * 2.6, l: .7, s: .32, f: 4, c: en(['#b78bff', '#ffd23d', '#7be0ff']), luft: 2 }); } },
  async fyrverkeri(n = 6) { for (let i = 0; i < n; i++) { const p = P(rnd(-.7, .7), rnd(.2, .8), rnd(14, 20)), c = en(GLADA), m = 34; for (let j = 0; j < m; j++) { const a = j / m * 6.3, b = rnd(-1, 1), v = rnd(4, 6); gnista(p, { vx: Math.cos(a) * v * Math.sqrt(1 - b * b), vy: Math.sin(a) * v * Math.sqrt(1 - b * b), vz: b * v, g: 1.6, l: rnd(.9, 1.6), s: rnd(.4, .7), f: en([0, 4, 1]), c, luft: 1.4 }); } M.small?.(); await vanta(rnd(.25, .6)); } },
};

// ---------- Himmel ----------
export function himmel({ topp, mitt, botten, sol = [.4, .5, -.8], solf = '#fff3c4', solk = 1, stj = 0, norr = 0 }) {
  const u = { a: { value: new T.Color(topp) }, b: { value: new T.Color(mitt) }, c: { value: new T.Color(botten) }, s: { value: V(...sol).normalize() }, f: { value: new T.Color(solf) }, k: { value: solk }, st: { value: stj }, no: { value: norr }, t: TID };
  const m = new T.Mesh(new T.SphereGeometry(120, 40, 24), new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, fog: false, uniforms: u, vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `uniform vec3 a,b,c,s,f;uniform float k,st,no,t;varying vec3 d;
    float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);}
    float n(vec2 p){vec2 i=floor(p),q=fract(p);q=q*q*(3.-2.*q);return mix(mix(h(i),h(i+vec2(1,0)),q.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),q.x),q.y);}
    void main(){vec3 e=normalize(d);float y=e.y;vec3 q=mix(b,a,smoothstep(.02,.4,y));q=mix(c,q,smoothstep(-.12,.14,y));float g=max(dot(e,s),0.);q+=f*k*(pow(g,900.)*2.+pow(g,60.)*.22+pow(g,7.)*.16);
    if(st>0.){vec2 p=vec2(atan(e.x,-e.z)*22.,asin(e.y)*26.),i=floor(p),r=fract(p)-.5;float z=h(i);vec2 o=vec2(h(i+3.)-.5,h(i+7.)-.5)*.7;float w=length(r-o);q+=st*step(.72,z)*smoothstep(.13*z,.0,w)*(.6+.4*sin(t*2.+z*60.))*vec3(1.,.96,.88);}
    if(no>0.){float x=atan(e.x,-e.z)*3.;float w=n(vec2(x+t*.05,t*.04))*.35+n(vec2(x*2.3-t*.07,3.))*.12;float v=smoothstep(.0,.05,y-.12-w*.6)*smoothstep(.62,.0,y-.12-w*.6);v*=.55+.45*n(vec2(x*9.,t*.3));q+=no*v*mix(vec3(.1,.95,.6),vec3(.45,.3,1.),smoothstep(.2,.6,y));}
    gl_FragColor=vec4(q,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    }` }));
  m.renderOrder = -10; m.frustumCulled = false; return m;
}
// Mjukt omgivningsljus som speglar sig i leran
let pm = null, omgNu = null; const envs = new Map();
export function omgivning(topp, mitt, mark, styrka = 1) {
  omgNu = [topp, mitt, mark, styrka]; const id = omgNu.join(); if (!envs.has(id)) {
    pm ??= new T.PMREMGenerator(R); const s = new T.Scene(), g = new T.SphereGeometry(10, 24, 16), c = [], a = new T.Color(topp), b = new T.Color(mitt), d = new T.Color(mark), p = g.attributes.position, k = new T.Color();
    for (let i = 0; i < p.count; i++) { const y = p.getY(i) / 10; y > 0 ? k.lerpColors(b, a, Math.sqrt(y)) : k.lerpColors(b, d, Math.min(1, -y * 4)); c.push(k.r * styrka, k.g * styrka, k.b * styrka); }
    g.setAttribute('color', new T.Float32BufferAttribute(c, 3)); s.add(new T.Mesh(g, new T.MeshBasicMaterial({ vertexColors: true, side: T.BackSide })));
    const l = new T.Mesh(new T.PlaneGeometry(7, 4), new T.MeshBasicMaterial({ color: new T.Color(6, 5.6, 5), side: T.DoubleSide })); l.position.set(3, 8, 4); l.lookAt(0, 0, 0); s.add(l); envs.set(id, pm.fromScene(s, .03).texture);
  } scen.environment = envs.get(id);
}
export const slang = o => { o.traverse(m => { if (m.isInstancedMesh) m.dispose(); }); o.removeFromParent(); };
export { mat };
