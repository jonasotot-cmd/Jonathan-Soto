// Spelar in hur varje figur är formad (listan med mjuka former) så att verkstaden kan göra om den i hög kvalitet.
// Kör: node def.mjs            → def/<id>.json
import fs from 'node:fs';
globalThis.matchMedia = () => ({ matches: false }); globalThis.addEventListener = () => { }; globalThis.window = {}; const ctx = new Proxy({}, { get: (t, k) => k === 'createRadialGradient' || k === 'createLinearGradient' ? () => ({ addColorStop() { } }) : () => { }, set: () => true }); globalThis.document = { createElement: () => ({ getContext: () => ctx }), createElementNS: () => ({ getContext: () => ctx, addEventListener() { }, style: {} }) }; globalThis.Image = class { }; globalThis.CanvasRenderingContext2D = class { };
const D = process.env.APPJS || new URL('../../js/', import.meta.url).pathname, UT = new URL('./def/', import.meta.url).pathname;
const F = await import(D + 'figurer.js'), { Lera } = await import(D + 'lera.js'), G = await import(D + 'ting.js'); const T = await import(D + '../lib/three.js');
const inv = r => new T.Matrix4().makeRotationFromEuler(new T.Euler(...r)).invert().elements;
export class Band extends Lera {
  constructor(o) { super(o); this.l = []; }
  #in(typ, q, o) { const x = { ...this.st, ...o }; const r = { typ, q: q.map(v => +v.toFixed(5)), c: x.c, k: x.k, ben: x.ben ?? 0 }; for (const n of ['mj', 'led', 'kant', 'styrka', 'ty', 'tt']) if (x[n] !== undefined) r[n] = x[n]; for (const n of ['farg', 'krav', 'bort', 'fyll', 'sen']) if (x[n]) r[n] = 1; this.l.push(r); return this; }
  e(p, r, o = {}) { r = typeof r === 'number' ? [r, r, r] : r; if (o.rot) { const m = inv(o.rot); return this.#in('er', [...p, ...r, m[0], m[4], m[8], m[1], m[5], m[9], m[2], m[6], m[10]], o); } return this.#in('e', [...p, ...r], o); }
  c(a, b, r1, r2 = r1, o = {}) { return this.#in('c', [...a, ...b, r1, r2], o); }
  kedja(l, o = {}) { const L = [0]; for (let i = 1; i < l.length; i++) L.push(L[i - 1] + Math.hypot(l[i][0] - l[i - 1][0], l[i][1] - l[i - 1][1], l[i][2] - l[i - 1][2])); for (let i = 1; i < l.length; i++) this.c(l[i - 1].slice(0, 3), l[i].slice(0, 3), l[i - 1][3], l[i][3], { ...o, tt: [L[i - 1] / L.at(-1), L[i] / L.at(-1)], ben: o.benen ? o.benen[i - 1] : o.ben ?? this.st.ben }); return this; }
  b(p, h, r = .05, o = {}) { const m = o.rot ? inv(o.rot) : [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]; return this.#in('b', [...p, ...h, r, m[0], m[4], m[8], m[1], m[5], m[9], m[2], m[6], m[10]], o); }
  t(p, R, r, o = {}) { return this.#in('t', [...p, R, r], o); }
  fri() { console.log('  (en fri form hoppas över)'); return this; }
}
const spara = (id, x) => { fs.writeFileSync(UT + id + '.json', JSON.stringify(x)); console.log(id.padEnd(18), x.l.length, 'former'); };
const NY = await import('./nya.mjs'), { DINOR } = await import('./dinor.mjs'); const FIGURER = { ...NY.HJALTE, ...DINOR };
for (const [id, d0] of [['hero', F.HERO], ...Object.entries(F.ARTER)]) { const d = { ...d0, ...(FIGURER[id] || {}) }, l = new Band({ k: d.k || .12 }); d.lera(l, Object.fromEntries(d.ben.map((b, i) => [b[0], i])), F); spara(id, { l: l.l, ben: d.ben, cell: d.cell, led: d.led || .1, mjuk: d.mjuk || .022, mun: d.mun, ogon: d.ogon, lock: d.lock, h: d.h }); }
for (const [id, d] of Object.entries(NY.DELAR || {})) { const l = new Band({ k: d.k || .08 }); d.lera(l, d.ben ? Object.fromEntries(d.ben.map((b, i) => [b[0], i])) : {}); spara(id, { l: l.l, ben: d.ben, cell: d.cell, led: d.led || .08, mjuk: d.mjuk || .02, mun: d.mun, ogon: d.ogon }); }
const { SAKER } = await import('./sakform.mjs'); for (const id of new Set([...Object.keys(G.TINGLERA), ...Object.keys(SAKER)])) { const x = SAKER[id] || G.TINGLERA[id]; if (typeof x === 'function') continue; const l = new Band({ k: .1 }); x[0](l); spara('ting-' + id, { l: l.l, cell: x[1]?.cell || .06, mjuk: x[1]?.mjuk || .03 }); }
