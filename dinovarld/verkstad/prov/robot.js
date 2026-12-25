// Provspelar appen med riktiga pekhändelser men snabbspolad klocka
import * as T from '/lib/three.js';
const A = window.APP, { B, K, M, LJ, spar, steg, scen, kam, VARLDAR, V, hitta, skarmpunkt, lyssna } = A, duk = document.getElementById('duk');
const vila = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => r(); c.port2.postMessage(0); });
const andas = ms => new Promise(r => setTimeout(r, ms));
let id = 1; const pek = (t, x, y) => duk.dispatchEvent(new PointerEvent(t, { clientX: x, clientY: y, pointerId: id, bubbles: true, isPrimary: true, buttons: t === 'pointerup' ? 0 : 1 }));
export const tryck = (x, y) => { id++; pek('pointerdown', x, y); pek('pointermove', x + 1, y); pek('pointerup', x + 1, y); };
export const fel = [];
const varna = new Set();
// ---------- Syns saken på riktigt? ----------
// Ritar bilden med och utan saken och jämför med saken ensam. Svaret är hur stor del av den som syns, och hur stor den är på skärmen.
let rt = null; const BW = 260; export const KOLL = { pa: false }; let sett = new Map(), rapp = new Map(), figs = new Map();
const bildav = () => { const R = A.R; R.setRenderTarget(rt); R.clear(); R.render(scen, kam); const b = new Uint8Array(rt.width * rt.height * 4); R.readRenderTargetPixels(rt, 0, 0, rt.width, rt.height, b); R.setRenderTarget(null); return b; };
export function synlig(o, bas) {
  const R = A.R, H = Math.max(40, Math.round(BW * M.h / M.w)); if (!rt || rt.height !== H) { rt?.dispose(); rt = new T.WebGLRenderTarget(BW, H); } const au = R.shadowMap.autoUpdate; R.shadowMap.autoUpdate = false; const a = bas?.length ? bas : bildav(), vis = o.visible; o.visible = false; const b = bildav(); o.visible = vis;
  const bg = scen.background, lag = [], km = kam.layers.mask, ca = R.getClearAlpha(); scen.background = null; R.setClearAlpha(0); o.traverse(x => { lag.push([x, x.layers.mask]); x.layers.set(7); }); kam.layers.set(7); const c = bildav(); lag.forEach(([x, m]) => { x.layers.mask = m; }); kam.layers.mask = km; scen.background = bg; R.setClearAlpha(ca); R.shadowMap.autoUpdate = au;
  let yta = 0, syns = 0, x0 = 1e9, x1 = -1, y0 = 1e9, y1 = -1; for (let i = 0, p = 0; i < c.length; i += 4, p++) if (c[i + 3] > 60) { yta++; const x = p % BW, y = p / BW | 0; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); if (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2]) > 10) syns++; }
  const k = M.w / BW; return { del: yta ? syns / yta : 0, yta, b: x1 < 0 ? 0 : Math.round((x1 - x0 + 1) * k), h: y1 < 0 ? 0 : Math.round((y1 - y0 + 1) * k) };
}
const notera = (k, t) => { if (!rapp.has(k)) rapp.set(k, t); };
// Kontrollerar det som ska tryckas på nu, och några av de andra sakerna. Svarar falskt om barnet borde vänta.
function kolla(m, x, y) {
  const bas = (() => { if (!rt || rt.height !== Math.max(40, Math.round(BW * M.h / M.w))) return null; const au = A.R.shadowMap.autoUpdate; A.R.shadowMap.autoUpdate = false; const b = bildav(); A.R.shadowMap.autoUpdate = au; return b; })();
  if (m) { const z = m.userData.koll_ ??= { max: 0, n: 0 }; if (z.max < .45) { const v = synlig(m, bas); z.max = Math.max(z.max, v.del); z.n++; if (v.del < .3 && z.n < 9) return false; if (v.del < .3) notera('S' + info(m) + z.n, `SKYMD ${info(m)} syns ${Math.round(z.max * 100)} % vid ${Math.round(x)},${Math.round(y)}`); else if (Math.max(v.b, v.h) < 30) notera('L' + info(m), `LITEN ${info(m)} ${v.b}x${v.h}`); }
    const e = document.elementFromPoint(x, y); if (e && e !== duk && !e.contains(duk)) notera('U' + info(m), `UNDER ${e.id || e.className || e.tagName}: ${info(m)} vid ${Math.round(x)},${Math.round(y)}`); }
  for (const [n, o] of [['DINON', B.hero], ['FIGUREN', B.barn]]) { if (!o.visible || !o.parent) continue; const z = figs.get(n) || { max: 0, n: 0 }; figs.set(n, z); if (z.max > .62 || z.n > 7) continue; const v = synlig(o, bas), p = skarmpunkt(o, 1), utanf = p.x < 0 || p.x > M.w || p.y < 0 || p.y > M.h; z.n++; z.max = Math.max(z.max, utanf ? 0 : v.del); }
  let k = 0; for (const q of A.tryckbara()) { const o = q.o; if (!o.visible || !o.parent || o === B.hero || o === B.barn || o === m) continue; const z = sett.get(o) || { max: 0, n: 0, i: info(o) }; sett.set(o, z); if (z.max >= .45 || z.n >= 6 || k >= 3) continue; const v = synlig(o, bas); z.max = Math.max(z.max, v.del); z.n++; k++; }
  return true;
}
function info(o) { return o.userData.ord || o.userData.ch || o.userData.tal || o.type; }
// Trycker på det som appen själv skulle tipsa om
export function gorRatt(slump = 0) {
  const st = document.querySelector('#text .stor'); if (st && !document.getElementById('text').hidden) { st.click(); return true; }
  const l = [...B.tips]; for (let i = l.length - 1; i >= 0; i--) {
    let m; try { m = l[i](); } catch (e) { fel.push('tips: ' + e.message); continue; } if (!m) continue; if (!m.isObject3D) { const p = m.clone().project(kam), x = (p.x + 1) / 2 * M.w, y = (1 - p.y) / 2 * M.h; const q = hitta(x, y); tryck(x, y); if (q?.dra) { q.dra.flytt?.(x, y); q.dra.slapp?.(x, y); } return true; }
    let q = m.userData.tr; if (!q) { let o = m.parent; while (o && !o.userData.tr) o = o.parent; if (o) { q = o.userData.tr; m = o; } } const s = skarmpunkt(m, q?.dy || 0); if (slump && Math.random() < slump) { const f = [...A.tryckbara()].filter(x => x !== q && x.f && x.o.visible && x.o.parent && x.o !== B.hero && x.o !== B.barn); if (f.length) { const g = f[Math.floor(Math.random() * f.length)], p = skarmpunkt(g.o, g.dy); tryck(p.x, p.y); return true; } }
    if (s.x < 0 || s.y < 0 || s.x > M.w || s.y > M.h) { const k = 'utanför skärmen: ' + info(m) + ' ' + Math.round(s.x) + ',' + Math.round(s.y); if (!varna.has(k)) { varna.add(k); gorRatt.ute = (gorRatt.ute || 0) + 1; } return false; }
    if (KOLL.pa && !kolla(m, s.x, s.y)) return 'vanta';
    if (q) { const h = hitta(s.x, s.y); if (h !== q) { const k = 'fel träff: ville ' + info(m) + ' fick ' + (h ? info(h.o) : 'inget'); if (!varna.has(k)) { varna.add(k); fel.push(k); } q.f?.(s.x, s.y); M.senast = M.t; return true; } }
    tryck(s.x, s.y); return true;
  } return false;
}
export async function snabb(sek, { slump = 0, slut = null, dt = .045, var_ = .3, tryckd = true } = {}) { let nast = M.t + .2, t0 = M.t, n = 0; while (M.t - t0 < sek) { steg(dt); for (let k = 0; k < 10; k++) await null; if (++n % 6 === 0) await vila(); if (n % 120 === 0) await andas(1); if (KOLL.stopp && ([...rapp.values()].some(t => t.startsWith(KOLL.stopp)) || (KOLL.stopp === 'DOLD' && [...sett.values()].some(z => z.max < .3 && z.n >= 3)))) return false; if (slut?.()) return true; if (tryckd && M.t > nast) { const g = gorRatt(slump); nast = M.t + (g === 'vanta' ? .4 : g ? var_ : .1); for (let k = 0; k < 10; k++) await null; } } return false; }
export function klargor() { LJ.test = true; M.borta = true; M.fast = 1; }
const nan = () => { let r = null; scen.traverse(o => { if (!r && (Number.isNaN(o.position.x + o.position.y + o.position.z) || Number.isNaN(o.scale.x))) r = o.type + ' ' + JSON.stringify(o.userData).slice(0, 60); }); return r; };
// Spelar ett helt stopp. Svarar med tid och fel
export async function stopp(i, j, n, { slump = 0, max = 420, sek = 0, vrid = null } = {}) {
  const v = VARLDAR[i]; fel.length = 0; varna.clear(); gorRatt.ute = 0; LJ.fel = []; LJ.saknas.clear(); LJ.logg.length = 0; sett = new Map(); rapp = new Map(); figs = new Map(); spar.P.set.oppet = true; spar.P.stj[v.id] ??= [0, 0, 0, 0, 0, 0]; spar.P.stj[v.id][j] = n - 1; const t0 = M.t, r0 = performance.now(); A.spela(i, j); await andas(30); let vr = null;
  if (vrid) { const [w0, h0] = [innerWidth, innerHeight], ja = () => document.querySelectorAll('#prickar .ja').length; await snabb(90, { slump, slut: () => B.nr >= 1 && ja() >= 1 }); await snabb(1.6, { tryckd: false }); const a = [B.nr, ja(), kam.aspect.toFixed(2)]; await window.VRID(...vrid); for (let q = 0; q < 60 && kam.aspect.toFixed(2) === a[2]; q++) await andas(20); await andas(330); await snabb(.4, { tryckd: false }); const e = [B.nr, B.fran, kam.aspect.toFixed(2)]; vr = { fore: a, efter: e, ok: e[0] >= a[0] && e[1] === a[0] && e[2] !== a[2] }; stopp.ater = [w0, h0]; }
  const klar = await snabb(sek || max, { slump, slut: sek ? null : () => spar.P.stj[v.id][j] >= n }); if (!sek && !KOLL.stopp) await snabb(3.5, { tryckd: false }); const x = nan(); const dold = [...sett.values()].filter(z => z.max < .3 && z.n >= 3); const syn = [...rapp.values(), ...[...figs].filter(([, z]) => z.max < .5).map(([n, z]) => `${n} syns högst ${Math.round(z.max * 100)} %`), ...dold.slice(0, 4).map(z => `DOLD ${z.i} syns högst ${Math.round(z.max * 100)} % (${z.n} gånger)`)]; const st_ = spar.P.stj[v.id][j]; if (vrid) { await window.VRID(...stopp.ater); await andas(120); } return { v: v.id, s: v.spel[j].join(' '), n, klar, ...(vr && (!vr.ok || st_ !== n) ? { vrid: vr, st_ } : {}), t: Math.round(M.t - t0), ms: Math.round(performance.now() - r0), ...(x ? { nan: x } : {}), ...(fel.length ? { fel: fel.slice(0, 5) } : {}), ...(LJ.fel.length ? { kras: LJ.fel.map(e => e.slice(0, 420)) } : {}), ...(gorRatt.ute ? { ute: [...varna].filter(q => q.startsWith('utan')).slice(0, 3) } : {}), ...(syn.length ? { syn } : {}), ...(LJ.saknas.size ? { tyst: [...LJ.saknas].slice(0, 12) } : {}) };
}
export const rita = () => { A.R.render(scen, kam); const r = A.R.info.render; return { tri: r.triangles, anrop: r.calls }; };
