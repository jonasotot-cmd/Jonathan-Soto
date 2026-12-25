// Framstegen: sparas på enheten och på kontot, så att de följer med till andra enheter.
import { VARLDAR, BILD } from './data.js';
import { LJ } from './ljud.js';
import { SAKER_KOPA } from './garderob.js';

const tom = () => ({ v: 1, era: 0, figur: null, dino: '', stj: {}, klackt: {}, ord: {}, tjanat: 0, agda: {}, pa: {}, fest: 0, set: { t: 0, ljud: true, eff: true, gemener: false, oppet: false, egna: [] } });
const int = (x, a, z, f) => Number.isInteger(x) && x >= a && x <= z ? x : f, arr = x => Array.isArray(x) ? x : [];
export function stada(d) { // godtar bara det som ser rätt ut
  const b = tom(); if (!d || typeof d !== 'object') return b; b.era = +d.era || 0; if (d.figur && typeof d.figur === 'object') b.figur = Object.fromEntries(['hud', 'har', 'frisyr', 'troja'].map(k => [k, int(d.figur[k], 0, 5, 0)])); b.dino = typeof d.dino === 'string' ? d.dino.slice(0, 12) : '';
  for (const v of VARLDAR) { const l = arr(d.stj?.[v.id]); if (l.length) b.stj[v.id] = v.spel.map((_, i) => int(l[i], 0, 3, 0)); if (d.klackt?.[v.id]) b.klackt[v.id] = 1; } for (const w in d.ord || {}) if (BILD[w] && w[0] !== '_') { const n = int(d.ord[w], 1, 1e6, 0); if (n) b.ord[w] = n; }
  b.tjanat = int(d.tjanat, 0, 1e6, 0); for (const k in d.agda || {}) if (SAKER_KOPA[k] && d.agda[k]) b.agda[k] = 1; for (const k in d.pa || {}) if (b.agda[d.pa[k]] && SAKER_KOPA[d.pa[k]]?.plats === k) b.pa[k] = d.pa[k]; b.fest = int(d.fest, 0, 3000, 0);
  const s = d.set || {}; b.set = { t: +s.t || 0, ljud: s.ljud !== false, eff: s.eff !== false, gemener: s.gemener === true, oppet: s.oppet === true, egna: arr(s.egna).filter(x => typeof x === 'string').map(x => x.slice(0, 40)).slice(0, 12) }; return b;
}
export function ihop(a, b) { // två enheter: det bästa från båda vinner
  if (a.era !== b.era) return a.era > b.era ? a : b; const o = tom(); o.era = a.era; const ny = b.set.t > a.set.t ? b : a, gl = ny === a ? b : a; o.figur = ny.figur || gl.figur; o.dino = ny.dino || gl.dino; o.set = ny.set; o.agda = { ...a.agda, ...b.agda }; o.pa = ny.pa; o.tjanat = Math.max(a.tjanat, b.tjanat); o.fest = Math.max(a.fest, b.fest); o.klackt = { ...a.klackt, ...b.klackt };
  for (const v of VARLDAR) { const x = a.stj[v.id], y = b.stj[v.id]; if (x || y) o.stj[v.id] = v.spel.map((_, i) => Math.max(x?.[i] || 0, y?.[i] || 0)); } for (const w of new Set([...Object.keys(a.ord), ...Object.keys(b.ord)])) o.ord[w] = Math.max(a.ord[w] || 0, b.ord[w] || 0); return o;
}
export let P = tom(); let min = null, upptagen = false, igen = false; export const status = { text: 'Framstegen sparas på den här enheten.' }; let vidNytt = () => { };
const lokalt = () => { try { localStorage.setItem('dinovarld', JSON.stringify(P)); } catch { } };
try { const g = localStorage.getItem('dinovarld'); if (g) P = stada(JSON.parse(g)); else { const o = JSON.parse(localStorage.getItem('dinolas') || 'null'); if (o?.words) P.ord = stada({ ord: o.words }).ord; } } catch { }
export function byt(p) { P = stada(p); lokalt(); }
export function spara(nyInst = false) { if (nyInst) P.set.t = Date.now(); lokalt(); synka(); }
export const mynt = () => Math.max(0, P.tjanat - Object.keys(P.agda).reduce((a, k) => a + (SAKER_KOPA[k]?.pris || 0), 0));
export const stj = (id, i) => P.stj[id]?.[i] || 0, klar = id => !!P.klackt[id];
export const oppen = i => P.set.oppet || i === 0 || klar(VARLDAR[i - 1].id) || klar(VARLDAR[i].id) || (P.stj[VARLDAR[i].id] || []).some(x => x);
export function geStj(id, i, n) { const l = P.stj[id] ??= VARLDAR.find(v => v.id === id).spel.map(() => 0); const ny = n > l[i]; l[i] = Math.max(l[i], n); return ny; }
export function nollstall() { const set = P.set, fig = P.figur, dino = P.dino; P = tom(); P.era = Date.now(); P.set = { ...set, t: Date.now(), oppet: false }; P.figur = fig; P.dino = dino; /* dinons namn hör till figuren */ spara(); }
async function synka(skriv = true) {
  if (!min) return; if (upptagen) { igen = true; return; } upptagen = true;
  try { const doc = min.doc('varld'), s = await doc.get(); if (!s.metadata?.fromCache) { const g = s.exists ? stada(s.data()) : null; if (g) P = ihop(P, g); lokalt(); if (skriv || !g || JSON.stringify(g) !== JSON.stringify(P)) await doc.set(JSON.parse(JSON.stringify(P))); status.text = 'Framstegen sparas på ditt Claude-konto och följer med till andra enheter där du är inloggad.'; if (!skriv) vidNytt(); } }
  catch { status.text = 'Kunde inte spara på kontot just nu. Framstegen finns kvar på den här enheten.'; }
  upptagen = false; if (igen) { igen = false; return synka(); }
}
// De allra första inspelningarna gällde hela bokstaven
const BOKSTAV = { A: 'ɑː', B: 'b', D: 'd', E: 'eː', F: 'f', G: 'ɡ', H: 'h', I: 'iː', J: 'j', K: 'k', L: 'l', M: 'm', N: 'n', O: 'uː', P: 'p', R: 'r', S: 's', T: 't', U: 'ʉː', V: 'v', Å: 'oː', Ä: 'ɛː', Ö: 'øː' };
const ljudId = k => 'ljud-' + [...k].map(c => c.charCodeAt(0)).join('-');
export async function anslut(f) {
  vidNytt = f || vidNytt; try {
    const [db, user] = await Promise.all([window.claude?.use?.('db'), window.claude?.use?.('user')]), id = await user?.id(); if (!db || !id) return; min = db.collection('data/users/' + id);
    const alla = await min.get(), l = alla.docs.map(d => ({ id: d.id, ...d.data() })); for (const x of l) { const k = x.k || (/^ljud-/.test(x.id) && BOKSTAV[x.c]); if (k && (x.k || !LJ.egna[k]) && /^data:audio\/wav;base64,[\w+/=]+$/.test(x.a || '')) LJ.egna[k] = x.a; } // egna bokstavsljud, även från läsespelet
    const g = l.find(x => x.id === 'progress'); if (g?.words && !l.some(x => x.id === 'varld')) for (const w in g.words) if (BILD[w]) P.ord[w] = Math.max(P.ord[w] || 0, int(g.words[w], 1, 1e6, 0)); // lästa ord följer med från läsespelet
    await synka(false);
  } catch { }
}
export async function sparaLjud(k, a) { LJ.egna[k] = a; if (!min) return false; try { await min.doc(ljudId(k)).set({ k, a }); return true; } catch { return false; } }
export async function taBortLjud(k) { delete LJ.egna[k]; if (min) try { await min.doc(ljudId(k)).delete(); } catch { return false; } return true; }
