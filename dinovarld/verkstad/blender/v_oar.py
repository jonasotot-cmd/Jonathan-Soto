# Kartans tolv små öar: en klump berg som svävar, med ett lock av världens egen mark och det mest typiska ovanpå. Ritas med genomskinlig bakgrund.
import importlib, numpy as np, math, bpy
from bib import *; import bib; from saker import *
KAM = {}
SOL = (-6.4, 9.2, 7.4)
FOTO = dict(ex=1.0, dis=None, glod=0., matt=1.1, kontrast=.22, varme=(1.02, 1., .97))
VID = ['ang', 'hav', 'vulkan', 'is', 'bond', 'godis', 'stad', 'djungel', 'spok', 'grotta', 'rymd', 'slott']
_a = math.radians(37); _c = np.array([0., .55, 0.]); _k = dict(p=tuple(_c + 19.9 * np.array([0, math.sin(_a), math.cos(_a)])), m=tuple(_c), hx=.222, hy=.226)
VY = {f'{v}-l': _k for v in VID}; VY.update({f'moln{i}-l': dict(p=tuple(19.9 * np.array([0, math.sin(_a), math.cos(_a)])), m=(0, 0, 0), hx=.26, hy=.17) for i in range(3)})
# Lockets färg, bergets två färger, hur långt locket hänger ner och hur ojämnt
LOCK = dict(ang=('#3f6f24', '#669a38', '#7a5a42', '#a8845e'), hav=('#ecd6a0', '#f8e8c0', '#a5825a', '#d3b184'), vulkan=('#6a4a5e', '#8f6c7e', '#3c2c3a', '#6a5262'), bond=('#6a8a30', '#97b048', '#7a5a42', '#a8845e'), godis=('#ff9ccb', '#ffc4e2', '#7a4a2e', '#a86a42'), stad=('#c9c2b8', '#e2dcd0', '#7d7884', '#aaa4b0'), djungel=('#286a2c', '#4a9238', '#6a5a40', '#948058'), spok=('#6a58a8', '#8f7ccc', '#453a64', '#6e6292'), grotta=('#5f5cb0', '#8a86d8', '#3f3d72', '#6e6aa8'), rymd=('#b4acd4', '#d6d0ee', '#6a6490', '#9a94bc'), slott=('#4a7f2c', '#7aac42', '#8f8294', '#c0b4c2'), **{'is': ('#eaf3ff', '#ffffff', '#6f8fb8', '#a8c4e4')})
R0 = 2.95
VY['appletrad-l'] = dict(p=(0, 4.6, 21.), m=(0, 2.35, 0), hx=.112, hy=.130)
def ytan(vy):  # höjden på ovansidan
    def h(x, z):
        x, z = np.asarray(x, float), np.asarray(z, float); y = .05 * fbm(x * .9 + 3, 1, z * .9, 3)
        if vy == 'hav': y = y - .62 * steg(1.25, .55, np.hypot((x - 1.05) / 1.05, (z + .15) / .72)) + .10 * steg(1.9, .4, np.hypot(x + 1.1, z + 1.2))
        if vy == 'is': y = y + .16 * steg(1.9, .3, np.hypot(x + .6, z + 1.2))
        if vy == 'rymd':
            for a, b, r in ((1.55, -.9, .62), (-1.9, .55, .42), (1.9, .75, .30)): d = np.hypot(x - a, z - b) / r; y = y + .16 * np.exp(-((d - 1) / .28) ** 2) - .22 * steg(1., .3, d)
        if vy == 'djungel': y = y - .22 * steg(.62, .34, np.abs(x + 1.75 + .16 * np.sin(z * 1.3)))
        return y
    return h
def kant(a): return R0 * (1 + .045 * np.sin(a * 3 + 1) + .035 * np.sin(a * 5 + 2.2) + .02 * np.sin(a * 9))
def klumpen(vy):
    c1, c2, b1, b2 = LOCK[vy]; h = ytan(vy); fr = VID.index(vy) * 3.7
    def berg(X, Y, Z):
        a = np.arctan2(Z, X); r = np.hypot(X, Z); t = kl(-(Y + .12) / 4.7); q = kant(a) * .97 * (1 - t) ** .72 * (1 + .10 * np.sin(a * 7 + fr) * t + .07 * np.sin(a * 13 + fr * 2) * t); d = (r - q) * .62; d = d + .20 * fbm(X * 1.1 + fr, Y * .8, Z * 1.1, 4) + .05 * fbm(X * 4 + fr, Y * 3, Z * 4, 3) + .035 * np.sin(Y * 9 + 2 * fbm(X, 1, Z, 2)); return np.maximum(d, Y - h(X, Z) + .10)
    falt_nat(berg, (-3.4, -4.9, -3.4), (3.4, .35, 3.4), .058, stenmat(b1, b2, None, 0., 'oberg', 1.1), 'berget')
    lang = dict(godis=.62, stad=.16, vulkan=.22, rymd=.24, grotta=.24).get(vy, .40); vag = dict(godis=(5, 1.), stad=(3, .2), hav=(4, .5)).get(vy, (8, .8))
    def lock(X, Y, Z):
        a = np.arctan2(Z, X); r = np.hypot(X, Z); k = kant(a) + .06; hang = lang * (.45 + vag[1] * .75 * (.5 + .5 * np.sin(a * vag[0] * 2 + 2.2 * np.sin(a * 3 + fr))) * (.7 + .5 * np.sin(a * 5 + fr))); u = np.maximum(r - (k - .30), 0) / .30; t = h(X, Z) - .10 * u ** 2.4; d = np.maximum((r - k) * .9, Y - t); under = np.maximum(-(Y + hang * steg(k - .62, k - .06, r) + .10), (k - .62 - r) * 0 - 9); d = np.maximum(d, under * .9); return d + .012 * fbm(X * 6, Y * 6, Z * 6, 2)
    n = Nod('lock'); p = n.pos(); b = n.brus(p, 1.1, 6, .62); f = n.brus(p, 9., 4, .6); c = n.ramp(n.plus(n.ggr(b, .7), n.ggr(f, .3)), (.32, c1), (.66, c2)); kw = dict(rough=.9)
    if vy == 'vulkan': pass
    m = n.ut(n.pbr(c, {'is': .55, 'godis': .28, 'hav': .95}.get(vy, .88), spec=.35 if vy == 'godis' else .2, **({'sss': .35} if vy in ('is', 'godis') else {}), n=n.bula(f if vy != 'godis' else b, .12 if vy in ('is', 'godis') else .35, .04)))
    falt_nat(lock, (-3.5, -1.5, -3.5), (3.5, .5, 3.5), .042, m, 'locket'); return h
def stallut(o, h, x, z, s=1., r=0., ner=.03): return lagg(satt(o, (x, float(h(x, z)) - ner * s, z), s, r))
def inne(x, z, m=.25): return np.hypot(x, z) < kant(np.arctan2(z, x)) - m
def graset(h, hojd, farger, tat=520, ok=None, bredd=.032, luta=.4): g = grasmat(*farger, genom=.5); grasmatta(h, (-3.2, 3.2, -3.2, 3.2), tat, hojd, bredd, g, lambda x, z: inne(x, z, .02) * (1. if ok is None else ok(x, z)), luta, .5, lambda x, z, k, n: np.stack([.84 + .34 * k, .92 + .14 * k, .82 + .1 * k], -1) * rs.uniform(.84, 1.14, (n, 1)), 'gr', 19.)
def lianer(n=16, farg=('#2a6a2c', '#4f9a35', '#94cc50')):
    m = lovmat(farg, namn='olian')
    for i in range(n): a = rs.uniform(-.2, PI + .2); k = float(kant(np.array(a))) + .02; L = rs.uniform(.4, 1.25); P = [(math.cos(a) * k, -.08, math.sin(a) * k), (math.cos(a) * (k + .06), -.3, math.sin(a) * (k + .06)), (math.cos(a) * (k - .02), -.35 - L, math.sin(a) * (k - .02))]; K = [(*q, .085, .085, .085) for q in kurva(P, 12)]; lovklump(K, 260, .10, m, 'li%d' % i, .3, lank=True)
def bygg(vy, hog):
    sol(SOL, '#fff0d4', 4.3, 1.6); himmel('#5fa8f0', '#a8d8fb', '#e2f1fb', '#b8d4ea', SOL, '#fff0cc', 0., 1., ('#a4cdf6', '#dcecfa', 1.25)); bpy.context.scene.render.film_transparent = True; bib.MARK = None
    if vy.startswith('moln'):
        i = int(vy[4:]); r = np.random.default_rng(60 + i); K = []; A, B, C = [(3.7, .95, 1.75), (2.9, 1.15, 1.7), (4.0, .75, 1.5)][i]
        for _ in range(95): u = r.normal(size=3); u /= np.linalg.norm(u); u[1] = abs(u[1]) * (1 if r.uniform() < .85 else -.4); f = r.uniform(.72, .98); q = np.array([u[0] * A, u[1] * B, u[2] * C]) * f; K.append((*q, r.uniform(.34, .80) * (1 - .45 * abs(q[0]) / A)))
        def f(X, Y, Z):
            d = np.sqrt((X / A) ** 2 + (Y / B) ** 2 + (Z / C) ** 2) - .82; d = d * min(A, B, C) * .8
            for a, b, c, q in K: e = np.sqrt((X - a) ** 2 + (Y - b) ** 2 + (Z - c) ** 2) - q; h = np.maximum(.13 - np.abs(d - e), 0) / .13; d = np.minimum(d, e) - h * h * .13 * .25
            return np.maximum(d - .035 * (1 - np.abs(fbm(X * 2.4, Y * 2.4, Z * 2.4, 3))), -(Y + .55) - .05 * brus(X * 2, 1., Z * 2))
        falt_nat(f, (-4.9, -.8, -2.7), (4.9, 2.2, 2.7), .055, molnmat('#ffffff', .07, '#8fb2f0'), 'moln'); return
    if vy == 'appletrad': lagg(satt(trad(lovmat(('#2f7a26', '#5f9f34', '#b4dc62')), barkmat(), 4.3, 2.0, 34000, .15, 'apple', 16, platt=.92, stamr=.26), (0, 0, 0))); return
    V = importlib.import_module('v_' + vy); h = klumpen(vy); globals()['o_' + vy](h, V)
def o_ang(h, V):
    fri_ = lambda x, z: steg(1., 1.15, np.maximum(np.abs(x + 1.0) / 1.15, np.abs(z + 1.25) / .92)); graset(h, (.10, .22), ('#33662a', '#79a53a', '#cdd98a'), 620, fri_); V.stuga((-1.0, .0, -1.25), .22, .54); l1, b1 = lovmat(('#33691f', '#5f9632', '#b0ce5c')), barkmat(); stallut(trad(l1, b1, 2.5, 1.05, 15000, .11, 'tr', 9, stamr=.15), h, 1.45, -1.35); stallut(buske(l1, .42, 2600, .07), h, .35, -1.9); stallut(buske(l1, .34, 2200, .065), h, -2.35, -.35)
    ms = enkel('#5c8f42', .6); mk = kronmat(); gul = enkel('#f2b01e', .7); sv = enkel('#2a1c2c', .7); P = spridd(150, -2.8, 2.8, -2.6, 2.6, lambda x, z: inne(x, z, .2) & (fri_(x, z) > .9) & ((np.abs(x) > 1.5) | (z < .1) | (z > 1.9)), avst=.2); fo = [blomma('prastkrage', mk, ms, gul, .34), blomma('vallmo', mk, ms, sv, .36), blomma('klint', mk, ms, sv, .36), blomma('klot', mk, ms, gul, .28)]; v = rs.integers(0, 4, len(P)); C = ['#ffffff', '#ff4a30', '#5a78ff', '#ff8fc4']; stro('bl', fo, np.stack([P[:, 0], h(P[:, 0], P[:, 1]) - .02, P[:, 1]], -1), rs.uniform(0, 6, len(P)), rs.uniform(1., 1.5, len(P)), val=v, farg=np.array([lin(C[i]) for i in v])); lianer(12)
def o_hav(h, V):
    y0 = -.10; X = np.linspace(-.35, 2.45, 60); Z = np.linspace(-1.1, .8, 50); V.Y0 = y0; rutnat(X, Z, lambda x, z: x * 0 + y0, V.vattenmat(), 'vatten', attr={'dj': lambda x, z, y: np.maximum(y0 - h(x, z), -.2) * 3.2}); pm = palmmat(); stallut(palm(2.7, .8, pm, 12, 1.55, 4, 'pA'), h, -1.35, -1.25, 1., .3); stallut(palm(2.0, -.6, pm, 11, 1.3, 3, 'pB'), h, -2.0, -.45, 1., .9); V.parasoll((1.15, float(h(1.15, -1.75)), -1.75), .62)
    for i, (t, c, x, z) in enumerate([('stjarna', '#ff8a5a', -.75, .55), ('mussla', '#ffd6e4', 1.9, 1.35), ('stjarna', '#ff6f8f', -2.2, .75), ('mussla', '#fff0dc', -1.5, 1.6), ('mussla', '#ffc9b0', .1, -.1)]): stallut(snacka(t, c, 1.5), h, x, z, 1., i * 1.3, 0.)
    kv, kf = klot(4); a = np.arctan2(kv[:, 2], kv[:, 0]); nat('boll', kv * .27 + [-.35, float(h(-.35, -.75)) + .26, -.75], kf, blank('#ff5a5a', .3)); V2 = V.strandgras([(x, z) for x, z in spridd(130, -2.7, 2.7, -2.6, -.4, lambda x, z: inne(x, z, .15) & (h(x, z) > .02), avst=.08)], h)
    st = stenmat('#8f8b92', '#cfc8c6', '#8a9a5a', .3); [stallut(sten(st, (1, .7, .85), .3, 4, i), h, x, z, s, i) for i, (x, z, s) in enumerate([(2.35, -1.0, .30), (2.1, -1.35, .2), (-.6, -1.9, .24)])]
def o_vulkan(h, V):
    v = (-.50, -.95, 1.85, 2.5); k = lambda x, z: V.kagla(np.asarray(x, float), np.asarray(z, float), *v); X = np.linspace(-2.7, 1.6, 170); Z = np.linspace(-3.0, .95, 160); m = V.bergmat((v[0], v[1], v[2], v[3]), namn='kbg')
    n = Nod('vk'); p = n.pos(); x, y, z = n.xyz(p); b = n.brus(p, 1.4, 6, .62); f = n.brus(p, 6., 5, .6); c = n.ramp(n.plus(n.ggr(b, .6), n.ggr(f, .4)), (.3, '#55404e'), (.7, '#8d6f7c')); an = n.attr('lv', ut=2); em = n.ramp(n.brus(p, 5., 3), (.3, '#ff4a08'), (.6, '#ff9a1e'), (.8, '#ffe06a')); mt = n.ut(n('MixShader', {0: n.karta(an, .35, .55), 1: n.pbr(c, .92, n=n.bula(f, .7, .06)), 2: n('Emission', {'Color': em, 'Strength': 2.6})}))
    def lv(x, z, y): a = np.arctan2(z - v[1], x - v[0]); d = np.hypot(x - v[0], z - v[1]) / v[2]; s = 0.; s = np.maximum(s, steg(.135, .10, d)); 
    def lvv(x, z, y):
        a = np.arctan2(z - v[1], x - v[0]); d = np.hypot(x - v[0], z - v[1]) / v[2]; s = steg(.140, .105, d)
        for a0, L, b0 in ((1.15, .86, .10), (2.05, .62, .085), (.35, .7, .08)): w = np.abs(a - a0 - .22 * np.sin(d * 9 + a0 * 3)); s = np.maximum(s, steg(b0 * 1.7, b0 * .7, w * (d + .10)) * steg(L, L - .1, d))
        return s
    A = np.linspace(0, 2 * PI, 201)[:-1]; R = np.linspace(0, 1, 90) ** .85 * v[2] * 1.02; XX = v[0] + R[:, None] * np.cos(A); ZZ = v[1] + R[:, None] * np.sin(A); YY = k(XX, ZZ) + .05 * fbm(XX * 3, 1, ZZ * 3, 4) * steg(1.8, 1.2, R)[:, None] - .06; q = np.arange(90 * 200).reshape(90, 200); q1 = np.roll(q, -1, 1); VV = np.stack([XX, YY, ZZ], -1).reshape(-1, 3); nat('vulkan', VV, np.stack([q[:-1], q1[:-1], q1[1:], q[1:]], -1).reshape(-1, 4), mt, attr={'lv': lvv(VV[:, 0], VV[:, 2], VV[:, 1])}); lampa((v[0], v[3] * .86, v[1]), '#ff7a2a', 60, .3); V.rok((v[0], v[3] * .78, v[1]), .062, 12, (.5, .9))
    ml = V.pelmat(True); [lagg(satt(V.pelare(ml, r, hh, i), (x, float(h(x, z)) - .35, z), 1., i)) for i, (x, z, r, hh) in enumerate([(1.95, -.85, .26, .95), (2.35, -.55, .22, .7), (1.65, -1.3, .24, 1.25), (2.1, -1.35, .22, .8), (2.45, -.05, .2, .52)])]; om = palmmat(('#2f7a34', '#5aa83e', '#b4dc5e')); [stallut(V.ormbunke(om, .72, 11), h, x, z, s, i) for i, (x, z, s) in enumerate([(-2.25, .6, 1.), (1.2, -1.95, .9), (2.0, .8, .7)])]
def o_is(h, V):
    V.igloo((-.75, float(h(-.75, -1.05)) - .05, -1.05), .12, .78); g = [gran(2.3, .78, 1., 7, 'g1'), gran(1.8, .66, 1., 6, 'g2')]; [stallut(g[i % 2].copy(), h, x, z, s, i * 1.4) for i, (x, z, s) in enumerate([(1.25, -1.75, 1.05), (2.0, -1.15, .9), (-2.35, -1.05, .75), (.55, -2.3, .8)])]; V.snogubbe((1.75, float(h(1.75, .05)) - .03, .05), .62, -.25); ism = kristallmat('#5fc0f0', '#dff8ff', .12, 'isk')
    for i in range(34): a = rs.uniform(-.25, PI + .25); k = float(kant(np.array(a))) + .03; L = rs.uniform(.25, .85); q = np.linspace(0, 1, 8); lagg(satt(nat('istapp', *[w for w in svarv(np.stack([.07 * (1 - q) ** .8 + .004, -q * L], -1), 10)], ism, lank=False), (math.cos(a) * k, -.32, math.sin(a) * k)))
def o_bond(h, V):
    fri_ = lambda x, z: steg(1., 1.15, np.maximum(np.abs(x + .9) / 1.45, np.abs(z + 1.3) / 1.1)); graset(h, (.08, .18), ('#4a6a2a', '#8aa83e', '#dcdc8a'), 560, fri_); V.ladan((-.9, -.02, -1.35), .18, .46); [halmbal((x, float(h(x, z)) + .30, z), .31, .46, ry=r) for x, z, r in [(1.35, -.55, .5), (1.95, -.95, -.2)]]; halmbal((1.62, float(h(1.62, -.75)) + .86, -.78), .3, .44, ry=.2)
    f = [solros(1.25, .62) for _ in range(3)]; [stallut(f[i % 3].copy(), h, x, z, s, r) for i, (x, z, s, r) in enumerate([(-2.35, -.15, 1., .1), (-2.55, .35, .85, .3), (-2.05, .25, .8, -.2), (2.4, -.1, .95, -.3), (2.35, .45, .8, -.1), (.75, -1.9, 1.1, 0.), (1.1, -2.1, 1., .2)])]; v = enkel('#fbf6ea', .5, bul=(16, .12)); K = [(math.cos(a) * 2.72, math.sin(a) * 2.72) for a in np.linspace(-.35, -PI + .35, 30)]; [lada((x, float(h(x, z)) + .20, z), (.045, .24, .018), v, .01, r=(0, -math.atan2(z, x) + PI / 2, 0)) for x, z in K]; lianer(10)
def o_godis(h, V):
    k = [klubba('#ffffff', '#ff5a7a', .62, 1.7), klubba('#ffe04d', '#ff8a2a', .5, 1.35), klubba('#ffffff', '#5fb8ff', .46, 1.15), klubba('#ffc4e2', '#a86bf0', .42, 1.0)]; [stallut(k[i], h, x, z, 1., r) for i, (x, z, r) in enumerate([(-.75, -1.35, .12), (1.25, -1.35, -.15), (-1.95, -.75, .2), (2.15, -.55, -.2)])]; g = [gele(c, .34, .42) for c in ('#ff5a7a', '#ffc21a', '#4fc86a', '#5fa8ff', '#b06af0')]; [stallut(g[i % 5].copy(), h, x, z, s, i) for i, (x, z, s) in enumerate([(-2.35, .25, 1.), (.2, -1.55, 1.05), (2.45, .35, .9), (-1.45, -1.95, .95), (1.85, -1.75, .9), (-1.55, .05, .7)])]
    pm = randmat('#ffffff', '#ff4a5f', 1., 'pr1'); 
    for x, z, s, r in ((.65, -2.2, .72, 0.), (-2.5, -1.35, .58, PI)): t = np.linspace(0, PI * 1.12, 26); P = np.concatenate([[(0, -.2, 0), (0, 1.0, 0)], np.stack([.42 - .42 * np.cos(t), 2.0 + .46 * np.sin(t), t * 0], -1)]); satt(polka(kurva(P, 60), .13, pm, 1.6, 16), (x, float(h(x, z)), z), s, r)
    P = spridd(170, -2.8, 2.8, -2.7, 2.7, lambda x, z: inne(x, z, .15), avst=.14); strossel(h, P, .55); vm = enkel('#fffaf2', .35, sss=.3)
def o_stad(h, V):
    F = [('#ffb04a', 'spets', '#4fa8e0'), ('#ff7f7a', 'trapp', None), ('#5fc0b8', 'spets', '#e8433f')]
    for i, (x, z, r, w, hh) in enumerate([(-1.55, -1.25, .30, 2.5, 3.6), (-.15, -1.65, 0., 2.4, 4.3), (1.30, -1.35, -.28, 2.5, 3.5)]): o = stadshus(w, hh, F[i][0], F[i][1], 2, F[i][2]); stallut(o, h, x, z, .56, r)
    stallut(gatlykta(2.6), h, 2.35, -.25, .52); stallut(bil('#ff5a4a'), h, -2.1, .30, .46, .5); tr = V.gladtrad(1.7, .58); stallut(tr, h, 2.2, -1.25, 1.); k = V.krukbuske(); stallut(k, h, 1.75, .15, .55); lianer(6, ('#2f7a2c', '#4fa038', '#8acb52'))
def o_djungel(h, V):
    graset(h, (.08, .20), ('#1f5a2a', '#4a9a35', '#a4d860'), 560, lambda x, z: steg(.45, .7, np.abs(x + 1.75 + .16 * np.sin(z * 1.3)))); V.tempel((.15, float(h(.15, -1.45)) - .06, -1.45), .42, 0., 4); lm, bk = lovmat(('#1f6a2f', '#4a9a3a', '#a4d85a'), namn='djl'), barkmat('#5a4632', '#94765a', namn='djb'); stallut(trad(lm, bk, 3.0, 1.15, 15000, .14, 'dt', 9, stamr=.2), h, 1.85, -1.25); ma, mb = storbladmat(), storbladmat(('#2f7a35', '#5fae45', '#c4e678'), 'bnn'); f = [bladvaxt(ma, 8, .62, .36, 5, .4, namn='mst'), bladvaxt(mb, 7, .95, .2, 0, .45, (.12, .6), 'ban')]; [stallut(f[k].copy(), h, x, z, s, i) for i, (x, z, s, k) in enumerate([(-2.45, -.85, 1., 1), (2.4, .1, 1., 0), (-2.5, .55, .8, 0), (-1.05, -2.1, 1.1, 1), (1.2, -2.2, 1., 0), (2.3, .8, .7, 1)])]
    V.djungelblommor(h, spridd(22, -2.7, 2.7, -2.3, 2.2, lambda x, z: inne(x, z, .2) & (np.abs(x + 1.75) > .7) & ((np.abs(x) > 1.6) | (z < -.6)), avst=.35), .8); X = lambda z: -1.75 - .16 * math.sin(z * 1.3); Z = np.linspace(-2.5, 2.35, 40); n = Nod('back'); p = n.pos(); b = n.brus(n.skala(p, (3., 3., 1.)), 2.2, 4); m = n.ut(n.pbr(n.ramp(b, (.35, '#1f9fc4'), (.62, '#6fd8e4'), (.75, '#ffffff')), .08, spec=.8, n=n.bula(b, .4, .03))); w = .40; VV = np.array([(X(z) + s * w, float(h(X(z), z)) + .10, z) for z in Z for s in (-1, 1)]); i = np.arange(39) * 2; nat('backen', VV, np.stack([i, i + 2, i + 3, i + 1], -1), m); zz = 2.35; vattenfall([(X(zz), .02, zz), (X(zz), -.10, zz + .30), (X(zz), -.9, zz + .48), (X(zz), -3.1, zz + .55)], [.40, .42, .46, .52]); lianer(20, ('#1f6a2f', '#3f9a3a', '#94d45a'))
def o_spok(h, V):
    V.spokhus((-.75, float(h(-.75, -1.35)) - .05, -1.35), .43, .12); [stallut(kaltrad(hh, r, fr), h, x, z, 1., ry) for hh, r, fr, x, z, ry in [(2.9, .17, 1, 1.75, -1.2, .4), (2.1, .13, 4, -2.45, -.55, 2.)]]; pu = [pumpa(.33, True, 1.4, fr=0), pumpa(.26, True, 1.4, fr=3), pumpa(.22, True, 1.4, fr=5)]; [stallut(pu[i], h, x, z, 1., r, 0.) for i, (x, z, r) in enumerate([(1.35, -.35, -.2), (2.05, .1, -.35), (-2.0, .45, .35)])]; sv = [svamp('#8a5af0', .34, .26), svamp('#3fc8d8', .28, .22, prick='#e0ffff')]; [stallut(sv[i % 2].copy(), h, x, z, 1.) for i, (x, z) in enumerate([(.75, -1.95), (1.05, -2.1), (-2.55, .25), (2.5, -.45), (.55, -1.65)])]; graset(h, (.08, .20), ('#4a3f7a', '#7f6cc0', '#c4b4f0'), 260, lambda x, z: steg(.9, 1.1, np.maximum(np.abs(x + .75) / 1.1, np.abs(z + 1.35) / .9)))
def o_grotta(h, V):
    m = [kristallmat(a, b, .7, 'ok%d' % i) for i, (a, b) in enumerate([('#1f8fe8', '#9ff0ff'), ('#c02ad8', '#ffb0f4'), ('#5a3ff0', '#c8b8ff'), ('#12b89a', '#b0ffe4'), ('#f0408a', '#ffc4dc')])]; druse([m[0], m[2], m[1]], (-.75, float(h(-.75, -1.2)) - .1, -1.2), .95, 13, .62, (1.2, 2.5), (.2, .42), 5); druse([m[3], m[0]], (1.55, float(h(1.55, -1.0)) - .06, -1.0), .62, 9, .6, (.9, 2.), (.18, .34), 9); druse([m[4], m[1]], (-2.25, float(h(-2.25, .15)) - .05, .15), .42, 7, .6, (.8, 1.7), (.18, .32), 3); druse([m[1], m[4]], (2.35, float(h(2.35, .3)) - .05, .3), .36, 7, .6, (.8, 1.6), (.18, .32), 12); f = [svamp(c, .36, .27, 1.2, p) for c, p in V.SV]; [stallut(f[i % 3].copy(), h, x, z, 1.) for i, (x, z) in enumerate([(.45, -1.85), (.75, -2.1), (-1.6, -.25), (2.05, -.35), (.65, -1.55)])]
    for i in range(16): a = rs.uniform(0, PI); k = float(kant(np.array(a))) * .80; o = kristall(m[i % 5], rs.uniform(.35, .8), rs.uniform(.07, .13), i); lagg(satt(o, (math.cos(a) * k, -1.0 - rs.uniform(0, .7), math.sin(a) * k), 1., rx=PI * .72, rz=-(math.cos(a)) * .5))
def o_rymd(h, V):
    V.raket((-.55, float(h(-.55, -1.15)) + .02, -1.15), .50, -.1); V.kupol((1.75, float(h(1.75, .0)) - .03, -.02), .34, -.2) if False else None; m = stenmat('#8a84b0', '#c0bad8', None, 0., 'mst', 1.8); [stallut(sten(m, (1, .75, .85), .38, 4, i), h, x, z, s, i, -.2) for i, (x, z, s) in enumerate([(-2.15, -.9, .32), (-2.45, -.45, .2), (.75, -2.0, .3), (2.45, -.2, .22)])]; V.parabol((1.75, float(h(1.75, -1.7)) - .02, -1.75), .52, -.5)
def o_slott(h, V):
    graset(h, (.07, .15), ('#3f7a2a', '#7fb03e', '#d0e08a'), 560, lambda x, z: steg(.95, 1.1, np.hypot((x + .1) / 1.6, (z + 1.2) / 1.1))); V.slottet((-.1, float(h(-.1, -1.35)) - .04, -1.35), .27, 0., False); rb = [rosbuske('#ff5f94', .36, 16), rosbuske('#fff0f4', .34, 16), rosbuske('#ffb03a', .34, 16)]; [stallut(rb[i % 3].copy(), h, x, z, 1., i) for i, (x, z) in enumerate([(-2.25, -.25), (2.2, -.35), (-2.55, .3), (2.5, .25)])]; kb = klot_buske(.95, .27); [lagg(satt(kb.copy() if i else kb, (x, float(h(x, z)), z), 1.)) for i, (x, z) in enumerate([(-1.45, .05), (1.4, .05)])]; lianer(12)
