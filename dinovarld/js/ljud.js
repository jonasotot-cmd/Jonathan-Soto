// Rösten och alla ljudeffekter. Rösten är inspelade klipp. Effekterna görs direkt i webbläsaren.
import { M, rnd, en, medan } from './motor.js';
import { IPA } from './data.js';

export const LJ = { sp: {}, ph: {}, egna: {}, pa: true, effekter: true, test: false, logg: [], saknas: new Set(), vidPrat: null };
Object.assign(LJ.sp, window.JAG?.sp || {});
let ac = null, ut = null, tyst = null, brusb = null, nu = null, ko = 0; const buf = new Map();
// Webbläsaren tillåter ljud först efter ett tryck. På iPad räknas trycket när fingret lyfts, så det här anropas både när det sätts ner och lyfts.
// Den tysta filen gör att äldre iPad spelar även när ljudet är avstängt med knappen på sidan.
export function lasUpp() {
  try {
    if (!ac) { if (navigator.audioSession) navigator.audioSession.type = 'playback'; ac = new (window.AudioContext || window.webkitAudioContext)(); ut = ac.createDynamicsCompressor(); ut.threshold.value = -14; ut.connect(ac.destination); brusb = ac.createBuffer(1, ac.sampleRate, ac.sampleRate); const d = brusb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
    if (ac.state !== 'running') ac.resume()?.catch?.(() => { });
    if (!tyst) { tyst = new Audio('data:audio/wav;base64,UklGRloBAABXQVZFZm10IBAAAAABAAEAQB8AAIA+AAACABAAZGF0YTYB' + 'A'.repeat(416)); tyst.play().catch(() => { tyst = null; }); }
  } catch { }
}
export const norm = t => t.toLowerCase().replace(/[^a-zåäö ]/g, ' ').replace(/\s+/g, ' ').trim();
const sover = s => new Promise(r => setTimeout(r, s * 1000));
export function tystna() { ko++; try { nu?.stop(); } catch { } nu = null; if ('speechSynthesis' in window) speechSynthesis.cancel(); }
const rost = () => 'speechSynthesis' in window && speechSynthesis.getVoices().find(v => /^sv/i.test(v.lang));
export const harRost = () => !!rost();
async function avkoda(id, src) { if (buf.has(id)) return buf.get(id); const b = src.includes(',') ? src.split(',')[1] : src, x = Uint8Array.from(atob(b), c => c.charCodeAt(0)), a = await new Promise((r, e) => { setTimeout(e, 4000); const p = ac.decodeAudioData(x.buffer, r, e); p?.catch?.(e); }); if (buf.size > 120) buf.delete(buf.keys().next().value); buf.set(id, a); return a; }
async function klipp(id, src, me, v = 1) { try { const a = await avkoda(id, src); if (me !== ko) return; await new Promise(r => { const s = ac.createBufferSource(), g = ac.createGain(); g.gain.value = v; s.buffer = a; s.connect(g).connect(ut); s.onended = r; nu = s; s.start(); LJ.vidPrat?.(a.duration); setTimeout(r, a.duration * 1000 + 400); }); } catch { } }
const enhet = t => new Promise(r => { const v = rost(); if (!v) return r(); const u = new SpeechSynthesisUtterance(t); u.lang = 'sv-SE'; u.rate = .85; u.voice = v; u.onend = u.onerror = () => r(); LJ.vidPrat?.(1.2); setTimeout(r, 7000); speechSynthesis.speak(u); });
// Dela texten i längsta kända klipp. En text med okända ord läses hel av enhetens röst.
export function dela(t) { const w = [...t.toLowerCase().matchAll(/([a-zåäö]+)([^a-zåäö]*)/g)], o = []; for (let i = 0, j, k; i < w.length; i = j) { for (j = w.length; j > i; j--) if (LJ.sp[k = w.slice(i, j).map(x => x[1]).join(' ')]) break; if (j === i) { LJ.saknas.add(t); return [{ t, gap: .15 }]; } o.push({ k, gap: /[.,!?]/.test(w[j - 1][2]) ? .22 : .05 }); } return o; }
// Säger en eller flera texter i följd. Ny text avbryter den gamla. Svaret är sant om allt hann sägas, falskt om något annat tog över:
// den som säger något i flera steg ska sluta då, annars pratar rösten i mun på sig själv.
export const saga = (...l) => medan(las(l));
async function las(l) {
  tystna(); const me = ko; l = l.flat(2).filter(Boolean); if (LJ.test) { for (const t of l) { LJ.logg.push(t); dela(t); } return true; } if (!LJ.pa) { await sover(.35 * l.length); return me === ko; } if (!ac) return false;
  for (const t of l) for (const x of dela(t)) { if (me !== ko) return false; await (x.k ? klipp('s' + x.k, LJ.sp[x.k], me) : enhet(x.t)); if (me !== ko) return false; await sover(x.gap); if (me !== ko) return false; }
  return true;
}
// Språkljudet för en bokstav i ett ord. Egna inspelningar går före.
export const ljudFor = (ord, i) => { const p = IPA[ord]; if (!p) return ''; const k = p[i] === '-' ? p[i - 1] : p[i]; return k; };
export const fonem = k => medan(lasLjud(k));
async function lasLjud(k) { tystna(); const me = ko; if (LJ.test) { LJ.logg.push('/' + k + '/'); if (!LJ.ph[k] && !LJ.egna[k]) LJ.saknas.add('/' + k + '/'); return true; } if (!LJ.pa || !ac) { await sover(.3); return me === ko; } const s = LJ.egna[k] || LJ.ph[k]; if (s) await klipp((LJ.egna[k] ? 'e' : 'p') + k + (LJ.egna[k]?.length || ''), s, me); return me === ko; }

// ---------- Effekter ----------
const ton = (f, t = 0, d = .2, { typ = 'sine', v = .16, till = f, a = .006 } = {}) => { const s = ac.createOscillator(), g = ac.createGain(), T = ac.currentTime + t; s.type = typ; s.frequency.setValueAtTime(f, T); s.frequency.exponentialRampToValueAtTime(Math.max(till, 1), T + d); g.gain.setValueAtTime(.0001, T); g.gain.linearRampToValueAtTime(v, T + a); g.gain.exponentialRampToValueAtTime(.0001, T + d); s.connect(g).connect(ut); s.start(T); s.stop(T + d + .02); };
const brus = (t = 0, d = .2, { f = 1200, till = f, q = 1, v = .2, typ = 'bandpass', a = .01 } = {}) => { const s = ac.createBufferSource(), b = ac.createBiquadFilter(), g = ac.createGain(), T = ac.currentTime + t; s.buffer = brusb; s.loop = true; b.type = typ; b.Q.value = q; b.frequency.setValueAtTime(f, T); b.frequency.exponentialRampToValueAtTime(Math.max(till, 20), T + d); g.gain.setValueAtTime(.0001, T); g.gain.linearRampToValueAtTime(v, T + a); g.gain.exponentialRampToValueAtTime(.0001, T + d); s.connect(b).connect(g).connect(ut); s.start(T); s.stop(T + d + .02); };
const melodi = (l, d = .13, o = {}) => l.forEach((f, i) => f && ton(f, i * d, d * 2.2, { typ: 'triangle', v: .14, ...o }));
const C = 523.25, not = n => C * 2 ** (n / 12);
const EFF = {
  klick: () => ton(620, 0, .08, { v: .12, till: 820 }), pop: () => { ton(420, 0, .1, { v: .2, till: 980 }); brus(0, .05, { f: 3000, v: .06 }); }, plopp: () => ton(300, 0, .16, { v: .22, till: 90 }), ding: () => { ton(not(12), 0, .5, { v: .12 }); ton(not(19), .02, .45, { v: .06 }); },
  ratt: () => { melodi([not(0), not(4), not(7), not(12)], .08); brus(.24, .3, { f: 7000, v: .03 }); }, fel: () => { ton(240, 0, .2, { typ: 'triangle', v: .14, till: 170 }); ton(190, .15, .24, { typ: 'triangle', v: .12, till: 130 }); }, svisch: () => brus(0, .3, { f: 500, till: 3600, v: .1, q: .8 }), hopp: () => ton(260, 0, .22, { v: .14, till: 620 }), landa: () => { ton(130, 0, .14, { v: .24, till: 55 }); brus(0, .1, { f: 400, v: .1 }); },
  steg: () => { ton(110, 0, .07, { v: .08, till: 60 }); brus(0, .05, { f: 700, v: .03 }); }, studs: () => ton(180, 0, .22, { typ: 'triangle', v: .16, till: 420 }), plask: () => { brus(0, .45, { f: 1600, till: 500, v: .2, q: .6 }); ton(500, .02, .14, { v: .06, till: 1100 }); }, vral: () => { for (let i = 0; i < 3; i++) ton(120 + i * 37, 0, .9, { typ: 'sawtooth', v: .09, till: 62 + i * 9, a: .06 }); brus(0, .9, { f: 500, till: 180, v: .22, q: .7, a: .08 }); }, at: () => { for (let i = 0; i < 4; i++) brus(i * .17, .09, { f: 1500 - i * 120, v: .2, q: 1.6 }); }, rap: () => { for (let i = 0; i < 9; i++) ton(105 - i * 4 + rnd(-8, 8), i * .06, .09, { typ: 'sawtooth', v: .15, till: 70 }); brus(0, .55, { f: 260, v: .13, q: 1.4 }); },
  mynt: () => { ton(988, 0, .08, { typ: 'square', v: .05 }); ton(1319, .08, .34, { typ: 'square', v: .05 }); }, trumma: () => { ton(170, 0, .22, { v: .42, till: 70 }); brus(0, .08, { f: 900, v: .12 }); }, tuta: () => { for (const f of [311, 370, 466]) ton(f, 0, .7, { typ: 'sawtooth', v: .045, a: .04 }); }, magi: () => { for (let i = 0; i < 12; i++) ton(not([0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24, 28][i]), i * .05, .3, { v: .06 }); }, blink: () => ton(not(en([12, 14, 16, 19, 21])), 0, .3, { v: .07 }), knack: () => { for (let i = 0; i < 3; i++) brus(i * .07, .05, { f: 2400 - i * 300, v: .28, q: 2 }); },
  fanfar: () => { melodi([not(0), not(0), not(0), not(4), 0, not(0), not(4), not(7)], .13, { typ: 'triangle', v: .16 }); [0, 4, 7, 12].forEach(n => ton(not(n), 1.05, .9, { typ: 'triangle', v: .09 })); brus(1.05, .8, { f: 6500, v: .04 }); }, tick: () => ton(1500, 0, .04, { v: .06 }), raket: () => { brus(0, 2.6, { f: 160, till: 1500, v: .34, q: .5, a: .5 }); ton(70, 0, 2.6, { typ: 'sawtooth', v: .08, till: 240, a: .4 }); }, small: () => { ton(120, 0, .3, { v: .4, till: 40 }); brus(0, .4, { f: 900, till: 200, v: .3, q: .5 }); }, vind: () => brus(0, 1, { f: 400, till: 900, v: .05, q: .8, a: .3 }), snurr: () => { for (let i = 0; i < 6; i++) ton(300 + i * 90, i * .05, .07, { v: .08, till: 420 + i * 90 }); }, fnitter: () => { for (let i = 0; i < 5; i++) ton(620 + (i % 2) * 130, i * .08, .07, { typ: 'triangle', v: .09, till: 740 }); }, surr: () => { for (let i = 0; i < 5; i++) ton(210 + (i % 2) * 24, i * .12, .13, { typ: 'sawtooth', v: .05 }); }, gnissel: () => ton(900, 0, .2, { typ: 'triangle', v: .06, till: 1500 }), hjarta: () => { ton(not(7), 0, .18, { v: .1 }); ton(not(12), .12, .3, { v: .1 }); },
};
export const eff = (n, d = 0) => { if (!ac || !LJ.effekter || LJ.test) return; try { d ? setTimeout(() => EFF[n]?.(), d * 1000) : EFF[n]?.(); } catch { } };
M.small = () => eff('small');

// ---------- Spela in egna språkljud ----------
// Klipps, jämnas till och blir WAV så att de går att spela på alla enheter.
export async function spelaIn(vid) {
  let st; try {
    st = await navigator.mediaDevices.getUserMedia({ audio: true }); tystna(); vid?.(); const mr = new MediaRecorder(st), d = []; mr.ondataavailable = e => d.push(e.data); const f = new Promise(r => mr.onstop = r); mr.start(); setTimeout(() => mr.stop(), 2000); await f; lasUpp();
    const raw = await ac.decodeAudioData(await new Blob(d, { type: mr.mimeType }).arrayBuffer()), R = 16000, off = new OfflineAudioContext(1, Math.ceil(raw.duration * R), R), s = off.createBufferSource(); s.buffer = raw; s.connect(off.destination); s.start(); const x = (await off.startRendering()).getChannelData(0); let t = 0; for (const v of x) t = Math.max(t, Math.abs(v)); if (t < .01) return 'tyst';
    let a = 0, b = x.length - 1; while (Math.abs(x[a]) < t * .12) a++; while (Math.abs(x[b]) < t * .08) b--; a = Math.max(0, a - 800); b = Math.min(x.length, b + 1600); const n = b - a, u = new Uint8Array(44 + n * 2), v = new DataView(u.buffer), w = (o, t) => [...t].forEach((k, i) => u[o + i] = k.charCodeAt(0));
    w(0, 'RIFF'); v.setUint32(4, 36 + n * 2, true); w(8, 'WAVEfmt '); v.setUint32(16, 16, true); v.setUint16(20, 1, true); v.setUint16(22, 1, true); v.setUint32(24, R, true); v.setUint32(28, R * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true); w(36, 'data'); v.setUint32(40, n * 2, true); for (let i = 0; i < n; i++) v.setInt16(44 + i * 2, x[a + i] / t * 28000, true);
    let q = ''; for (let i = 0; i < u.length; i += 8192) q += String.fromCharCode(...u.subarray(i, i + 8192)); return 'data:audio/wav;base64,' + btoa(q);
  } catch { return ''; } finally { st?.getTracks().forEach(t => t.stop()); }
}
