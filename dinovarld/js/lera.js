// Digital lera: former smälter ihop till en mjuk yta (avståndsfält → nät). Används till alla figurer, träd, stenar och moln.
import * as T from '../lib/three.js';

const rgb = c => { const k = new T.Color(c); return [k.r, k.g, k.b]; };
const len = Math.hypot;

// En klump lera. Varje form: färg (c), ben (ben) som den följer och hur mjukt den smälter ihop med resten (k).
export class Lera {
  constructor({ k = .1, c = '#ffffff', ben = 0 } = {}) { this.add = []; this.sub = []; this.far = []; this.krv = []; this.st = { k, c, ben }; this.lo = [9e9, 9e9, 9e9]; this.hi = [-9e9, -9e9, -9e9]; }
  set(o) { Object.assign(this.st, o); return this; }
  #ny(d, lo, hi, o) {
    const q = { ...this.st, ...o }; q.d = d; q.rgb = rgb(q.c);
    if (q.farg) { this.far.push(q); return this; } // bara färg, ingen form
    if (q.krav) { this.krv.push(q); return this; } // behåll bara det som ligger innanför
    if (q.bort) { this.sub.push(q); return this; }
    for (let i = 0; i < 3; i++) { this.lo[i] = Math.min(this.lo[i], lo[i]); this.hi[i] = Math.max(this.hi[i], hi[i]); }
    this.add.push(q); return this;
  }
  fri(d, lo, hi, o = {}) { return this.#ny(d, lo, hi, o); }
  // figurens yta som en funktion, så att en mun kan formas exakt efter ansiktet
  yta() { const A = this.add; return (x, y, z) => { let d = 9e9; for (let i = 0; i < A.length; i++) { const q = A[i], e = q.d(x, y, z); if (i === 0) { d = e; continue; } const k = q.k, h = k - Math.abs(d - e); d = Math.min(d, e) - (h > 0 ? h * h / k * .25 : 0); } return d; }; }
  // ellipsoid: mitt, radier, ev. rot: [x,y,z]
  e(p, r, o = {}) {
    r = typeof r === 'number' ? [r, r, r] : r; const [px, py, pz] = p, [a, b, c] = r, R = Math.max(a, b, c); let f;
    const inv = 1 / a, inb = 1 / b, inc = 1 / c;
    const e = (x, y, z) => { const u = x * inv, v = y * inb, w = z * inc, k0 = Math.sqrt(u * u + v * v + w * w); if (k0 < 1e-4) return -Math.min(a, b, c); const k1 = Math.sqrt(u * inv * u * inv + v * inb * v * inb + w * inc * w * inc); return k0 * (k0 - 1) / k1; };
    if (a === b && b === c) f = (x, y, z) => { x -= px; y -= py; z -= pz; return Math.sqrt(x * x + y * y + z * z) - a; };
    else if (o.rot) { const m = new T.Matrix4().makeRotationFromEuler(new T.Euler(...o.rot)).invert().elements; f = (x, y, z) => { x -= px; y -= py; z -= pz; return e(m[0] * x + m[4] * y + m[8] * z, m[1] * x + m[5] * y + m[9] * z, m[2] * x + m[6] * y + m[10] * z); }; }
    else f = (x, y, z) => e(x - px, y - py, z - pz);
    const q = o.rot ? [R, R, R] : r; return this.#ny(f, p.map((v, i) => v - q[i]), p.map((v, i) => v + q[i]), o);
  }
  // korv: från a till b med radie ra och rb
  c(a, b, r1, r2 = r1, o = {}) {
    const [ax, ay, az] = a, bx = b[0] - ax, by = b[1] - ay, bz = b[2] - az, l2 = bx * bx + by * by + bz * bz, rr = r1 - r2, a2 = l2 - rr * rr, il2 = 1 / l2, s = Math.sign(rr) * rr * rr;
    const f = (x, y, z) => {
      x -= ax; y -= ay; z -= az; const t = x * bx + y * by + z * bz, q = t - l2, u = x * l2 - bx * t, v = y * l2 - by * t, w = z * l2 - bz * t, x2 = u * u + v * v + w * w, y2 = t * t * l2, z2 = q * q * l2, k = s * x2;
      if (Math.sign(q) * a2 * z2 > k) return Math.sqrt(x2 + z2) * il2 - r2;
      if (Math.sign(t) * a2 * y2 < k) return Math.sqrt(x2 + y2) * il2 - r1;
      return (Math.sqrt(x2 * a2 * il2) + t * rr) * il2 - r1;
    };
    return this.#ny(f, a.map((v, i) => Math.min(v - r1, b[i] - r2)), a.map((v, i) => Math.max(v + r1, b[i] + r2)), o);
  }
  // kedja av korvar genom flera punkter [x,y,z,r]
  kedja(l, o = {}) { for (let i = 1; i < l.length; i++) this.c(l[i - 1].slice(0, 3), l[i].slice(0, 3), l[i - 1][3], l[i][3], { ...o, ben: o.benen ? o.benen[i - 1] : o.ben ?? this.st.ben }); return this; }
  // rundad låda: mitt, halva mått, hörnradie
  b(p, h, r = .05, o = {}) {
    const [px, py, pz] = p, m = o.rot ? new T.Matrix4().makeRotationFromEuler(new T.Euler(...o.rot)).invert().elements : null, [a, b, c] = h.map(v => v - r), R = len(...h);
    const f = (x, y, z) => { x -= px; y -= py; z -= pz; if (m) { const u = m[0] * x + m[4] * y + m[8] * z, v = m[1] * x + m[5] * y + m[9] * z; z = m[2] * x + m[6] * y + m[10] * z; x = u; y = v; } x = Math.abs(x) - a; y = Math.abs(y) - b; z = Math.abs(z) - c; const u = Math.max(x, 0), v = Math.max(y, 0), w = Math.max(z, 0); return Math.sqrt(u * u + v * v + w * w) + Math.min(Math.max(x, y, z), 0) - r; };
    const q = m ? [R, R, R] : h; return this.#ny(f, p.map((v, i) => v - q[i]), p.map((v, i) => v + q[i]), o);
  }
  // ring runt y-axeln
  t(p, R, r, o = {}) { const [px, py, pz] = p; return this.#ny((x, y, z) => { x -= px; y -= py; z -= pz; const q = Math.sqrt(x * x + z * z) - R; return Math.sqrt(q * q + y * y) - r; }, [px - R - r, py - r, pz - R - r], [px + R + r, py + r, pz + R + r], o); }
  // båda sidor: f(sida) körs med s = -1 och 1
  par(f) { f(-1, 'V'); f(1, 'H'); return this; }

  bygg({ cell = .05, brus = null, mala = null, ben = null, mjuk = .03, led = .09, ao = 1, skugga = '#5b3f8c' } = {}) {
    const A = this.add, B = this.sub, Fg = this.far, n = A.length, D = new Float64Array(n);
    const yta = this.yta(), Kr = this.krv;
    const falt = (x, y, z) => {
      let d = yta(x, y, z);
      for (let i = 0; i < B.length; i++) { const q = B[i], e = -q.d(x, y, z), k = q.k, h = k - Math.abs(d - e); d = Math.max(d, e) + (h > 0 ? h * h / k * .25 : 0); }
      for (let i = 0; i < Kr.length; i++) d = Math.max(d, Kr[i].d(x, y, z));
      return brus ? d + brus(x, y, z) : d;
    };
    const pad = cell * 2.2 + (brus ? .12 : 0) + .04, lo = this.lo.map(v => v - pad), N = this.hi.map((v, i) => Math.ceil((v + pad - lo[i]) / cell / 4) * 4), [nx, ny, nz] = N, sx = nx + 1, sy = ny + 1, F = new Float32Array(sx * sy * (nz + 1)), ix = (i, j, k) => i + sx * (j + sy * k), gr = 4 * cell * 1.05;
    for (let k = 0; k <= nz; k += 4) for (let j = 0; j <= ny; j += 4) for (let i = 0; i <= nx; i += 4) {
      const c = falt(lo[0] + (i + 1.5) * cell, lo[1] + (j + 1.5) * cell, lo[2] + (k + 1.5) * cell), near = Math.abs(c) < gr;
      for (let c3 = k; c3 < Math.min(k + 4, nz + 1); c3++) for (let c2 = j; c2 < Math.min(j + 4, ny + 1); c2++) for (let c1 = i; c1 < Math.min(i + 4, nx + 1); c1++) F[ix(c1, c2, c3)] = near ? falt(lo[0] + c1 * cell, lo[1] + c2 * cell, lo[2] + c3 * cell) : c;
    }
    const V = [], I = [], idx = new Int32Array(nx * ny * nz).fill(-1), jx = (i, j, k) => i + nx * (j + ny * k), h = [0, 0, 0, 0, 0, 0, 0, 0];
    const K = [[0, 1], [2, 3], [4, 5], [6, 7], [0, 2], [1, 3], [4, 6], [5, 7], [0, 4], [1, 5], [2, 6], [3, 7]];
    for (let k = 0; k < nz; k++) for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
      let m = 0; for (let q = 0; q < 8; q++) { h[q] = F[ix(i + (q & 1), j + (q >> 1 & 1), k + (q >> 2))]; if (h[q] < 0) m |= 1 << q; }
      if (!m || m === 255) continue; let x = 0, y = 0, z = 0, c = 0;
      for (const [a, b] of K) if (h[a] < 0 !== h[b] < 0) { const t = h[a] / (h[a] - h[b]); x += (a & 1) + ((b & 1) - (a & 1)) * t; y += (a >> 1 & 1) + ((b >> 1 & 1) - (a >> 1 & 1)) * t; z += (a >> 2) + ((b >> 2) - (a >> 2)) * t; c++; }
      idx[jx(i, j, k)] = V.length / 3; V.push(lo[0] + (i + x / c) * cell, lo[1] + (j + y / c) * cell, lo[2] + (k + z / c) * cell);
    }
    const quad = (a, b, c, d, f) => { if (a < 0 || b < 0 || c < 0 || d < 0) return; f ? I.push(a, b, c, a, c, d) : I.push(a, c, b, a, d, c); };
    for (let k = 1; k < nz; k++) for (let j = 1; j < ny; j++) for (let i = 1; i < nx; i++) {
      const s = F[ix(i, j, k)] < 0;
      if (s !== F[ix(i + 1, j, k)] < 0) quad(idx[jx(i, j - 1, k - 1)], idx[jx(i, j, k - 1)], idx[jx(i, j, k)], idx[jx(i, j - 1, k)], s);
      if (s !== F[ix(i, j + 1, k)] < 0) quad(idx[jx(i - 1, j, k - 1)], idx[jx(i - 1, j, k)], idx[jx(i, j, k)], idx[jx(i, j, k - 1)], s);
      if (s !== F[ix(i, j, k + 1)] < 0) quad(idx[jx(i - 1, j - 1, k)], idx[jx(i, j - 1, k)], idx[jx(i, j, k)], idx[jx(i - 1, j, k)], s);
    }
    // lösa smulor längst ut på tunna delar tas bort
    { const f = Int32Array.from({ length: V.length / 3 }, (_, i) => i), rot = a => { while (f[a] !== a) a = f[a] = f[f[a]]; return a; }; for (let i = 0; i < I.length; i += 3) { const a = rot(I[i]); f[rot(I[i + 1])] = a; f[rot(I[i + 2])] = a; } const m = new Map(); for (let i = 0; i < f.length; i++) { const r = rot(i); m.set(r, (m.get(r) || 0) + 1); } const min = Math.min(45, f.length * .02); if ([...m.values()].some(x => x < min)) { const J = []; for (let i = 0; i < I.length; i += 3) if (m.get(rot(I[i])) >= min) J.push(I[i], I[i + 1], I[i + 2]); I.length = 0; for (const x of J) I.push(x); } }
    const nv = V.length / 3, P = new Float32Array(V), Q = new Float32Array(nv * 3), C = new Float32Array(nv * 3), e = cell * .4, sk = rgb(skugga), g = [0, 0, 0], col = [0, 0, 0];
    const SI = ben && new Uint8Array(nv * 4), SW = ben && new Float32Array(nv * 4), nb = ben ? ben.length : 0, bw = new Float64Array(nb);
    const grad = (x, y, z) => { g[0] = falt(x + e, y, z) - falt(x - e, y, z); g[1] = falt(x, y + e, z) - falt(x, y - e, z); g[2] = falt(x, y, z + e) - falt(x, y, z - e); const l = len(...g) || 1; g[0] /= l; g[1] /= l; g[2] /= l; };
    for (let v = 0; v < nv; v++) {
      let x = P[v * 3], y = P[v * 3 + 1], z = P[v * 3 + 2];
      grad(x, y, z); const d = Math.max(-cell, Math.min(cell, falt(x, y, z))); x -= g[0] * d; y -= g[1] * d; z -= g[2] * d; grad(x, y, z);
      P[v * 3] = x; P[v * 3 + 1] = y; P[v * 3 + 2] = z; Q.set(g, v * 3);
      let mi = 9e9; for (let i = 0; i < n; i++) { D[i] = A[i].d(x, y, z); if (D[i] < mi) mi = D[i]; }
      let sw = 0; col.fill(0); for (let i = 0; i < n; i++) { const q = A[i], w = Math.exp(-(D[i] - mi) / (q.mj || mjuk)); if (w < .002) continue; sw += w; for (let c = 0; c < 3; c++) col[c] += q.rgb[c] * w; }
      for (let c = 0; c < 3; c++) col[c] /= sw;
      for (const q of Fg) { const w = Math.max(0, Math.min(1, .5 - q.d(x, y, z) / (q.kant || Math.max(.03, cell * 1.7)))), u = w * w * (3 - 2 * w) * (q.styrka ?? 1); if (u > 0) for (let c = 0; c < 3; c++) col[c] += (q.rgb[c] - col[c]) * u; }
      if (B.length) { const du = yta(x, y, z); for (const q of B) if (q.fyll && Math.abs(q.d(x, y, z)) < cell) { const u = Math.max(0, Math.min(1, (-du - cell * .12) / (cell * .5))); for (let c = 0; c < 3; c++) col[c] += (q.rgb[c] - col[c]) * u; } }
      if (mala) mala(x, y, z, g, col);
      if (ao) { let o = 0; for (const [r, w] of [[.07, .5], [.18, .32], [.4, .18]]) o += w * Math.max(0, Math.min(1, falt(x + g[0] * r, y + g[1] * r, z + g[2] * r) / r)); o = 1 - (1 - o) * .62 * ao; for (let c = 0; c < 3; c++) col[c] *= sk[c] * (1 - o) * .9 + o; }
      C.set(col, v * 3);
      if (ben) {
        bw.fill(0); for (let i = 0; i < n; i++) { const w = Math.exp(-(D[i] - mi) / (A[i].led || led)); if (w > bw[A[i].ben]) bw[A[i].ben] = w; }
        let t = 0; for (let s = 0; s < 4; s++) { let b = 0; for (let i = 1; i < nb; i++) if (bw[i] > bw[b]) b = i; SI[v * 4 + s] = b; SW[v * 4 + s] = bw[b]; t += bw[b]; bw[b] = 0; }
        for (let s = 0; s < 4; s++) SW[v * 4 + s] /= t;
      }
    }
    const geo = new T.BufferGeometry(); geo.setAttribute('position', new T.BufferAttribute(P, 3)); geo.setAttribute('normal', new T.BufferAttribute(Q, 3)); geo.setAttribute('color', new T.BufferAttribute(C, 3));
    if (ben) { geo.setAttribute('skinIndex', new T.BufferAttribute(SI, 4)); geo.setAttribute('skinWeight', new T.BufferAttribute(SW, 4)); }
    geo.setIndex(new T.BufferAttribute(nv > 65535 ? new Uint32Array(I) : new Uint16Array(I), 1)); geo.computeBoundingSphere(); return geo;
  }
}

// Mjukt brus i tre led, till stenar, moln och kullar
const H = (x, y, z) => { let h = (x * 374761393 + y * 668265263 + z * 2147483647) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967295; };
export function brus3(x, y, z) {
  const i = Math.floor(x), j = Math.floor(y), k = Math.floor(z), f = t => t * t * (3 - 2 * t), u = f(x - i), v = f(y - j), w = f(z - k), L = (a, b, t) => a + (b - a) * t;
  return L(L(L(H(i, j, k), H(i + 1, j, k), u), L(H(i, j + 1, k), H(i + 1, j + 1, k), u), v), L(L(H(i, j, k + 1), H(i + 1, j, k + 1), u), L(H(i, j + 1, k + 1), H(i + 1, j + 1, k + 1), u), v), w) * 2 - 1;
}

// Material med mjuk kantljus, så att figurerna glöder lite i konturen
const matt = new Map();
export function mat({ c = '#ffffff', r = .62, m = 0, kant = .35, kf = '#fff1dc', vc = false, em = '#000000', ei = 1, op = 1, sida = T.FrontSide, env = .55, vaj = 0, lava = 0, key = '' } = {}) {
  const id = [c, r, m, kant, kf, vc, em, ei, op, sida, env, vaj, lava, key].join(); if (matt.has(id)) return matt.get(id);
  const M = new T.MeshStandardMaterial({ color: c, roughness: r, metalness: m, vertexColors: vc, emissive: em, emissiveIntensity: ei, transparent: op < 1, opacity: op, side: sida, envMapIntensity: env, depthWrite: op >= 1 });
  M.onBeforeCompile = s => {
    s.uniforms.uKant = { value: new T.Color(kf).multiplyScalar(kant) }; s.uniforms.uTid = TID;
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uKant;').replace('#include <opaque_fragment>', 'float kf=pow(1.-clamp(dot(normalize(vViewPosition),normal),0.,1.),3.);outgoingLight+=uKant*kf*(.35+.65*clamp(normal.y*.5+.5,0.,1.))*(.4+diffuseColor.rgb);\n#include <opaque_fragment>');
    if (lava) { // glödande sprickor i marken (1) eller lavaströmmar på vulkanen (2)
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      varying vec3 vO;uniform float uTid;vec2 lh(vec2 p){return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5);}
      float ln(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(lh(i).x,lh(i+vec2(1,0)).x,f.x),mix(lh(i+vec2(0,1)).x,lh(i+vec2(1,1)).x,f.x),f.y);}
      float lv(vec2 p){vec2 i=floor(p),f=fract(p);float m=9.,n=9.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),o=lh(i+g)*.84+.08;float e=length(g+o-f);if(e<m){n=m;m=e;}else n=min(n,e);}return n-m;}`).replace('#include <emissivemap_fragment>', lava === 1 ? `#include <emissivemap_fragment>
      {vec2 q=vO.xz;float r=length(vec2(q.x*.8,q.y-1.));vec2 w=q*.36+vec2(ln(q*.7),ln(q*.7+9.))*.55;float e=lv(w),m=smoothstep(.42,.6,ln(q*.13+3.))*smoothstep(5.4,8.4,r);float pu=.72+.28*sin(uTid*1.4+q.x*.5+q.y*.3);totalEmissiveRadiance+=(vec3(2.6,.62,.06)*smoothstep(.075,.02,e)+vec3(.62,.1,.02)*smoothstep(.34,.0,e))*m*pu;diffuseColor.rgb*=1.-m*smoothstep(.09,.03,e)*.8;}` : `#include <emissivemap_fragment>
      {float a=atan(vO.x,vO.z),y=vO.y,g=0.;for(int i=0;i<5;i++){float k=float(i),c=-1.35+k*.66+sin(y*(.8+k*.13)+k*2.1)*.12;g=max(g,smoothstep(1.,.55,abs(a-c)/(.055+(9.5-y)*.016+.03*ln(vec2(k*7.,y*2.)))));}float fl=ln(vec2(a*16.,y*1.6+uTid*.8))*.6+ln(vec2(a*30.,y*3.4+uTid*1.3))*.4;totalEmissiveRadiance+=g*mix(vec3(1.7,.22,.03),vec3(3.,1.25,.2),smoothstep(.35,.75,fl));diffuseColor.rgb*=1.-g*.85;}`); }
    if (vaj) s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTid;').replace('#include <begin_vertex>', `#include <begin_vertex>
      #ifdef USE_INSTANCING
      vec3 ip=instanceMatrix[3].xyz;
      #else
      vec3 ip=modelMatrix[3].xyz;
      #endif
      float vh=max(position.y,0.);float vv=sin(uTid*1.7+ip.x*.7+ip.z*.9)*.6+sin(uTid*3.1+ip.x*1.9)*.25;transformed.x+=vv*vh*vh*${vaj.toFixed(3)};transformed.z+=cos(uTid*1.3+ip.z)*vh*vh*${(vaj * .5).toFixed(3)};`);
  };
  M.customProgramCacheKey = () => 'k' + vaj + 'l' + lava; matt.set(id, M); return M;
}
export const TID = { value: 0 };
// Färdig lerfigur utan skelett
export const klump = (f, o = {}) => { const l = new Lera(o); f(l); return l.bygg(o); };
