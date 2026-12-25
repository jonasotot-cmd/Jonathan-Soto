// De färdigritade bakgrunderna. Varje bild är ritad i ett 3D-program och har ett djup: kameran kan gunga, skuggor faller på marken och figurerna kan gå bakom saker.
import * as T from '../lib/three.js';
import { M, V, scen, R, ljus, K } from './motor.js';
import { TID } from './lera.js';
import { hamtaData, hamtaBildfil } from './paket.js';

const filer = new Map(), klara = new Map(); let nu = null, pm = null; const b64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
export const BILDER = new Set(); // de bilder som finns, fylls i av varldar.js
const namnet = (id, vy) => `${id}-${vy}-${M.hog ? 'h' : 'l'}`;
const hamtaBild = f => new Promise((ja, nej) => new T.TextureLoader().load(f, ja, undefined, nej));

// Rutnätet: varje hörn ligger där bilden är djup. q är platsen sedd från bildens kamera, w är vind, vatten och skuggans mörker.
function natet(j) {
  const c = V(...j.p), f = V(...j.m).sub(c).normalize(), r = f.clone().cross(V(0, 1, 0)).normalize(), u = r.clone().cross(f), d = new Uint16Array(b64(j.d).buffer), t = b64(j.t), nx = j.nx, ny = j.ny, X = nx + 2, Y = ny + 2, P = new Float32Array(X * Y * 3), Q = new Float32Array(X * Y * 3), W = new Uint8Array(X * Y * 3), N = new Float32Array(X * Y * 3), Z = new Float32Array(X * Y), p = V();
  for (let y = 0, i = 0; y < Y; y++) for (let x = 0; x < X; x++, i++) { // en ram utanför bilden fyller ut breda och höga skärmar
    const a = Math.min(Math.max(x - 1, 0), nx - 1), b = Math.min(Math.max(y - 1, 0), ny - 1), k = b * nx + a, z = Z[i] = Math.min(2.5 / Math.max(d[k] / 65535, 1e-5), 240), s = x === 0 ? -1.8 : x === X - 1 ? 1.8 : a / (nx - 1) * 2 - 1, h = y === 0 ? 1.8 : y === Y - 1 ? -1.8 : 1 - b / (ny - 1) * 2;
    p.copy(c).addScaledVector(f, z).addScaledVector(r, s * j.hx * z).addScaledVector(u, h * j.hy * z); P.set([p.x, p.y, p.z], i * 3); Q.set([s * z, h * z, z], i * 3); W.set([t[k * 3], t[k * 3 + 1], t[k * 3 + 2]], i * 3); N[i * 3 + 1] = 1;
  }
  const I = new Uint32Array((X - 1) * (Y - 1) * 6); for (let y = 0, n = 0; y < Y - 1; y++) for (let x = 0; x < X - 1; x++) { const a = y * X + x, b = a + 1, e = a + X, g = e + 1; if (Math.abs(1 / Z[a] - 1 / Z[g]) < Math.abs(1 / Z[b] - 1 / Z[e])) I.set([a, e, g, a, g, b], n); else I.set([a, e, b, b, e, g], n); n += 6; }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 3)); g.setAttribute('q', new T.BufferAttribute(Q, 3)); g.setAttribute('w', new T.BufferAttribute(W, 3, true)); g.setIndex(new T.BufferAttribute(I, 1)); return g;
}
function materialet(bild, j) {
  const m = new T.ShadowMaterial({ transparent: false, depthWrite: true, fog: false, toneMapped: false, side: T.DoubleSide });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { bild: { value: bild }, tid: TID, vind: { value: M.lugn ? 0 : 1 }, form: { value: j.hx / j.hy } });
    s.vertexShader = s.vertexShader.replace('void main() {', 'attribute vec3 q;attribute vec3 w;varying vec3 vq;varying vec3 vw;void main() { vq=q;vw=w;');
    s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform sampler2D bild;uniform float tid,vind,form;varying vec3 vq;varying vec3 vw;void main() {').replace(/gl_FragColor = vec4\( color[^;]*;/, `vec2 u=vq.xy/vq.z*.5+.5;float a=u.x*31.*form+u.y*23.,b=.55+.45*sin(tid*.45+u.x*7.+u.y*3.);
      vec2 v=vec2((sin(tid*1.6+a)+.5*sin(tid*2.7+a*2.3+u.y*40.))*b,.4*sin(tid*2.1+a*1.7))*vw.x*vw.x*.0013*vind;
      v+=vec2(sin(u.y*230.+tid*1.5+3.*sin(u.x*21.+tid*.4)),.5*sin(u.x*90.*form+tid*1.2+u.y*60.))*vw.y*vec2(.0014,.0010)*vind;
      vec3 c=texture2D(bild,u+v).rgb;float k=getShadowMask();c*=mix(vec3(vw.z)*vec3(.94,1.,1.1),vec3(1.),k);gl_FragColor=vec4(c,1.);`);
  }; m.customProgramCacheKey = () => 'bakgrund'; return m;
}
// Ljuset runt scenen, så att figurerna lyses upp av just den här världen
// Mörka världar har starkt färgat ljus. Där görs ljuset på figurerna lite vitare och ljusare, så att ansikten och kort syns bra.
const RATT = { grotta: { matt: .5, envk: 1.4, fyll: .5, solk: 1.25, sol: [-.42, .74, .53], farg: '#fff0dc' }, spok: { matt: .42, envk: 1.2, farg: '#e4e2ff' } };
function omljus(j, matt = 0) {
  if (!j.env) return null; const e = b64(j.env), n = e.length / 4, d = new Uint16Array(n * 4); for (let i = 0; i < n; i++) { const k = 2 ** (e[i * 4 + 3] - 128) / 255, c = [0, 1, 2].map(a => e[i * 4 + a] * k), l = c[0] * .2126 + c[1] * .7152 + c[2] * .0722; for (let a = 0; a < 3; a++) d[i * 4 + a] = T.DataUtils.toHalfFloat(c[a] + (l - c[a]) * matt); d[i * 4 + 3] = 15360; }
  const t = new T.DataTexture(d, 64, 32, T.RGBAFormat, T.HalfFloatType); t.mapping = T.EquirectangularReflectionMapping; t.magFilter = t.minFilter = T.LinearFilter; t.wrapS = T.RepeatWrapping; t.needsUpdate = true; pm ??= new T.PMREMGenerator(R); const r = pm.fromEquirectangular(t); t.dispose(); return r;
}
// Hämtar en bild och dess data. Svarar sant om den gick att hämta.
export function hamtaBakgrund(id, vy) {
  const n = namnet(id, vy); if (!BILDER.has(id + '-' + vy)) return Promise.resolve(false);
  if (!filer.has(n)) filer.set(n, (async () => { try { const j = await hamtaData(`varld/${n}.json`), u = URL.createObjectURL(await hamtaBildfil(j, 'b', `varld/${n}.webp`)), t = await hamtaBild(u).finally(() => URL.revokeObjectURL(u)); t.colorSpace = T.SRGBColorSpace; t.wrapS = t.wrapT = T.MirroredRepeatWrapping; t.anisotropy = 4; const o = new T.Mesh(natet(j), materialet(t, j)); o.receiveShadow = true; o.frustumCulled = false; o.renderOrder = -9; R.initTexture(t); klara.set(n, { n, j, t, o, sen: M.t }); stada(); return true; } catch (e) { filer.delete(n); console.warn('bakgrund', n, String(e)); return false; } })());
  return filer.get(n);
}
// Kartans öar och moln och träden vid banan: ritade bilder med genomskinlig kant
const planer = new Map();
export const hamtaPlan = (...l) => Promise.all(l.flat().map(n => { let p = planer.get(n); if (!p) { p = { t: null }; p.klar = hamtaBild(`varld/${n}.webp`).then(t => { t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; p.t = t; return true; }, () => { planer.delete(n); console.warn('bild', n); return false; }); planer.set(n, p); } return p.klar; })).then(l => l.every(Boolean));
export const planbild = n => planer.get(n)?.t;
// En sådan bild som en skiva i världen. dis = hur mycket den ligger i dis (0–1)
export function plan(n, b, h, dis = 0, disf = '#d2ecff') {
  const u = { dis: { value: dis }, disf: { value: new T.Color(disf) } }, m = new T.MeshBasicMaterial({ map: planbild(n), transparent: true, depthWrite: false, toneMapped: false });
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.fragmentShader = s.fragmentShader.replace('void main() {', 'uniform float dis;uniform vec3 disf;void main() {').replace('#include <opaque_fragment>', 'outgoingLight=mix(outgoingLight,disf,dis);\n#include <opaque_fragment>'); }; m.customProgramCacheKey = () => 'plan';
  const o = new T.Mesh(new T.PlaneGeometry(b, h), m); o.userData.dis = u.dis; return o;
}
export const slappPlan = l => l.forEach(n => planbild(n)?.dispose()); // bilden finns kvar men tar ingen plats på grafikkortet
const slapp = b => { b.o.removeFromParent(); b.o.geometry.dispose(); b.o.material.dispose(); b.t.dispose(); b.env?.dispose(); klara.delete(b.n); filer.delete(b.n); };
const stada = () => { const l = [...klara.values()].filter(b => b !== nu).sort((a, b) => a.sen - b.sen); while (l.length > 3) slapp(l.shift()); }; // bara några bilder ligger i minnet
export const bakgrund = () => nu;
// Markens höjd på kartan (0 i spelen, där marken är platt)
export function markh(x, z) { const h = nu?.j.hojd; if (!h) return 0; h.v ||= new Uint16Array(b64(h.d).buffer); const a = Math.min(Math.max((x - h.x0) / (h.x1 - h.x0), 0), .9999) * (h.nx - 1), c = Math.min(Math.max((z - h.z0) / (h.z1 - h.z0), 0), .9999) * (h.nz - 1), i = Math.floor(a), j = Math.floor(c), u = a - i, w = c - j, g = (p, q) => h.v[q * h.nx + p] / 65535 * (h.y1 - h.y0) + h.y0; return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - w) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * w; }
// Visar bilden om den är hämtad, och tänder dess ljus
export function visaBakgrund(id, vy) {
  const b = klara.get(namnet(id, vy)); if (!b) { doljBakgrund(); return null; } if (nu && nu !== b) nu.o.removeFromParent(); nu = b; b.sen = M.t; scen.add(b.o); tand(b); return b;
}
function tand({ j, ...b }) {
  const r = RATT[nu.n.split('-')[0]] || {}, [, , , farg, styrka] = j.sol || [0, 0, 0, '#ffffff', 3], [x, y, z] = r.sol || j.sol || [.5, .7, .5], s = ljus.sol, l = nu.j.vid ||= { spel: [0, 0, 0, 9], karta: [0, 1.5, -6, 17] }[nu.n.split('-')[1]] || [0, 0, 0, 10], m = V(l[0], l[1], l[2]); nu.env ??= omljus(j, r.matt);
  s.target.position.copy(m); s.target.updateMatrixWorld(); s.position.set(x, y, z).multiplyScalar(26).add(m); s.color.set(r.farg || farg); s.intensity = styrka * (j.ex || 1) * (r.solk ?? 1); Object.assign(s.shadow.camera, { left: -l[3], right: l[3], top: l[3], bottom: -l[3], near: 1, far: 60 }); s.shadow.camera.updateProjectionMatrix();
  if (nu.env) { scen.environment = nu.env.texture; scen.environmentIntensity = r.envk ?? 1; ljus.fyll.intensity = r.fyll ?? .25; } scen.fog = new T.Fog(j.dis || '#cfe0f0', 40, 300);
}
export function doljBakgrund() { if (!nu) return; nu.o.removeFromParent(); nu = null; const s = ljus.sol; s.target.position.set(0, 0, 0); s.target.updateMatrixWorld(); Object.assign(s.shadow.camera, { left: -9, right: 9, top: 9, bottom: -9, near: 1, far: 50 }); s.shadow.camera.updateProjectionMatrix(); scen.environmentIntensity = .72; }
// När grafiken har varit borta måste ljuset räknas om
export function aterstall() { pm = null; for (const b of klara.values()) b.env = null; if (nu) tand(nu); }
