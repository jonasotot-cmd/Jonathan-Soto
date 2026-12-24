// Nya, finare former för hjälten. Skelettet är detsamma som i appen, så alla rörelser fungerar som förut.
const BRUN = '#96582c', LJUS = '#e0b07c', ROD = '#cf2438', CREME = '#fff3dc';
export const ring = (l, p, r, v, o) => { const cy = Math.cos(v), sy = Math.sin(v); for (let i = 0; i < 22; i++) { const a = i / 22 * Math.PI * 2, b = (i + 1) / 22 * Math.PI * 2, q = (t) => { const x = Math.cos(t) * r * .97, y = Math.sin(t) * r * .95, z = r * (.36 + .1 * Math.sin(t)); return [p[0] + x * cy + z * sy, p[1] + y, p[2] - x * sy + z * cy]; }, tj = t => r * (.15 + .07 * Math.max(0, Math.sin(t))); l.c(q(a), q(b), tj(a), tj(b), o); } };
export const HJALTE = {
  hero: { k: .13, mun: { y: 1.735, z: .95, b: .35, h: .19, tand: 'hugg', djup: .4 }, lera(l, B) {
    l.set({ c: BRUN, k: .2 }); l.e([0, .9, -.02], [.57, .56, .54], { ben: B.kropp }).e([0, 1.28, .06], [.43, .4, .4], { ben: B.hals }).e([0, 2.04, .2], [.65, .54, .55], { ben: B.huvud });
    l.e([0, 1.8, .66], [.47, .27, .36], { ben: B.huvud, k: .17 }).e([0, 1.605, .6], [.41, .165, .37], { ben: B.kak, k: .06 });
    l.par((s, n) => {
      const L = B['ben' + n], F = B['fot' + n], A = B['arm' + n];
      l.e([s * .43, 1.79, .42], [.2, .19, .22], { ben: B.huvud, k: .16 }).c([s * .13, 2.36, .63], [s * .4, 2.35, .5], .075, .065, { ben: B.huvud, k: .11 }).e([s * .14, 1.94, .93], [.085, .065, .08], { ben: B.huvud, k: .07 });
      l.e([s * .37, .74, 0], [.3, .35, .34], { ben: L, k: .12 }).c([s * .39, .58, 0], [s * .4, .26, .02], .23, .185, { ben: L, k: .08 }).e([s * .4, .135, .1], [.235, .145, .28], { ben: F, k: .08 });
      for (const x of [-.145, 0, .145]) { const z = .37 - Math.abs(x) * .42; l.c([s * .4 + x, .105, z - .1], [s * .4 + x * 1.08, .092, z + .03], .1, .083, { ben: F, k: .045 }).c([s * .4 + x * 1.1, .105, z + .07], [s * .4 + x * 1.16, .048, z + .2], .058, .012, { c: CREME, ben: F, k: .008, mj: .005 }); }
      l.c([s * .4, 1.22, .24], [s * .53, 1.03, .43], .13, .108, { ben: A, k: .08 }).c([s * .53, 1.03, .43], [s * .57, .95, .55], .108, .1, { ben: A, k: .05 });
      for (const [x, y, z] of [[-.075, -.035, .1], [.0, -.06, .115], [.075, -.035, .1]]) l.c([s * .575 + x * .7, .94 + y * .5, .57 + z * .3], [s * .585 + x, .93 + y, .57 + z], .052, .043, { ben: A, k: .03 }).c([s * .585 + x * 1.04, .925 + y, .575 + z], [s * .585 + x * 1.1, .875 + y, .64 + z], .032, .007, { c: CREME, ben: A, k: .006, mj: .004 });
      l.e([s * .27, 2.13, .6], [.3, .31, .2], { c: CREME, farg: 1, ty: 'hud', kant: .03 });
      l.kedja([[s * .33, 2.4, .1, .118], [s * .43, 2.62, .02, .085], [s * .49, 2.8, .03, .024]], { c: CREME, ben: B.huvud, k: .025, mj: .006, ty: 'horn' });
      l.e([s * .5, 1.79, .56], [.13, .105, .17], { c: '#e8806a', farg: 1, kant: .1, styrka: .75, ty: 'hud' });
      l.e([s * .135, 1.945, 1.005], [.036, .027, .05], { bort: 1, fyll: 1, c: '#3a1f12', k: .022 });
      ring(l, [s * .265, 2.13, .62], .225, s * .17, { c: '#c98a55', ben: B.huvud, k: .035, mj: .012, ty: 'lock' });
    });
    l.e([0, .9, .3], [.44, .5, .42], { c: LJUS, farg: 1 }).e([0, 1.32, .42], [.3, .36, .3], { c: LJUS, farg: 1 }).e([0, 1.52, .78], [.43, .13, .42], { c: LJUS, farg: 1 });
    l.kedja([[0, .82, -.36, .4], [0, .62, -.96, .28], [0, .54, -1.46, .17], [0, .7, -1.9, .075]], { benen: [B.svans1, B.svans2, B.svans3], k: .14 });
    // böjda taggar från pannan till svansspetsen
    const TG = [[2.5, .3, .8, .13, 'huvud'], [2.5, .02, .95, .155, 'huvud'], [2.3, -.22, 1, .165, 'huvud'], [1.98, -.33, 1, .165, 'huvud'], [1.62, -.3, .95, .16, 'hals'], [1.36, -.36, .95, .16, 'kropp'], [1.16, -.56, .9, .15, 'kropp'], [.98, -.8, .85, .14, 'svans1'], [.83, -1.05, .75, .12, 'svans2'], [.72, -1.3, .62, .1, 'svans2'], [.66, -1.54, .5, .08, 'svans3'], [.7, -1.74, .36, .058, 'svans3']];
    const rik = [[.96, -.25], [.9, -.42], [.62, -.78], [.42, -.9], [.4, -.92], [.55, -.83], [.75, -.66], [.8, -.6], [.84, -.54], [.88, -.47], [.92, -.4], [.92, -.4]];
    TG.forEach(([y, z, h, r, n], i) => { const [u, v] = rik[i], L = h * .3; l.kedja([[0, y - u * .03, z - v * .03, r], [0, y + u * L * .62, z + v * L * .62, r * .62], [0, y + u * L * 1.2 - .02, z + v * L * 1.2 - .1 * h, r * .12]], { c: ROD, ben: B[n], k: .03, mj: .006, ty: 'tagg' }); });
  } },
};

// ---------- Barnet: hud, tröja, byxor, skor och ögonbryn är egna delar på samma skelett ----------
const V_ = '#ffffff', S = Math.sin, C = Math.cos, PI = Math.PI;
export const BARNBEN = [['kropp', '', [0, .52, 0]], ['huvud', 'kropp', [0, 1.02, 0]], ['kak', 'huvud', [0, 1.24, .1]], ['armV', 'kropp', [-.235, .87, 0]], ['armH', 'kropp', [.235, .87, 0]], ['benV', '', [-.115, .36, 0]], ['benH', '', [.115, .36, 0]]];
export const BARNOGA = { p: [.158, 1.378, .258], r: .124, v: .2 };
const BD = {
  hud: { ben: BARNBEN, k: .1, cell: .016, led: .05, mun: { y: 1.176, z: .35, b: .13, h: .1, djup: .13, bage: 1.9, lapp: .018, hk: .82 }, ogon: [{ p: [-.158, 1.378, .258], r: .124 }, { p: [.158, 1.378, .258], r: .124 }], lera(l, B) {
    l.set({ c: V_, ty: 'mansk', ben: B.huvud }); l.e([0, 1.42, -.02], [.4, .365, .375]).e([0, 1.27, .05], [.335, .24, .305], { k: .17 }).e([0, 1.125, .17], [.16, .09, .14], { k: .12, ben: B.kak });
    l.par(s => { l.e([s * .2, 1.225, .2], [.135, .115, .13], { k: .12 }); l.e([s * .405, 1.315, -.03], [.05, .1, .072], { k: .025, rot: [.1, s * -.35, s * -.1] }).e([s * .45, 1.32, -.005], [.035, .062, .045], { bort: 1, k: .02 }).c([s * .418, 1.375, .03], [s * .425, 1.29, .035], .017, .015, { k: .012 }); });
    l.e([0, 1.302, .372], [.05, .044, .052], { k: .05 }).par(s => l.e([s * .034, 1.288, .372], [.026, .021, .028], { k: .025 }));
    l.par(s => { const p = [s * .158, 1.378, .258], r = .124, v = s * .2; ring(l, p, r, v, { c: V_, ben: B.huvud, k: .018, mj: .004, ty: 'mansk' });
      // smala fransar längs övre ögonlocket, målade på huden
      const cy = C(v), sy = S(v), q = t => { const x = C(t) * r * .82, y = S(t) * r * .8, z = r * .66; return [p[0] + x * cy + z * sy, p[1] + y, p[2] - x * sy + z * cy]; }, t0 = s > 0 ? .12 : PI - .12, t1 = s > 0 ? 2.45 : PI - 2.45; for (let i = 0; i < 14; i++) { const f = t => t0 + (t1 - t0) * t, a = i / 14, b = (i + 1) / 14, w = t => .0135 * (1 - .6 * t ** 1.5); l.c(q(f(a)), q(f(b)), w(a), w(b), { c: '#2b1710', farg: 1, kant: .004, ty: 'frans' }); } });
    l.c([0, 1.12, -.03], [0, .9, -.015], .118, .125, { ben: B.huvud, k: .07, led: .09 });
    l.par((s, n) => { const A = B['arm' + n]; l.c([s * .252, .7, .015], [s * .256, .58, .035], .05, .046, { ben: A, k: .02 }).e([s * .258, .537, .045], [.044, .058, .052], { ben: A, k: .03 });
      for (let i = 0; i < 4; i++) { const z = .078 - i * .023, L = [.05, .058, .055, .042][i]; l.c([s * .262, .5, z], [s * .256, .5 - L * .6, z + .006], .0165, .016, { ben: A, k: .008 }).c([s * .256, .5 - L * .6, z + .006], [s * .243, .5 - L * 1.05, z + .012], .016, .0135, { ben: A, k: .006 }); }
      l.c([s * .243, .545, .085], [s * .225, .505, .108], .019, .0165, { ben: A, k: .016 }).c([s * .225, .505, .108], [s * .216, .478, .112], .0165, .014, { ben: A, k: .006 }); });
  } },
  troja: { ben: BARNBEN, k: .06, cell: .02, led: .075, lera(l, B) {
    l.set({ c: V_, ty: 'stick', ben: B.kropp }); l.e([0, .77, 0], [.248, .24, .198]).e([0, .62, 0], [.24, .13, .196], { k: .09 }).e([0, .92, -.01], [.185, .1, .14], { k: .08 });
    l.par((s, n) => { const A = B['arm' + n]; l.c([s * .2, .885, 0], [s * .245, .735, .005], .094, .083, { ben: A, k: .045 }).c([s * .245, .735, .005], [s * .254, .635, .025], .083, .073, { ben: A, k: .03 }).b([s * .2565, .49, .036], [.1, .085, .1], .004, { bort: 1, k: .004, ben: A }).t([s * .2565, .588, .034], .058, .021, { ben: A, k: .006, ty: 'ribb', mj: .003, sen: 1 }).t([s * .2568, .564, .037], .056, .018, { ben: A, k: .006, ty: 'ribb', mj: .003, sen: 1 }); });
    l.t([0, .975, -.012], .118, .042, { k: .012, ty: 'ribb', mj: .003 }).t([0, .545, 0], .205, .04, { k: .02, ty: 'ribb', mj: .003 });
    // öppet i halsen, vid händerna och nertill
    l.c([0, 1.2, -.01], [0, .9, -.012], .108, .1, { bort: 1, k: .012 }).e([0, .44, 0], [.205, .1, .16], { bort: 1, k: .012 }).par(s => l.c([s * .2575, .56, .04], [s * .255, .63, .028], .054, .05, { bort: 1, k: .006 }));
    // små taggar av filt på ryggen, som på en dinosaurie
    for (const [y, z, r] of [[.93, -.135, .05], [.82, -.175, .058], [.7, -.18, .055], [.6, -.17, .045]]) l.kedja([[0, y - .012, z + .03, r * .95], [0, y + .012, z - .045, r * .62], [0, y + .04, z - .125, r * .13]], { c: '#fffffe', ty: 'filt', k: .008, mj: .002 });
  } },
  byxor: { ben: BARNBEN, k: .06, cell: .02, led: .07, lera(l, B) {
    l.set({ c: '#3a5f96', ty: 'denim', ben: B.kropp }); l.e([0, .49, 0], [.212, .13, .172]);
    l.par((s, n) => { const L = B['ben' + n]; l.c([s * .108, .45, 0], [s * .12, .25, .012], .12, .1, { ben: L, k: .05 }).c([s * .12, .25, .012], [s * .122, .125, .012], .1, .096, { ben: L, k: .03 }).b([s * .122, .02, .014], [.125, .082, .125], .004, { ben: L, bort: 1, k: .004 }).c([s * .122, .02, .014], [s * .122, .1, .014], .07, .074, { ben: L, bort: 1, k: .008 }).t([s * .122, .104, .014], .083, .017, { ben: L, k: .006, c: '#7f9fca', mj: .003, sen: 1 }).t([s * .122, .124, .014], .086, .016, { ben: L, k: .006, c: '#7f9fca', mj: .003, sen: 1 }); });
  } },
  skor: { ben: BARNBEN, k: .04, cell: .015, led: .05, lera(l, B) {
    l.set({ c: '#e8432f', ty: 'duk' }); l.par((s, n) => { const L = B['ben' + n], x = s * .122; l.set({ ben: L }); l.e([x, .062, .055], [.082, .062, .145]).e([x, .09, -.02], [.074, .062, .075], { k: .04 }).c([x, .115, .0], [x, .17, .005], .062, .058, { k: .03, c: '#f4f2ea', ty: 'strumpa', mj: .003 }).e([x, .052, .15], [.076, .044, .062], { c: '#f7f5ee', k: .012, mj: .003, ty: 'gummi' }).e([x, .018, .075], [.093, .034, .14], { c: '#f7f5ee', k: .006, mj: .003, ty: 'gummi' }).e([x, .018, -.02], [.082, .034, .09], { c: '#f7f5ee', k: .03, mj: .003, ty: 'gummi' }).b([x, -.05, .05], [.2, .05, .3], .002, { bort: 1, k: .004 }).b([x, .024, .05], [.2, .0035, .3], .001, { c: '#e8432f', farg: 1, kant: .002, krav: 0 });
      for (let i = 0; i < 4; i++) { const z = .118 - i * .026, y = .108 + i * .0125; l.kedja([[x - s * .036, y - .016, z, .0075], [x, y + .004, z + .002, .0085], [x + s * .036, y - .016, z, .0075]], { c: '#fffdf6', k: .004, mj: .002, ty: 'snore' }); }
      l.kedja([[x, .152, .042, .0085], [x - s * .03, .163, .05, .008], [x - s * .046, .145, .06, .007], [x - s * .01, .15, .046, .0065]], { c: '#fffdf6', k: .004, mj: .002, ty: 'snore' }).kedja([[x, .152, .042, .0085], [x + s * .03, .163, .05, .008], [x + s * .046, .145, .06, .007], [x + s * .01, .15, .046, .0065]], { c: '#fffdf6', k: .004, mj: .002, ty: 'snore' }).e([x, .153, .044], [.012, .01, .01], { c: '#fffdf6', k: .004, mj: .002, ty: 'snore' }); });
  } },
  bryn: { ben: BARNBEN, k: .01, cell: .012, led: .05, lera(l, B) { l.set({ c: V_, ty: 'har', ben: B.huvud }); l.par(s => { for (let i = 0; i < 3; i++) l.kedja([[s * (.078 + i * .01), 1.536 + i * .004, .352, .008], [s * (.13 + i * .008), 1.558 + i * .003, .336, .0118], [s * (.19 + i * .009), 1.557 + i * .003, .303, .0108], [s * (.245 + i * .01), 1.53 + i * .002, .257, .005]], { k: .007 }); }); } },
};
// Hår: tovor som växer ut från virveln på hjässan och följer huvudet
const HC = [0, 1.4, -.025], HR = [.412, .378, .392], nrm = v => { const l = Math.hypot(...v); return v.map(x => x / l); }, W = nrm([0, .93, -.36]), Fr = nrm([0, .36, .93]);
const pa = (th, ph, off = 0) => { const d = [S(th) * S(ph), C(th) * W[1] + S(th) * C(ph) * Fr[1], C(th) * W[2] + S(th) * C(ph) * Fr[2]], k = 1 / Math.hypot(d[0] / HR[0], d[1] / HR[1], d[2] / HR[2]) + off; return HC.map((c, i) => c + d[i] * k); };
let fro = 7; const slump = () => { fro = (fro * 16807) % 2147483647; return fro / 2147483647; }, rn = (a, b) => a + (b - a) * slump();
const lin = (a, b, t) => a + (b - a) * t, kant = (ph, f, s, b) => { const a = Math.abs(ph); return a < 1.5 ? lin(f, s, Math.min(1, (a / 1.5) ** 1.6)) : lin(s, b, Math.min(1, (a - 1.5) / 1.2)); };
function tova(l, th0, th1, ph0, ph1, r, { off0 = -.03, off1 = .012, lyft = 0, n = 6, ner = 0, k = .01, sen = 0, spets = 2.3, svaj = 0 } = {}) { const p = []; for (let i = 0; i <= n; i++) { const t = i / n, q = pa(lin(th0, th1, t), lin(ph0, ph1, t ** 1.15) + svaj * S(PI * t), lin(off0, off1, t) + lyft * t ** 3); q[1] -= ner * t * t; p.push([...q, Math.max(.007, r * (.82 + .18 * Math.min(1, t * 4)) * (1 - .93 * t ** spets))]); } l.kedja(p, { k, sen }); }
const mossa = (l, off = .0) => { l.e([HC[0], HC[1] + .012, HC[2] - .004], [HR[0] + off, HR[1] + off, HR[2] + off]); };
const ansikte = (l, y = 1.34, rx = .415, ry = .41) => l.e([0, y, .36], [rx, ry, .34], { bort: 1, k: .04 }).b([0, .78, .1], [.8, .3, .8], .02, { bort: 1, k: .03 });
const varv = (l, n, th0, th1, r, vrid, o = {}, q = .1, bara = () => true) => { for (let i = 0; i < n; i++) { const ph = -PI + (i + .5) / n * 2 * PI + rn(-q, q); if (bara(ph)) tova(l, th0 + rn(-.05, .05), typeof th1 === 'function' ? th1(ph) + rn(-.05, .05) : th1 + rn(-.06, .06), ph, ph + vrid + rn(-.06, .06), r * rn(.92, 1.08), o); } };
const polis = (l, y = 1.33) => l.par(s => l.kedja([[s * .372, 1.53, .085, .05], [s * .392, 1.44, .092, .04], [s * .388, 1.375, .1, .026], [s * .38, y, .108, .008]], { k: .01, sen: 1 }));
export const HARSTIL = {
  kort: l => { fro = 11; mossa(l, .004); ansikte(l); varv(l, 17, 1.05, ph => kant(ph, 1.3, 1.5, 2.0), .062, .22, { off1: .008 }, .08, ph => Math.abs(ph) > .9); varv(l, 14, .55, ph => kant(ph, 1.1, 1.3, 1.55), .074, .34, { off1: .02 }, .12, ph => Math.abs(ph) > .7); varv(l, 10, .02, .85, .084, .6, { off0: -.02, off1: .03 }, .2); for (let i = 0; i < 8; i++) { const ph = -.98 + i * .275; tova(l, .42 + .04 * (i % 2), 1.41 - .12 * Math.abs(ph) + rn(-.06, .06), ph * .75 - .5, ph, rn(.076, .086), { off0: -.01, off1: .03, lyft: .02, sen: 1, svaj: -.08, spets: 2.6, n: 7 }); } polis(l); },
  lugg: l => { fro = 23; mossa(l, .01); ansikte(l, 1.28, .385, .4); varv(l, 18, .95, ph => kant(ph, 1.4, 1.74, 2.08), .074, .04, { off0: -.02, off1: .02, spets: 4 }, .05, ph => Math.abs(ph) > .95); varv(l, 13, .05, 1.1, .086, .1, { off0: -.02, off1: .015, spets: 4 }, .08); for (let i = 0; i < 9; i++) { const ph = -.96 + i * .24; tova(l, .55, 1.4 - Math.abs(ph) * .07 + rn(-.02, .02), ph * .9 - .06, ph, rn(.062, .07), { off0: -.005, off1: .04, sen: 1, spets: 5 }); } polis(l, 1.27); },
  kalufs: l => { fro = 5; mossa(l, .004); ansikte(l); varv(l, 16, 1.05, ph => kant(ph, 1.2, 1.5, 2.0), .06, .15, { off1: .03, lyft: .015 }, .1, ph => Math.abs(ph) > .9); varv(l, 13, .6, ph => Math.abs(ph) < 1.2 ? 1.02 : 1.25, .074, .12, { off0: -.02, off1: .06, lyft: .07 }, .14, ph => Math.abs(ph) > .8); varv(l, 9, .1, .62, .084, .3, { off0: -.03, off1: .1, lyft: .12 }, .2); for (let i = 0; i < 7; i++) { const ph = -.86 + i * .285; tova(l, .72, .98 + rn(-.05, .05), ph * .8 - .1, ph + .12, rn(.076, .088), { off0: -.03, off1: .13, lyft: rn(.1, .17), sen: 1, spets: 2.6 }); } polis(l); },
  rakat: l => { l.e([0, 1.415, -.024], [.408, .375, .384], { ty: 'stubb' }); l.e([0, 1.215, .37], [.43, .37, .345], { bort: 1, k: .02 }).b([0, .83, .1], [.8, .34, .8], .02, { bort: 1, k: .03 }).par(s => l.e([s * .43, 1.29, .0], [.07, .125, .1], { bort: 1, k: .02 })); },
  langt: l => { fro = 31; mossa(l, .012); ansikte(l, 1.27, .37, .4); for (let i = 0; i < 17; i++) { const ph = 1.2 + i / 16 * (2 * PI - 2.4), q = rn(.95, 1.05), y1 = .92 + rn(0, .06), p = []; for (let j = 0; j <= 7; j++) { const t = j / 7, s = pa(.7 + Math.min(1, t * 1.75) * 1.0, ph + .05 * S(t * 7 + i), -.012 + .03 * t); if (t > .55) { const w = (t - .55) / .45; s[1] = lin(s[1], y1, w); s[0] *= 1 + .06 * S(w * PI); s[2] *= 1 + .05 * S(w * PI); } p.push([...s, Math.max(.007, .076 * q * (1 - .9 * t ** 4))]); } l.kedja(p, { k: .012 }); } varv(l, 13, .05, 1.15, .086, .1, { off0: -.02, off1: .016, spets: 4 }, .08); for (let i = 0; i < 8; i++) { const ph = -.88 + i * .25; tova(l, .45, 1.36 - Math.abs(ph - .1) * .06, ph * .8 - .3, ph, rn(.062, .07), { off0: -.005, off1: .04, sen: 1, spets: 3.4, svaj: -.05 }); } for (const s of [-1, 1]) for (const [a, b] of [[1.0, 1.05], [1.12, .98]]) { const p = []; for (let j = 0; j <= 7; j++) { const t = j / 7, q = pa(.75 + Math.min(1, t * 1.7) * .95, s * a, .02); if (t > .55) { const w = (t - .55) / .45; q[1] = lin(q[1], b, w); q[0] *= 1 + .04 * w; } p.push([...q, Math.max(.007, .058 * (1 - .9 * t ** 4))]); } l.kedja(p, { k: .012, sen: 1 }); } },
  lockigt: l => { fro = 41; mossa(l, .01); ansikte(l, 1.26, .395, .37); const N = 74; for (let i = 0; i < N; i++) { const u = (i + .5) / N, th = Math.acos(1 - u * 1.72), ph = ((i * 2.39996 + PI) % (2 * PI)) - PI, g = kant(ph, 1.2, 1.42, 1.98); if (th > g) continue; const r = rn(.066, .084), p = pa(th, ph, .022 + rn(-.008, .016)); l.e(p, r, { k: .008, ty: 'krull' }); } for (let i = 0; i < 8; i++) { const ph = -.95 + i * .27; l.e(pa(1.2 - .05 * Math.abs(ph) + rn(-.05, .05), ph, .045), rn(.058, .072), { k: .008, ty: 'krull', sen: 1 }); } },
};
for (const id in HARSTIL) BD['har-' + id] = { k: .012, cell: .02, lera(l) { l.set({ c: V_, ty: 'har' }); HARSTIL[id](l); } };
export const DELAR = Object.fromEntries(Object.entries(BD).map(([k, d]) => ['barn-' + k, d]));
