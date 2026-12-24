# Springbanorna (is, stad, rymd): utsikten långt bort, marken som rullar förbi (vag och sida) och det som står vid sidan om (ting).
import importlib, numpy as np, math, bpy
from bib import *; import bib; from saker import *
KAM = {}; FOTO = dict(ex=1.)
D = 200.; _p = math.radians(9); L = dict(vag=(10.8, 1.6), sida=(17.6, 2.4)); IDN = ('is', 'stad', 'rymd'); TB, TH, TY = 13.6, 6.8, 5.9
VY = {}
for _i in IDN:
    VY[_i + 'vag-l'] = dict(p=(0, D, .02), m=(0, 0, 0), hx=5.4 / D, hy=6.2 / D); VY[_i + 'sida-l'] = dict(p=(13.4, D, .02), m=(13.4, 0, 0), hx=8.8 / D, hy=10. / D); VY[_i + 'ting-l'] = dict(p=(0, TY + D * math.sin(_p), D * math.cos(_p)), m=(0, TY, 0), hx=TB / D, hy=TH / D)
A = lambda x: np.abs(np.asarray(x, float)); F = lambda x: np.asarray(x, float)
def ljuset(i, V):
    if i == 'is': sol(V.SOL, '#ffe0c8', 3.5, 1.6); himmel('#16255f', '#3f72c8', '#cfe2fb', '#c5d8f2', V.SOL, '#ffe2cc', .5, 1., ('#6f9ae8', '#cfe0fa', 1.05))
    if i == 'stad': sol(V.SOL, '#fff0d4', 4.7, 1.3); himmel('#3a8ce6', '#9ad0f8', '#eef7fc', '#a8b48a', V.SOL, '#fff0c8', 1., 1., ('#86bcf4', '#f0f2f4', 1.12))
    if i == 'rymd': sol(V.SOL, '#fff4e6', 4.3, .7); V.himlen()
# ---- Marken. Samma mark används i rutorna som rullar och i bilden långt bort.
SP = [(12.6 + 2.4 * math.sin(z * 2 * PI / 17.6), z) for z in np.arange(-10.5, 10.5, 1.05)]
def h_is(x, z):
    x, z = F(x), F(z); a = np.abs(x); u = .06 + .15 * fbm(x * .33 + 9, 1, z * .33, 3) + .035 * fbm(x * 1.9, 2, z * 1.9, 3); y = np.where(a < 4.15, -.10, u * steg(4.2, 5.6, a) + .30 * np.exp(-((a - 4.72) / .33) ** 2) * (1 + .5 * fbm(x * .8, 4, z * .9, 2)))
    for i, (px, pz) in enumerate(SP):
        for dx, dz, r, dj in ((-.17, 0, .10, .10), (.17, .04, .10, .10), (-.04, .34, .07, .07), (.05, .52, .07, .07)): d2 = (x - px - dx) ** 2 + (z - pz - dz) ** 2; y = y - dj * np.exp(-d2 / r ** 2 * 1.3) * (d2 < .25)
    return y
def asfalt():
    n = Nod('asfalt'); p = n.pos(); f = n.brus(p, 14., 5, .7); b = n.brus(p, .7, 5, .6); g = n('TexVoronoi', {'Vector': p, 'Scale': 26.}, ut=1); k = n.xyz(g)[0]; c = n.bland(n.karta(b, .3, .7), '#5d6072', '#73778a'); c = n.bland(n.ggr(n.karta(k, .80, .9), .45), c, '#8f94a6'); return n.ut(n.pbr(c, .86, spec=.3, n=n.bula(n.plus(f, n.ggr(k, .4)), .30, .02)))
def plattor(c1='#d8d0c4', c2='#c4bbae', f='#a59c92', sk=1.15):
    n = Nod('platt'); p = n.pos(); b = n('TexBrick', {'Vector': p, 'Color1': c1, 'Color2': c2, 'Mortar': f, 'Scale': sk, 'Mortar Size': .012, 'Brick Width': .72, 'Row Height': .72}, ut=0); q = n.brus(p, 7., 5, .6); c = n.bland(n.ggr(q, .35), b, '#f4eee4'); return n.ut(n.pbr(c, .82, spec=.3, n=n.bula(n.plus(q, n.ggr(n.xyz(b)[0], 1.)), .35, .03)))
def markmat_grasjord(): n = Nod('grasjord'); p = n.pos(); b = n.brus(p, .5, 4); return n.ut(n.pbr(n.ramp(b, (.3, '#3f7a26'), (.7, '#6fa838')), .95, spec=.1))
def h_stad(x, z): a = A(x); return np.where(a < 4.2, -.12, np.where(a < 6.7, 0., .03 + .05 * fbm(F(x) * .4, 1, F(z) * .4, 3)))
def mark(i, V, x0, x1, z0, z1, tat=True):
    nx, nz = int((x1 - x0) / (.05 if tat else .3)), int((z1 - z0) / (.05 if tat else .5)); xs, zs = np.linspace(x0, x1, min(nx, 620)), np.linspace(z0, z1, min(nz, 520))
    if i == 'is':
        xs = np.unique(np.concatenate([xs, [-4.16, -4.14, 4.14, 4.16]])); rutnat(xs, zs, h_is, snomat()); rutnat(np.linspace(max(x0, -4.8), min(x1, 4.8), 30), zs[::8], lambda x, z: x * 0 - .02, V.ismat(), 'is')
        if tat: m = snomat('snoklump'); K = [sten(m, (1, .8, .9), .5, 4, q) for q in range(3)]; P = spridd(46, x0, x1, z0, z1, lambda x, z: A(x) > 5.4, avst=1.1); stro('klump', K, [(x, float(h_is(x, z)) + .03, z) for x, z in P], rs.uniform(0, 6, len(P)), rs.uniform(.07, .22, len(P)))
    if i == 'stad':
        rutnat(np.linspace(-4.25, 4.25, 60), zs[::3], lambda x, z: x * 0 - .12, asfalt(), 'asfalt'); vit = enkel('#f6f2e8', .7, bul=(20, .1)); mj = (z1 - z0) / 2
        for x in (-3.86, 3.86): lada((x, -.112, (z0 + z1) / 2), (.07, .012, mj), vit, .003)
        for x in (-1.38, 1.38): [lada((x, -.112, z), (.075, .012, .95), vit, .003) for z in np.arange(-math.ceil(abs(z0) / 3.6) * 3.6, z1 + 2, 3.6)]
        ks = enkel('#cfc8bf', .75, bul=(10, .2)); 
        for s in (-1, 1):
            if s * 4.3 < x0 - 1 or s * 4.3 > x1 + 1: continue
            [lada((s * 4.33, -.05, z + .45), (.13, .09, .437), ks, .025) for z in np.arange(-math.ceil(abs(z0) / .9) * .9, z1 + .9, .9)]; rutnat(np.sort(s * np.linspace(4.45, 6.75, 12)), zs[::3], lambda x, z: x * 0, plattor(), 'platt')
        jord = markmat_grasjord()
        for s in (-1, 1):
            a, b = (max(x0, 6.7), x1) if s > 0 else (x0, min(x1, -6.7))
            if b <= a: continue
            rutnat(np.linspace(a, b, 60), zs[::4], h_stad, jord, 'jord')
            if tat:
                g = grasmat('#4a8a2c', '#8cc046', '#d4ea94', genom=.5); grasmatta(h_stad, (a, b, z0, z1), 620, (.10, .22), .034, g, None, .5, .5, lambda x, z, k, n: np.stack([.84 + .34 * k, .92 + .14 * k, .82 + .1 * k], -1) * rs.uniform(.84, 1.14, (n, 1)), 'gr', 1e3); ms = enkel('#5c8f42', .6); mk = kronmat(); gul = enkel('#f2b01e', .7); P = spridd(150, a + .2, b, z0, z1, lambda x, z: fbm(x * .5, 3, z * .5, 2) > .05, avst=.35); fo = [blomma('prastkrage', mk, ms, gul, .3), blomma('klot', mk, ms, gul, .26)]; v = rs.integers(0, 2, len(P)); C = ['#ffffff', '#ff8fc4', '#ffd84a']; stro('bl', fo, np.stack([P[:, 0], h_stad(P[:, 0], P[:, 1]), P[:, 1]], -1), rs.uniform(0, 6, len(P)), rs.uniform(1., 1.5, len(P)), val=v, farg=np.array([lin(C[q]) for q in rs.integers(0, 3, len(P))]))
    if i == 'rymd':
        KR = [(8.6, -5.2, 1.5, .45), (13.6, 2.8, 2.6, .7), (19.4, -4.4, 2.0, .6), (7.4, 4.8, .9, .3), (17.6, 7.4, 1.2, .4), (10.8, -1.2, .7, .22), (21., 2.6, .9, .3), (12.6, -7.4, 1., .3)]
        h = lambda x, z: np.where(A(x) < 4.5, -.14, .02 + .14 * fbm(F(x) * .4, 0, F(z) * .4, 4) * steg(4.6, 6.4, A(x)) + (V.kratrar(F(x), F(z), KR) if tat else 0 * F(x))); rutnat(xs, zs, h, V.manmat(), attr={'stig': lambda x, z, y: 9. + 0 * x})
        if tat: V.stenar(h, [(x, z, rs.uniform(.08, .26)) for x, z in spridd(40, max(x0, 5.4), x1, z0, z1, None, avst=1.2)])
        pl = [enkel(c, .42, 'plat%d' % k, met=.45, bul=(9, .12), flack=.06) for k, c in enumerate(('#a29cc8', '#8f89b8', '#b4aed8'))]; morkt = enkel('#4a4576', .6); ly = lysmat('#5ff0ff', 2.6, 'kantljus'); gult = lysmat('#ffd25a', 1.7, 'pilljus')
        if x0 < 4.6:
            lada((0, -.12, (z0 + z1) / 2), (4.42, .06, (z1 - z0) / 2), morkt, .01)
            for k, z in enumerate(np.arange(-math.ceil(abs(z0) / 2.7) * 2.7, z1 + 2.7, 2.7)):
                for j, x in enumerate((-2.72, 0, 2.72)): lada((x, -.045, z), (1.315, .045, 1.305), pl[(k * 2 + j * 5 + (k * j) % 2) % 3], .04)
                if tat or z > -60:
                    for x in (-2.72, 0, 2.72): [nat('nit', *(lambda q: (q[0] * [.05, .028, .05] + [x + a, .0, z + b], q[1]))(klot(2)), morkt) for a in (-1.14, 1.14) for b in (-1.13, 1.13)]
            for x in (-4.24, 4.24): lada((x, -.01, (z0 + z1) / 2), (.085, .05, (z1 - z0) / 2), ly, .02)
def bygg(vy, hog):
    i = next(q for q in IDN if vy.startswith(q)); d = vy[len(i):]; V = importlib.import_module('v_' + i); ljuset(i, V); bib.MARK = None
    if d == 'vag': mark(i, V, -6.6, 6.6, -6.6, 6.6); return
    if d == 'sida': mark(i, V, 3.6, 23.2, -10.4, 10.4); return
    bpy.context.scene.render.film_transparent = True; T = globals()['t_' + i](V); DATA['ting'] = [dict(n=n, x=x, y=y, b=b) for n, x, y, b in T]
def t_is(V):
    g = [gran(5.4, 1.6, 1., 9, 'g1'), gran(4.6, 1.5, 1., 8, 'g2'), gran(3.5, 1.25, 1., 7, 'g3')]; [lagg(satt(o, (x, -.05, 0), 1., .7 * k)) for k, (o, x) in enumerate(zip(g, (-11.4, -7.4, -4.0)))]; V.snogubbe((-1.0, 0, 0), 1.15, .35); km = [kristallmat('#2f7fe0', '#a5e4ff', .3, 'kris1'), kristallmat('#3f5fd8', '#b5c4ff', .3, 'kris2'), kristallmat('#1fa5c8', '#b5fff4', .3, 'kris3')]; druse(km, (2.0, -.05, 0), 1.35, 9, .6, fr=1); druse(km, (5.4, -.05, 0), 1.05, 7, .6, fr=4)
    r = randmat('#ffffff', '#ff4a5f', 1., 'stang'); polka(kurva([(8.0, -.2, 0), (8.0, 2.9, 0)], 30), .075, r, 3., 12); kv, kf = klot(3); nat('kula', kv * .15 + [8.0, 3.0, 0], kf, blank('#ffc21a', .2)); flagga_((8.0, 2.62, 0), '#ff4a5f', 1.1, 1.0); st = sten(stenmat('#7f93b8', '#c4d4ec', None, 0., 'issten'), (1, .75, .85), .4, 5, 3); lagg(satt(st, (10.9, .35, 0), .95, 1.)); lagg(satt(sten(snomat('stensno'), (1, .5, .9), .5, 5, 3), (10.85, .82, .05), .80, 1.))
    return [('gran1', -11.4, 0, 1.75), ('gran2', -7.4, 0, 1.65), ('gran3', -4.0, 0, 1.45), ('gubbe', -1.0, 0, 1.3), ('kris1', 2.0, 0, 1.9), ('kris2', 5.4, 0, 1.4), ('flagga', 8.0, 0, 1.25), ('sten', 10.9, 0, 1.3)]
def t_stad(V):
    U = [(3.1, 3.5, '#f2b13c', 'trapp', 2, '#e8433f'), (3.0, 3.9, '#5fa8c8', 'spets', 3, None), (3.1, 3.3, '#ff8f8a', 'rund', 2, '#3f8fd0'), (3.0, 3.7, '#8fc4a0', 'spets', 2, '#f09a2a')]; ut = []
    for k, (w, hh, c, g, v, af) in enumerate(U): x = -10.6 + k * 5.7; o = stadshus(w, hh, c, g, v, af, dorr=['#3f6a8a', '#7a3a2f', '#2f6a4a', '#5a4a7a'][k]); lagg(satt(o, (x - .2, 0, 0), .98, .52)); ut.append(('hus%d' % (k + 1), x, 0, 2.75))
    t = [V.gladtrad(3.4, 1.35), V.gladtrad(3.0, 1.15)]; lagg(satt(t[0], (-11.4, 7.1, 0), 1.05, .4)); lagg(satt(t[1], (-7.6, 7.1, 0), 1.05, 2.)); lagg(satt(gatlykta(), (-4.9, 7.1, 0), 1.15)); lagg(satt(V.krukbuske(), (-2.9, 7.1, 0), 1.4)); l1 = lovmat(('#33691f', '#5f9632', '#b0ce5c')); lagg(satt(buske(l1, .85, 5200, .1), (.0, 7.1, 0), 1.15)); lagg(satt(bil('#ffc52e'), (3.4, 7.1, 0), 1.25, -.5)); lagg(satt(bil('#ff6f9f'), (7.2, 7.1, 0), 1.25, -.5)); rb = rosbuske('#ff5f94', .7, 34); lagg(satt(rb, (10.4, 7.1, 0), 1.15))
    return ut + [('trad1', -11.4, 7.1, 1.75), ('trad2', -7.6, 7.1, 1.6), ('lykta', -4.9, 7.1, .8), ('kruka', -2.9, 7.1, .95), ('buske', 0., 7.1, 1.35), ('bil1', 3.4, 7.1, 1.75), ('bil2', 7.2, 7.1, 1.75), ('ros', 10.4, 7.1, 1.25)]
def t_rymd(V):
    V.raket((-11.2, 0, 0), .98, -.2); V.kupol((-6.2, 0, 0), .92, .3); V.parabol((-1.6, 0, 0), 1.25, .5); km = [kristallmat('#c02ad8', '#ffb0f4', .7, 'rk1'), kristallmat('#1f8fe8', '#9ff0ff', .7, 'rk2'), kristallmat('#5a3ff0', '#c8b8ff', .7, 'rk3')]; druse(km[:2] + km[2:], (2.0, -.05, 0), 1.4, 9, .6, fr=2); druse([km[1], km[2]], (5.6, -.05, 0), 1.15, 8, .6, fr=6); m = stenmat('#7a74a0', '#b0aac8', '#7a74a0', 0., 'mansten', 1.8); [lagg(satt(sten(m, (1, .85, .85), .38, 5, k), (x, .4 * s, 0), s, k)) for k, (x, s) in enumerate([(8.8, 1.1), (11.8, .8)])]
    V.manbil((-10.6, 7.1, 0), 1.1, -.5); return [('raket', -11.2, 0, 2.2), ('kupol', -6.2, 0, 2.5), ('parabol', -1.6, 0, 1.9), ('kris1', 2.0, 0, 1.9), ('kris2', 5.6, 0, 1.6), ('sten1', 8.8, 0, 1.45), ('sten2', 11.8, 0, 1.2), ('bil', -10.6, 7.1, 2.3)]
# ---- Utsikten långt bort
def fjarr(i, hog):
    V = importlib.import_module('v_' + i); bib.MARK = lambda x, z: F(x) * 0; DATA['vid'] = [0., 0., -2., 9.]; w = bpy.context.scene.world.mist_settings; w.start = 30; w.depth = 190; w.falloff = 'LINEAR'
    if i == 'is':
        h = lambda x, z: np.where(A(x) < 4.15, -.10, h_is(x, z) * steg(-60, -30, z) + steg(12, 40, A(x)) * (1.6 + 1.4 * fbm(F(x) * .06, 0, F(z) * .06, 3)) * steg(-24, -60, z)) + V.berg(x, z, -128, 17); xs = np.unique(np.concatenate([tatare(-230, 230, 300, 0, .12), np.linspace(-14, 14, 280)])); zs = np.unique(np.concatenate([np.linspace(-260, -60, 170), np.linspace(-60, 14, 330)])); rutnat(xs, zs, h, snomat()); rutnat(np.linspace(-4.8, 4.8, 20), np.linspace(-150, 14, 300), lambda x, z: x * 0 - .02, V.ismat(), 'is')
        P = np.concatenate([spridd(420, -120, 120, -128, -66, lambda x, z: (A(x) > 8.5 + (z + 66) * -.05) & (fbm(x * .05, 1, z * .06, 2) > -.12), avst=2.6), spridd(150, -60, 60, -70, -26, lambda x, z: A(x) > 21, avst=2.4)]); V.granskog(h, [], 0, P)
    if i == 'stad':
        h = lambda x, z: h_stad(x, z) + V.fjarr(x, F(z) + 60) * 1.2; mark(i, V, -30, 30, -112, 14, False); jord = markmat_grasjord(); rutnat(np.unique(np.concatenate([tatare(-200, 200, 140, 0, .2)])), np.linspace(-230, 14, 200), lambda x, z: h(x, z) * steg(6.8, 12, A(x)) - .2 * (A(x) < 7) - .02, jord, 'falt'); g = grasmat('#4a8a2c', '#8cc046', '#d4ea94', genom=.5)
        for s in (-1, 1): grasmatta(lambda x, z: h(x, z), (min(s * 6.75, s * 60), max(s * 6.75, s * 60), -100, 13), 260, (.10, .24), .034, g, None, .5, .5, lambda x, z, k, n: np.stack([.84 + .34 * k, .92 + .14 * k, .82 + .1 * k], -1) * rs.uniform(.84, 1.14, (n, 1)), 'gr', 13.)
        x = -62.; k = 0; G = ['trapp', 'spets', 'rund', 'platt']
        while x < 62:
            w_ = [2.6, 3.0, 2.4, 3.2, 2.7][k % 5]
            if abs(x + w_) < 6.5: x += w_ * 2; k += 1; continue
            o = stadshus(w_, [4.6, 3.9, 5.2, 4.3, 4.9][k % 5], V.FARG[(k * 3 + 1) % 10], G[k % 4], 3 if k % 2 else 2, None if k % 2 else ['#e8433f', '#3f8fd0', '#3fae6a'][k % 3], dorr=['#3f6a8a', '#7a3a2f', '#2f6a4a'][k % 3]); lagg(satt(o, (x + w_, 0, -108 - 3 * (k % 2)), 2.05, 0)); x += w_ * 2.08; k += 1
        V.klocktorn((0, 0, -126), 1.75, 0); t = [V.gladtrad(4.2, 1.6), V.gladtrad(4.8, 1.8)]; P = np.concatenate([spridd(90, -80, 80, -106, -74, lambda x, z: A(x) > 9, avst=4.4), spridd(46, -60, 60, -74, -24, lambda x, z: A(x) > 23, avst=4.)]); stro('trad', t, [(x, float(h(x, z)) - .1, z) for x, z in P], rs.uniform(0, 6, len(P)), rs.uniform(.9, 1.5, len(P)))
        importlib.import_module('v_ang').molnen([(-62, 26, -190, 1.7), (22, 32, -205, 2.0), (84, 27, -190, 1.6), (-20, 48, -200, 1.5), (-110, 44, -200, 1.7), (52, 55, -200, 1.6), (130, 48, -210, 1.8), (-6, 19, -240, 1.6)])
    if i == 'rymd':
        KR = [(rs.choice([-1, 1]) * rs.uniform(24, 90), rs.uniform(-120, -20), rs.uniform(2., 6.), rs.uniform(.5, 1.2)) for _ in range(40)]; h = lambda x, z: np.where(A(x) < 4.5, -.14, .02 + V.kratrar(F(x), F(z), KR) + (V.fj(F(x), F(z) + 62) * 1.9 + .5 * fbm(F(x) * .1, 0, F(z) * .1, 4)) * steg(7, 34, A(x))); xs = np.unique(np.concatenate([tatare(-200, 200, 240, 0, .15), np.linspace(-40, 40, 260)])); zs = np.unique(np.concatenate([np.linspace(-190, -70, 120), np.linspace(-70, 14, 240)])); mark(i, V, -6, 6, -120, 14, False); rutnat(xs, zs, h, V.manmat(), attr={'stig': lambda x, z, y: 9. + 0 * x}); planet = V.planet
        planet((-46, 21, -170) if not hog else (-20, 40, -170), 13, 'ring', .42); planet((44, 24, -170) if not hog else (24, 26, -170), 10.5, 'jord'); planet((4, 34, -190) if not hog else (28, 66, -190), 4.6, 'lila'); V.stenar(h, [(x, z, rs.uniform(.6, 2.2)) for x, z in spridd(70, -70, 70, -100, -20, lambda x, z: A(x) > 22, avst=3.)]); V.kupol((-17, .2, -86), 3.4, .3); V.raket((19, .2, -92), 3.2, -.2)
