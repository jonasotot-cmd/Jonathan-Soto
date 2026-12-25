// Hämtar färdigräknade 3D-modeller och röstklipp. Saknas en fil räknas modellen ut på plats i stället.
import * as T from '../lib/three.js';
import { FARDIG } from './figurer.js';
import { LJ } from './ljud.js';
import { hamtaYta, slappYta } from './yta.js';
// Figurer med ny, färdigmålad yta. De hämtas tillsammans med modellerna och ersätter de gamla.
const NYA = { bas: ['hero', 'barn'], ang: ['triceratops'], hav: ['plesiosaurus'], vulkan: ['ankylosaurus'], is: ['mammut'], bond: ['parasaurolophus'], stad: ['velociraptor'], djungel: ['brachiosaurus'], spok: ['pteranodon'], grotta: ['spinosaurus'], rymd: ['rymddino'], slott: ['drake'], godis: ['stegosaurus'] };

const redan = new Map();
async function packaUpp(b64) { const b = Uint8Array.from(atob(b64), c => c.charCodeAt(0)); if (typeof DecompressionStream === 'undefined') throw Error('ingen uppackning'); return new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()); }
// Varje värde är sparat som skillnaden mot förra, höga och låga byte för sig. Det gör filerna små.
function geometri(h, B) {
  const n = h.n, m = h.m; let o = h.o; const u16 = (k, zig) => { const r = new Uint16Array(k), a = o, b = o + k; o += 2 * k; for (let i = 0; i < k; i++) r[i] = B[a + i] | B[b + i] << 8; return r; };
  const P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3); for (let a = 0; a < 3; a++) { const d = u16(n), l = h.lo[a], s = (h.hi[a] - l) / 65535; let v = 0; for (let i = 0; i < n; i++) { v = v + d[i] & 65535; P[i * 3 + a] = l + v * s; } }
  for (let a = 0; a < 3; a++) { let v = 0; for (let i = 0; i < n; i++) { v = v + B[o++] & 255; N[i * 3 + a] = (v - 128) / 127; } } for (let a = 0; a < 3; a++) { let v = 0; for (let i = 0; i < n; i++) { v = v + B[o++] & 255; C[i * 3 + a] = (v / 255) ** 2 * 4; } }
  const I = n > 65535 ? new Uint32Array(m) : new Uint16Array(m), d = u16(m), e = h.x ? u16(m) : null; let v = 0; for (let i = 0; i < m; i++) { const z = d[i] + (e ? e[i] * 65536 : 0); v += z & 1 ? -(z + 1 >>> 1) : z >>> 1; I[i] = v; }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(P, 3)); g.setAttribute('normal', new T.BufferAttribute(N, 3)); g.setAttribute('color', new T.BufferAttribute(C, 3)); if (h.s) { g.setAttribute('skinIndex', new T.BufferAttribute(B.slice(o, o + n * 4), 4)); o += n * 4; const w = new Float32Array(n * 4); for (let i = 0; i < n; i++) { let t = 0; for (let j = 0; j < 4; j++) t += w[i * 4 + j] = B[o + i * 4 + j]; for (let j = 0; j < 4; j++) w[i * 4 + j] /= t || 1; } o += n * 4; g.setAttribute('skinWeight', new T.BufferAttribute(w, 4)); }
  g.setIndex(new T.BufferAttribute(I, 1)); g.computeBoundingSphere(); g.computeBoundingBox(); return g;
}
// Hämtar en fil och berättar hur långt den har kommit
async function hamta(f, vid) { const r = await fetch(f); if (!r.ok) throw Error(f + ' ' + r.status); const tot = +r.headers.get('content-length') || 0; if (!r.body || !vid) return r.json(); const l = [], d = r.body.getReader(); let n = 0; for (; ;) { const { done, value } = await d.read(); if (done) break; l.push(value); n += value.length; vid(n, tot); } return JSON.parse(await new Blob(l).text()); }
const gamla = new Map(); // de äldre formerna, om en ny bild inte går att hämta
export const modeller = (id, vid, liten) => { const f = 'modell/' + id + '.json'; if (!redan.has(f)) redan.set(f, (async () => { try { const j = await hamta(f, vid), B = await packaUpp(j.z); for (const k in j.h) { gamla.set(k, () => geometri(j.h[k], B)); if (!FARDIG.has(k)) FARDIG.set(k, gamla.get(k)); } return true; } catch { return false; } })()); return Promise.all([redan.get(f), ...(NYA[id] || []).map(n => hamtaYta(n, FARDIG, null, liten))]).then(l => l[0]); };
// Släpper dinosaurierna från andra världar, så att minnet räcker på äldre plattor
export const slappDjur = (...behall) => { for (const [v, l] of Object.entries(NYA)) if (v !== 'bas' && !behall.includes(v)) for (const n of l) slappYta(n, FARDIG, gamla.get(n)); };
// Kläder och saker till spelen hämtas när de behövs. Saknas en fil används den enklare formen.
const brukade = new Map(); // i den ordning de senast behövdes
export const saker = (...l) => Promise.all(l.flat().map(n => { brukade.delete(n); brukade.set(n, 1); return hamtaYta('ting-' + n, FARDIG); }));
// De som inte har behövts på länge släpps när det blir många. Det som visas nu är alltid kvar.
export const slappSaker = (behall, hogst = 30) => { for (const n of [...brukade.keys()]) { if (brukade.size <= hogst) return; if (!behall.includes(n)) { brukade.delete(n); slappYta('ting-' + n, FARDIG); } } };
export const roster = (id, vid) => { const f = 'ljud/' + id + '.json'; if (!redan.has(f)) redan.set(f, (async () => { try { const j = await hamta(f, vid); Object.assign(LJ.sp, { ...j.sp, ...(window.JAG?.sp || {}) }); Object.assign(LJ.ph, j.ph || {}); return true; } catch { redan.delete(f); return false; } })()); return redan.get(f); };
