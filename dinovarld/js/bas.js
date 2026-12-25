// Det som alla spel delar: figurerna på plats, frågor med röst, kort att välja bland, hjälp, beröm och mynt.
import * as T from '../lib/three.js';
import { M, V, K, P, G, E, lova, vanta, tw, till, poppa, bort, hopp, skaka, kasta, scen, kam, varje, halvb, halvh, vridTill, tryckbar, inteTryck, rensaTryck, lyssna, skarmpunkt, bild, fx, rnd, en, blanda, kl, slang, glod } from './motor.js';
import { STIL, NU } from './varldar.js';
import { VARLDAR, BERÖM, BERÖM_LÄS, BERÖM_RÄKNA, BERÖM_IGEN, FEL, MITT, IPA, BILD, low, tal } from './data.js';
import { ordet, kort, ordkort, talkort, skrift } from './ting.js';
import { saga, fonem, ljudFor, eff, LJ } from './ljud.js';
import * as spar from './spara.js';

export const B = { hero: null, barn: null, g: null, v: null, n: 1, farg: ['#ff5a6e'], acc: '#4fa83d', sist: [], stad: new Set(), tips: new Set(), felet: 0, fel: 0, mynt: 0, fran: 0, nr: 0 };
const $ = id => document.getElementById(id);

// ---------- Knappar och text ovanpå 3D-scenen ----------
export const ui = {
  topp({ hem = null, hor = true, pengar = true, prick = false } = {}) { $('hem').hidden = !hem; $('hem').onclick = hem && (() => { eff('klick'); hem(); }); $('hor').hidden = !hor; $('pengar').hidden = !pengar; if (!prick) $('prickar').innerHTML = ''; ui.mynt(); },
  prick(n, k) { $('prickar').innerHTML = Array.from({ length: n }, (_, i) => `<i class="${i < k ? 'ja' : i === k ? 'nu' : ''}"></i>`).join(''); },
  mynt(ny) { const e = $('pengar'); e.querySelector('b').textContent = spar.mynt(); if (ny) { e.classList.remove('hopp'); void e.offsetWidth; e.classList.add('hopp'); } },
  // Texten längst ner. Varje ord går att trycka på för att höra det.
  text(t, knapp, f) { const e = $('text'); if (!t) { e.hidden = true; return; } const g = spar.P.set.gemener; e.innerHTML = `<p>${t.split(' ').map(w => `<button class="ord">${g ? mening(w) : w}</button>`).join(' ')}</p>${knapp ? `<button class="stor" aria-label="${knapp === 'se' ? 'Titta' : 'Nästa'}">${knapp === 'se' ? '<svg viewBox="0 0 48 48"><path d="M3 24q21-28 42 0q-21 28-42 0z" fill="#fff"/><circle cx="24" cy="24" r="8" fill="#14253b"/></svg>' : '<svg viewBox="0 0 48 48"><path d="M8 24h30M25 10l14 14-14 14" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/></svg>'}</button>` : ''}`; e.hidden = false; e.querySelectorAll('.ord').forEach(b => b.onclick = () => { b.classList.remove('hopp'); void b.offsetWidth; b.classList.add('hopp'); M.senast = M.t; saga(low(b.textContent)); }); const s = e.querySelector('.stor'); if (s) s.onclick = () => { eff('klick'); M.senast = M.t; f(); }; },
  lys(i) { $('text').querySelectorAll('.ord').forEach((b, k) => b.classList.toggle('lys', k === i)); },
};
let forsta = true; const mening = w => { const r = forsta ? w[0] + low(w.slice(1)) : low(w); forsta = /[.!?]/.test(w); return r; };

// ---------- Röst ----------
export const sag = (...l) => { B.sist = l.flat().filter(Boolean); return saga(B.sist); }; // frågan: hörs igen med högtalarknappen
export const igen = () => { M.senast = M.t; return B.sist.length ? B.sistF ? B.sistF() : saga(B.sist) : null; };
let sistB = ''; export const berom = slag => { const e = spar.P.set.egna, l = B.felet ? BERÖM_IGEN : e.length && Math.random() < .3 ? e : Math.random() < .35 ? MITT.bra : slag === 'las' ? [...BERÖM, ...BERÖM_LÄS, ...MITT.las] : slag === 'rakna' ? [...BERÖM, ...BERÖM_RÄKNA, ...MITT.rakna] : BERÖM, f = l.filter(x => x !== sistB); return sistB = en(f.length ? f : l); };
export const lyft = (...l) => { for (const f of l) f.gor(en(['hoppa', 'jubla', 'snurra'])); };
// Rätt svar: stjärnor, glada figurer och beröm
export async function bra(o, slag, ...t) { eff('ratt'); if (o) fx.stjarnor(o.isObject3D ? o.getWorldPosition(V()) : o, 18); lyft(B.hero, B.barn); await saga(...t, berom(slag)); }
export async function inteRatt(o) { B.felet++; eff('fel'); if (o) skaka(o); B.hero.gor('nej'); return saga(en(FEL)); }
export const tjana = n => { spar.P.tjanat += n; B.mynt += n; eff('mynt'); ui.mynt(true); };
export const last = w => { if (BILD[w]) spar.P.ord[w] = (spar.P.ord[w] || 0) + 1; };

// ---------- Platser på skärmen ----------
// Stående skärm: ord överst, figurer i mitten, val underst. Liggande: figurer till vänster, val till höger.
export const zon = () => M.hog ? { hero: [-.42, -.26], barn: [.22, -.32], ox: 0, oy: .62, ob: .92, oh: .15, val: [-.96, .96, -.96, -.42] } : { hero: [-.74, -.5], barn: [-.44, -.6], ox: .28, oy: .52, ob: .66, oh: .2, val: [-.24, .96, -.94, .2] };
// Lägger ut saker i ett rutnät som blir så stort som möjligt i en yta på skärmen
export function lagg(l, { val = zon().val, d = 8, rader = 0, max = 1.5, mell = .16, pop = true, svaj = true } = {}) {
  const [x0, x1, y0, y1] = val, W = (x1 - x0) * halvb(d), H = (y1 - y0) * halvh(d), bw = Math.max(...l.map(o => o.userData.b || 1)) + mell, bh = Math.max(...l.map(o => o.userData.h || 1)) + mell; let b = null;
  for (let r = 1; r <= l.length; r++) { if (rader && r !== rader) continue; const c = Math.ceil(l.length / r), s = Math.min(W / (c * bw), H / (r * bh), max); if (!b || s > b.s * 1.04) b = { s, r, c }; }
  l.forEach((o, i) => { const r = Math.floor(i / b.c), n = r === b.r - 1 ? l.length - b.c * (b.r - 1) : b.c, x = (i % b.c - (n - 1) / 2) * bw * b.s / halvb(d) + (x0 + x1) / 2, y = (y0 + y1) / 2 - (r - (b.r - 1) / 2) * bh * b.s / halvh(d); o.position.copy(P(x, y, d)); vridTill(o); o.userData.y0 = o.position.y; o.userData.x0 = o.position.x; o.userData.s = b.s; o.userData.hem = o.position.clone(); if (!o.parent) B.g.add(o); if (pop) { o.scale.setScalar(.001); vanta(.06 + i * .09).then(() => { eff('pop'); tw(.45, t => { if (!o.userData.fri) o.scale.setScalar(Math.max(b.s * t, .001)); }, E.back); }).catch(() => { }); } else o.scale.setScalar(b.s); });
  if (svaj && !M.lugn) { const rz = l.map(() => rnd(6)); stada(varje(() => l.forEach((o, i) => { if (!o.userData.fri) o.rotation.z = Math.sin(M.t * 1.6 + rz[i]) * .035; }))); } return l;
}
export const stada = f => { B.stad.add(f); return f; };
// Ett ord i stora 3D-bokstäver
export function ordUppe(w, { x, y, b, h, d = 8, farg = B.farg, tom = false, pop = true } = {}) { const z = zon(), g = ordet(w, { farg, tom }), prick = /[ÅÄÖ]/.test(w), s = Math.min((b ?? z.ob) * 2 * halvb(d) / (g.bredd + .2), (h ?? z.oh) * 2 * halvh(d) * (prick ? .84 : 1)); g.position.copy(P(x ?? z.ox, y ?? z.oy, d)); vridTill(g); g.userData.s = s; g.userData.b = g.bredd; B.g.add(g); if (pop) { eff('pop'); poppa(g, s); } else g.scale.setScalar(s); return g; }
// Tryck på en bokstav och hör ljudet
export const ljudbar = (g, w) => g.b.forEach((b, i) => tryckbar(b, () => { hopp(b, .25, .3); const k = ljudFor(w, i); if (k) fonem(k); else saga(low(w)); }, { r: .6, rx: .46 }));
export async function ljuda(g, w, ordet_ = true) { for (let i = 0; i < g.b.length; i++) { const k = ljudFor(w, i); hopp(g.b[i], .3, .34); if (k && IPA[w][i] !== '-') { if (!(await fonem(k))) return false; await vanta(.05); } else await vanta(.1); } return ordet_ ? saga(low(w)) : true; }

// ---------- Figurerna ----------
// Marken stiger utanför mitten. Gm ger punkten på marken som verkligen syns på det stället på skärmen, så att ingen står gömd bakom en kulle.
export const Gm = (x, y) => { const p = G(x, y), h = NU?.g.visible && NU.g.children.find(c => typeof c.userData.h === 'function')?.userData.h; if (!h) return p; const q = G(x, y, 1).sub(p); for (let t = 3; t > 0; t -= .02) { const a = p.clone().addScaledVector(q, t); if (h(a.x, a.z) >= t) return a; } return p; };
export async function stall({ hero, barn, h = 0, ga = true } = {}) {
  const z = zon(), g = h ? (x, y) => G(x, y, h) : Gm, a = g(...(hero || z.hero)), b = g(...(barn || z.barn)); klar(B.hero); klar(B.barn); if (B.barn.rider) { B.barn.removeFromParent(); B.barn.rider = false; B.barn.scale.setScalar(1); scen.add(B.barn); } B.hero.visible = B.barn.visible = true; B.hero.scale.setScalar(B.hero.grund);
  if (ga) { const s = g(-1.35, (hero || z.hero)[1]); B.hero.position.copy(s); B.barn.position.copy(s).add(V(-1.4, 0, .4)); await Promise.all([B.hero.ga(a, { fart: 5, spring: true }), B.barn.ga(b, { fart: 5.6, spring: true })]); } else { B.hero.position.copy(a); B.barn.position.copy(b); }
  B.hero.vand(M.hog ? .25 : .5); B.barn.vand(M.hog ? -.2 : .35); B.plats = { hero: hero || z.hero, barn: barn || z.barn, h };
}
const klar = f => { f.stanna(); f.lage = { ...f.lage, sov: 0, flyg: 0 }; f.titta(null); f.rotation.set(0, f.rotation.y, 0); };
export const mun = () => { const h = B.hero.namn.huvud.getWorldPosition(V()), r = B.hero.rotation.y, s = B.hero.scale.x; return h.add(V(Math.sin(r) * .75 * s, -.05 * s, Math.cos(r) * .75 * s)); };
// Dinon äter något
export async function at(o, d = .55) { inteTryck(o); o.userData.fri = 1; B.hero.gor('at'); eff('svisch'); const p = mun(), s = o.scale.x; await Promise.all([kasta(o, p, .7, d, 2), tw(d, t => { o.scale.setScalar(s * (1 - t * .72)); }, E.in)]); eff('at'); fx.smulor(p, 12, en(['#ffc83d', '#ff9d6e', '#ffffff'])); o.removeFromParent(); }

// ---------- Frågor ----------
// Handen visar vad man kan göra när ingen har tryckt på en stund. Sedan hörs frågan igen.
// vinkel(m) kan ge en lutning, så att handen kommer från sidan i stället för nerifrån.
export function hjalp(f, { t = 6, tal: nt = 2, vinkel } = {}) {
  let h = null, vr = 0, fr = M.t, up = 0; B.tips.add(f); const av = varje(() => { const q = M.t - Math.max(M.senast || 0, fr), m = q > t ? f() : null; if (m && !h) { h = bild('_hand', 1); h.userData.m.material = h.userData.m.material.clone(); h.userData.m.material.depthTest = false; h.userData.m.renderOrder = 60; scen.add(h); vr = vinkel?.(m) || 0; } if (!m && h) { h.removeFromParent(); h = null; } if (h) { const p = m.isObject3D ? m.getWorldPosition(V()) : m.clone(), d = kam.position.distanceTo(p); p.lerp(kam.position, .12); const l = .075 * d + Math.abs(Math.sin(M.t * 4)) * .3; h.position.copy(p).add(V(.12 * Math.cos(vr) + l * Math.sin(vr), .12 * Math.sin(vr) - l * Math.cos(vr), 0)); h.quaternion.copy(kam.quaternion); if (vr) h.rotateZ(vr); h.scale.setScalar(d * .095); } if (q > t + 5 && up < nt) { up++; fr = M.t; M.senast = M.t - t; igen(); } });
  const slut = () => { av(); h?.removeFromParent(); B.stad.delete(slut); B.tips.delete(f); }; return stada(slut);
}
// Väntar tills rätt sak är vald. Fel svar gör uppgiften lättare i stället för att ta slut.
// hela: nya tryck väntar tills felvisningen är klar (när dinon springer och gräver, eller kanonen skjuter).
export async function valj(l, ratt, { vidFel, r, rx, dy = 0, plocka = true, hela = false, hj = {} } = {}) {
  let fel = 0, las = false; const av = hjalp(() => l.find(x => ratt(x) && x.parent), hj);
  const x = await lova(res => { for (const k of l) tryckbar(k, async () => { if (las) return; if (ratt(k)) { las = true; res(k); return; } las = true; fel++; const f = vidFel ? (B.felet++, eff('fel'), vidFel(k)) : inteRatt(k); await vanta(.5); if (plocka && fel >= 2 && l.filter(q => q.parent).length > 2) bort(k); if (fel >= 2) M.senast = M.t - 20; if (hela) await f; las = false; await f; if (fel < 3 && !las) igen(); /* har ett nytt svar kommit under tiden är frågan redan gammal */ }, { r: r ?? (k.userData.h || 1) / 2, rx: rx ?? (k.userData.b || 1) / 2, dy }); });
  av(); for (const k of l) inteTryck(k); return x;
}
// Väntar på en serie tryck i rätt ordning, till exempel bokstäver i ett ord. nasta(i) ger de saker som är rätt just nu.
export async function iOrdning(l, antal, ok, vidRatt, { r, rx, vidFel, dy = 0 } = {}) {
  let i = 0, las = false; const av = hjalp(() => i < antal ? l.find(k => k.parent && !k.userData.klar && ok(k, i)) : null);
  await lova(res => { for (const k of l) tryckbar(k, async () => { if (las || k.userData.klar || i >= antal) return; if (ok(k, i)) { k.userData.klar = 1; const j = i++; inteTryck(k); await vidRatt(k, j); if (j === antal - 1) res(); } else { las = true; B.felet++; eff('fel'); if (vidFel) vidFel(k); else skaka(k); await vanta(.35); las = false; if (B.felet % 3 === 0) M.senast = M.t - 20; } }, { r: r ?? (k.userData.h || 1) / 2, rx: rx ?? (k.userData.b || 1) / 2, dy }); }); av(); for (const k of l) inteTryck(k);
}
// En runda i taget: ny grupp, prickar överst, ett mynt per klarad runda. B.nr är rundan man är på. Byggs spelet om (skärmen vrids) börjar det på B.fran.
export function nyGrupp() { for (const f of [...B.stad]) f(); B.stad.clear(); rensaTryck(); lyssna.ner = lyssna.flytt = lyssna.upp = null; B.sistF = null; if (B.g) { slang(B.g); } B.g = new T.Group(); scen.add(B.g); return B.g; }
export async function varv(l, f) { ui.prick(l.length, B.fran); for (let i = B.fran; i < l.length; i++) { B.nr = i; nyGrupp(); B.felet = 0; await f(l[i], i); if (B.felet) B.fel++; B.nr = i + 1; ui.prick(l.length, i + 1); tjana(1); await vanta(.35); const g = B.g; if (i < l.length - 1) { rensaTryck(); await tw(.25, t => { for (const o of g.children) if (!o.userData.stanna) o.scale.multiplyScalar(1 - t * .5); }); } } nyGrupp(); }

// ---------- Ord och tal att välja mellan ----------
export const vi = id => VARLDAR.findIndex(v => v.id === id);
// Orden i den här omgången: lätta ord först, längre ord för varje stjärna
export function ord(antal, max = 9) { const o = B.v.ord.filter(w => w.length <= max), n = B.n; const l = n === 1 ? o.slice(0, 5) : n === 2 ? o.slice(1, 7) : o.slice(3); const u = blanda(l).slice(0, antal); return n === 1 ? u.sort((a, b) => a.length - b.length) : u; }
// Andra ord att blanda bort med. Vid tredje stjärnan börjar de på samma bokstav när det går.
export function andra(w, antal, pool) { const i = vi(B.v.id), alla = pool || [...new Set([...B.v.ord, ...VARLDAR.slice(0, i).flatMap(v => v.ord)])], ok = alla.filter(x => x !== w && !(w === 'Ö' && x === 'PALM')), lik = x => (x[0] === w[0] ? 2 : 0) + (x.length === w.length ? 1 : 0); const l = B.n === 1 ? blanda(ok.filter(x => x[0] !== w[0])) : blanda(ok).sort((a, b) => lik(b) - lik(a)).slice(0, antal + 2); return blanda(l).slice(0, antal); }
export const med = (w, antal, pool) => blanda([w, ...andra(w, antal - 1, pool)]);
// Närliggande tal att välja mellan
export function talval(n, antal = 3, lo = 0, hi = 20) { const l = new Set([n]); let k = 1; while (l.size < antal && k < 30) { for (const x of blanda([n - k, n + k])) if (x >= lo && x <= hi && l.size < antal) l.add(x); k += Math.random() < .5 ? 1 : 0; } return blanda([...l]); }
export const talord = n => tal(n);
export const bildkort = l => l.map((w, i) => kort(w, B.farg[i % B.farg.length]));
export const ordkorten = (l, o) => l.map((w, i) => ordkort(w, B.farg[i % B.farg.length], o));
export const talkorten = (l, o) => l.map((n, i) => talkort(n, B.farg[i % B.farg.length], o));
// Uträkningen överst, till exempel 2 + 1 = ?
export function rakna(t, o = {}) { const g = ordUppe(t, { farg: [B.farg[0], '#ffffff', B.farg[2 % B.farg.length], '#ffffff', B.farg[4 % B.farg.length]], h: zon().oh * .85, ...o }); g.b.forEach((b, i) => { const c = t.replaceAll(' ', '')[i]; if (/[+\-=]/.test(c)) b.userData.k.material = b.userData.f.material; }); return g; }
export const skyltText = (t, h, c) => skrift(t, h, c);
export const vittblad = (o, s = 1.6, c = '#fff2b0') => { const g = glod(s, c, .55); o.add(g); return g; };
export { M, V, K, P, G, E, lova, vanta, tw, till, poppa, bort, hopp, skaka, kasta, scen, kam, varje, halvb, halvh, vridTill, tryckbar, inteTryck, rensaTryck, lyssna, skarmpunkt, bild, fx, rnd, en, blanda, kl, STIL };
