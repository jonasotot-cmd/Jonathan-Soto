# Blomsterängen: svensk sommaräng med röd stuga, midsommarstång, björkar, lupiner och en grusgång
from bib import *
import bib
KAM = {'spel': dict(fokus=13, blandare=.022), 'start': dict(fokus=13, blandare=.022), 'karta': dict(fokus=19, blandare=.02), 'park': dict(fokus=19, blandare=.02)}
SOL = (8, 6.6, 3.0)
FOTO = dict(ex=1.16, dis=('#d3e6f7', .46, 1.2), glod=.18, matt=1.02, kontrast=.24, varme=(1.05, 1., .92))
def fjarr(x, z):  # utsikten: ängar, en sjö och blå berg
    y = steg(-30, -52, z) * (1.6 * fbm(x * .03 + 7, 1, z * .04, 3)); sjo = np.exp(-((x + 8) / 30) ** 2) * steg(-46, -56, z) * (1 - steg(-92, -104, z)); y = y - sjo * 3.2
    return y + steg(-98, -140, z) * (9 + 8 * fbm(x * .013 + 2, 5, z * .012, 4)) + steg(24, 60, np.abs(x)) * steg(-20, -40, z) * 3
def h_spel(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); d = np.hypot(np.maximum(np.abs(x) - 8.5, 0) * .85, np.maximum(-z - 9, 0)); s = steg(0, 26, d)
    y = s * (1.0 + 1.5 * fbm(x * .055 + 3, 0, z * .055, 3)) * (1 - .6 * np.exp(-((x + 5) / 9) ** 2)) + .03 * fbm(x * .5, 2, z * .5, 2) * steg(7, 10, np.hypot(x, z)) + fjarr(x, z)
    p = np.minimum(np.hypot((x - 7.2) * .8, z + 11.6), np.hypot((x - 4.3) * .8, z + 13.6)); return y * steg(1.8, 4.5, p) + (1 - steg(1.8, 4.5, p)) * .12
def h_karta(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); k = steg(3.5, -20, z + .1 * x) * 4.4 * (1 - .25 * steg(4, 20, np.abs(x - 2))) - steg(-23, -40, z) * 4.6; return k + .3 * fbm(x * .12 + 4, 0, z * .12, 3) * steg(3, -8, z) + .03 * fbm(x * .5, 2, z * .5, 2) + fjarr(x, z)
def markmat():
    n = Nod('mark'); p = n.pos(); g = n.attr('stig', ut=2); b = n.brus(p, .35, 5, .6); f = n.brus(p, 7., 5, .6); gr = n.bland(n.karta(f, .3, .7), n.ramp(b, (.3, '#47752f'), (.7, '#7fa246')), n.ramp(b, (.3, '#5c8a3a'), (.7, '#a2b95a')))
    x, y, z = n.xyz(p); fj = n.karta(y, -90., -140., 0., 1.) if False else n.karta(n.ggr(y, 1.), 60., 110.); gr = n.bland(fj, gr, n.ramp(n.brus(p, .12, 6, .7), (.35, '#2f5a38'), (.62, '#6f9a55')))
    sa = n.bland(n.karta(f, .32, .68), '#b98f58', '#e6c792'); st = n('TexVoronoi', {'Vector': p, 'Scale': 13.}, ut=0); sa = n.bland(n.karta(st, .1, .32, 1., 0.), sa, n.ramp(n('TexVoronoi', {'Vector': p, 'Scale': 13.}, ut=1), (.2, '#a0917f'), (.8, '#efe2cc')))
    c = n.bland(n.karta(g, -.05, .12, 1., 0.), gr, sa); return n.ut(n.pbr(c, .9, spec=.2, n=n.bula(n.plus(n.ggr(f, .6), n.karta(st, .0, .4, 1., 0.)), .5, .04)))
def stuga(p, ry, s):
    rod = Nod('faluröd'); o = rod.obj(); b = rod.brus(rod.skala(o, (6, 6, .7)), 3., 5, .6); rod = rod.ut(rod.pbr(rod.ramp(b, (.25, '#8a2417'), (.75, '#b8402f')), .85, spec=.2, n=rod.bula(b, .25, .02)))
    vit = enkel('#f6f1e6', .55, bul=(14, .15), flack=.05); tegel = Nod('tegel'); q = tegel.slump(); tegel = tegel.ut(tegel.pbr(tegel.ramp(q, (0, '#8f3f2a'), (.5, '#b85f41'), (1, '#d08a66')), .75, n=tegel.bula(tegel.brus(tegel.obj(), 9, 5), .3, .02)))
    glas = Nod('glas'); x = glas.xyz(glas.obj())[2]; glas = glas.ut(glas.pbr(glas.ramp(glas.karta(x, .7, 1.7, 0, 1, 'LINEAR'), (0, '#2f4c66'), (1, '#9cc4dd')), .06, spec=.9, em='#ffd998', ems=.12)); dorr = enkel('#3f8391', .4, bul=(8, .1), flack=.06); gra = enkel('#8d8a90', .8, bul=(5, .5)); d = []
    B, H, D, T = 1.9, 1.95, 1.45, 1.35; l = lambda *a, **k: d.append(lada(*a, **k)); l((0, H / 2 + .1, 0), (B, H / 2, D), rod, .02); l((0, .06, 0), (B + .06, .1, D + .06), gra, .03)
    V = np.array([[-B, H + .1, D], [B, H + .1, D], [-B, H + .1, -D], [B, H + .1, -D], [-B, H + .1 + T, 0], [B, H + .1 + T, 0]]); d.append(nat('gavel', V, np.array([[0, 2, 4], [1, 5, 3], [0, 4, 5], [0, 5, 1], [2, 3, 5], [2, 5, 4]]), rod, slat=False))
    lk = [kub((x, H / 2 + .1, D * sz + .012 * sz), (.028, H / 2, .02)) for x in np.arange(-B + .1, B, .19) for sz in (1, -1)]
    for z in np.arange(-D + .1, D, .19): t = H / 2 + (1 - abs(z) / D) * T / 2; lk += [kub((sx * (B + .012), t + .1, z), (.02, t, .028)) for sx in (1, -1)]
    V, F, _ = sla(lk); d.append(nat('lakt', V, F, rod, slat=False))
    for sx in (1, -1):
        for sz in (1, -1): l((sx * B, H / 2 + .1, sz * D), (.09, H / 2 + .01, .09), vit, .015)
    a = math.atan2(T, D); L = math.hypot(T, D) / 2 + .2; n = 9; pV = np.concatenate([np.stack([np.linspace(-.115, .115, n), .045 * np.abs(np.cos(np.linspace(-1.5, 1.5, n))) ** .7 + (.022 if e else 0), np.full(n, z)], -1) for e, z in ((0, -.17), (1, .17))]); pr = nat('panna', pV, np.array([[i, i + n, i + n + 1, i + 1] for i in range(n - 1)]), tegel, lank=False)
    for sz in (1, -1):
        d.append(lada((0, H + .1 + T / 2 - .02, sz * D / 2 + sz * .06), (B + .22, .03, L), vit, .01, r=(sz * a, 0, 0)))
        for i in range(12):
            for j in range(18):
                u = (i + .5) / 12 * 2 * L - L; o = pr.copy(); lagg(o); R = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0))); W = Euler((0, 0 if sz > 0 else PI, 0)).to_matrix() @ Euler((a, 0, 0)).to_matrix(); o.location = b3((-B - .12 + (j + .5) * (2 * B + .24) / 18, H + .1 + T / 2 + .03 - math.sin(a) * u, sz * (D / 2 + .06 + math.cos(a) * u))); o.rotation_euler = (R @ W @ R.transposed()).to_euler(); d.append(o)
    l((0, H + T + .17, 0), (B + .2, .05, .09), tegel, .03); l((-.95, H + T + .1, -.35), (.21, .5, .21), enkel('#a8583f', .9, bul=(12, .5)), .02); l((-.95, H + T + .62, -.35), (.26, .06, .26), gra, .02)
    def fonster(x, y, z, b=.34, hh=.42, ry=0):
        g = [lada((0, 0, 0), (b + .07, hh + .07, .03), vit, .01), lada((0, 0, .02), (b, hh, .02), glas, .004), lada((0, 0, .045), (.02, hh, .012), vit, .004), lada((0, hh * .2, .045), (b, .018, .012), vit, .004), lada((0, -hh - .1, .06), (b + .12, .03, .07), vit, .01), lada((0, hh + .11, .04), (b + .12, .04, .05), vit, .01)]; return grupp('f', g, (x, y, z), 1, ry)
    d += [fonster(.85, 1.25, D + .04), fonster(B + .04, 1.2, -.1, ry=PI / 2), fonster(B + .04, 2.25, 0, .24, .28, ry=PI / 2), fonster(-B - .04, 1.2, 0, ry=-PI / 2), fonster(-B - .04, 2.25, 0, .24, .28, ry=-PI / 2)]
    l((-.75, .98, D + .03), (.42, .92, .03), vit, .01); l((-.75, .92, D + .06), (.33, .84, .02), dorr, .01); l((-.75, 1.36, D + .085), (.22, .25, .012), glas, .004)
    for y in (.32, .78): l((-.75, y, D + .085), (.22, .16, .012), dorr, .02)
    kv, kf = klot(2); d.append(nat('knopp', kv * .035 + [-.5, .95, D + .12], kf, enkel('#d9a53a', .25, met=1.))); l((-.75, .1, D + .28), (.55, .09, .28), gra, .03); l((.85, .72, D + .15), (.46, .09, .1), enkel('#7a5230', .8), .02)
    V, F, A = sla([flytta(kronblad(6, .07, .035, .5, .5), (rs.uniform(.42, 1.28), .84 + rs.uniform(0, .08), D + .15 + rs.uniform(-.05, .07)), 1, (rs.uniform(-.5, .9), rs.uniform(0, 6), 0)) for _ in range(34)]); d.append(nat('pelargon', V, F, kronmat('pel', '#ff4b52', False), attr=A))
    return grupp('stuga', d, p, s, ry)
def staket(L, h, n):
    vit = enkel('#fbf6ea', .5, bul=(16, .12), flack=.05, fs=6); sp = [slaihop([lada((0, .44, 0), (.062, .44, .022), vit, .012, lank=False), lada((0, .9, 0), (.045, .045, .021), vit, .012, r=(0, 0, PI / 4), lank=False)], 's') for _ in range(2)]; K = kurva([(a, 0, b) for a, b in L], n); q = [(p[0], float(h(p[0], p[2])) - .03, p[2]) for p in K]; t = np.gradient(K, axis=0); stro('staket', sp, q, np.stack([rs.uniform(-.03, .03, n), -np.arctan2(t[:, 2], t[:, 0]), rs.uniform(-.035, .035, n)], -1), rs.uniform(.94, 1.05, n))
    for y in (.3, .66): V, F = ror([(a, b + y, c - .04) for a, b, c in q], .032, 6); nat('sla', V, F, vit, slat=False)
def stang(p, s, ry=0.):  # midsommarstången
    l = lovmat(('#2a6a20', '#4f8f2f', '#9cc850')); d = []; tr = enkel('#8a6a45', .8); V, F = ror([(0, 0, 0), (0, 5.3, 0)], .07, 8); d.append(nat('st', V, F, tr)); K = [(0, y, 0, .15, .2, .15) for y in np.arange(.2, 5.4, .22)] + [(x, 4.15, 0, .2, .13, .13) for x in np.arange(-1.25, 1.3, .2)]; d.append(lovklump(K, 5200, .15, l, 'lov', .3, lank=True)); fg = ['#ffffff', '#ffd21a', '#ff5a6a', '#6a7dff', '#ff9ccf']; mk = kronmat('kr2'); rin = []
    for sx in (-1, 1):
        a = np.arange(22) / 22 * 2 * PI; c = (sx * 1.18, 3.42, 0); d.append(lovklump([(c[0] + math.cos(t) * .5, c[1] + math.sin(t) * .5, 0, .12, .12, .12) for t in a], 1500, .12, l, 'ring', .3, lank=True)); rin += [(c[0] + math.cos(t) * .5, c[1] + math.sin(t) * .5, .13) for t in a[::2]]; V, F = ror([(sx * 1.18, 4.1, 0), (sx * 1.18, 3.9, 0)], .015, 5); d.append(nat('snore', V, F, tr))
    rin += [(rs.uniform(-.1, .1), y, .16) for y in np.arange(.5, 5.2, .24)] + [(x, 4.15 + rs.uniform(-.06, .06), .15) for x in np.arange(-1.2, 1.3, .22)]
    for i, q in enumerate(rin): V, F, A = kronblad(8, .11, .035, .25, .4); d.append(nat('bl', *flytta((V, F), q, 1.1, (PI / 2 + rs.uniform(-.4, .4), rs.uniform(-.4, .4), 0)), kronmat('k' + str(i % 5), fg[i % 5], False) if ('k%d' % (i % 5)) not in bpy.data.materials else bpy.data.materials['k%d' % (i % 5)], attr=A))
    return grupp('stang', d, p, s, ry)
def flagga(p, s=1., ry=0.):
    vit = enkel('#ffffff', .4); d = []; V, F = ror([(0, 0, 0), (0, 6.6, 0)], np.array([.06, .035]), 10); d.append(nat('st', V, F, vit)); kv, kf = klot(2); d.append(nat('k', kv * .1 + [0, 6.68, 0], kf, enkel('#e8b63a', .25, met=1.)))
    n = Nod('flagg'); x, y, _ = n.xyz(n.attr('vuv', ut=1)); k = lambda q, a, b: n.ggr(n.m2('GREATER_THAN', q, a), n.m2('LESS_THAN', q, b)); g = n.m2('MAXIMUM', k(x, 5 / 16, 7 / 16), k(y, .4, .6)); c = n.bland(g, '#1f6fc0', '#ffd21a'); m = n.ut(n('MixShader', {0: .4, 1: n.pbr(c, .7), 2: n('BsdfTranslucent', {'Color': c})}), vind=n.ggr(x, 1.))
    X, Y = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 1, 14)); Z = np.sin(X * 8 + Y * .8) * .16 * X; V = np.stack([.04 + X * 2.05, 5.15 + Y * 1.3 - X * X * .22 + .03 * np.sin(X * 7), Z], -1).reshape(-1, 3); i = np.arange(14 * 40).reshape(14, 40); F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); d.append(nat('duk', V, F, m, attr={'vuv': np.stack([X, Y, X * 0], -1).reshape(-1, 3)})); return grupp('flagga', d, p, s, ry)
def gransmat(): return grasmat('#33662a', '#79a53a', '#cdd98a', genom=.5)
TON = lambda x, z, k, n: np.stack([.84 + .36 * k, .92 + .14 * k, .82 + .1 * k], -1) * rs.uniform(.82, 1.14, (n, 1))
def blommor(h, ok, omr, k=1., stor=1.):
    ms = enkel('#5c8f42', .6, vind=.6); mk = kronmat(); gul = enkel('#f2b01e', .7, bul=(40, .5)); svart = enkel('#2a1c2c', .7); arter = [('prastkrage', gul, .44, ['#ffffff'], 1.5, .10), ('vallmo', svart, .46, ['#ff4a30', '#ff6440', '#ee3a2c'], .8, .16), ('klint', svart, .46, ['#4a68ee', '#6a86ff', '#8a7aff'], .9, .13), ('smor', gul, .34, ['#ffd63a', '#ffe262'], 1.4, .06), ('klot', gul, .32, ['#ff9ac6', '#f27cb2'], .8, .12)]
    for i, (typ, mm, hh, fg, ma, tr) in enumerate(arter):
        fo = [blomma(typ, mk, ms, mm, hh * rs.uniform(.85, 1.15)) for _ in range(4)]; P = spridd(int(900 * ma * k), *omr, lambda x, z: (fbm(x * .2 + i * 13.7, i * 3.1, z * .2, 2) + .30 * rs.uniform(-1, 1, len(x)) > tr) & (rs.uniform(0, 1, len(x)) < ok(x, z)) & ibild(x, h(x, z), z)[0]); n = len(P)
        if not n: continue
        d = ibild(P[:, 0], 0, P[:, 1])[1]; stro('b_' + typ, fo, np.stack([P[:, 0], h(P[:, 0], P[:, 1]) - .02, P[:, 1]], -1), np.stack([rs.uniform(-.25, .25, n), rs.uniform(0, 6.28, n), rs.uniform(-.25, .25, n)], -1), stor * rs.uniform(.7, 1.2, n) * (1 + kl((d - 16) / 22) * .7), farg=np.array([lin(rs.choice(fg)) for _ in range(n)]) * rs.uniform(.85, 1.1, (n, 1)))
    return mk, ms, gul
def lupiner(h, M, mk, ms, gul):  # täta grupper: (x, z, radie, antal)
    P = np.concatenate([np.stack([x + rs.normal(0, r, n), z + rs.normal(0, r * .7, n)], -1) for x, z, r, n in M]); n = len(P); fg = ['#c06ad4', '#ff8fc0', '#7d6ae0', '#f6b6dc', '#9560cc', '#ffd9ec']; stro('b_lupin', [blomma('lupin', mk, ms, gul, .85 * rs.uniform(.85, 1.2)) for _ in range(5)], np.stack([P[:, 0], h(P[:, 0], P[:, 1]) - .03, P[:, 1]], -1), np.stack([rs.uniform(-.13, .13, n), rs.uniform(0, 6.28, n), rs.uniform(-.13, .13, n)], -1), rs.uniform(.75, 1.25, n), farg=np.array([lin(rs.choice(fg)) for _ in range(n)]))
def omgivning(h, husp, skogok):
    b1, bj = barkmat(), bjorkmat(); l1, l2, l3 = lovmat(('#33691f', '#5f9632', '#b0ce5c')), lovmat(('#4a8230', '#86b545', '#d2e67c'), genom=.5), lovmat(('#2a5f2c', '#4c8a40', '#93bd5c'))
    n = Nod('sjo'); p = n.pos(); nat('sjo', np.array([[-90, -.75, -40], [60, -.75, -40], [60, -.75, -130], [-90, -.75, -130]], float), np.array([[0, 1, 2, 3]]), n.ut(n.pbr('#5f9fd0', .12, spec=.8, n=n.bula(n.brus(n.skala(p, (.6, 2.2, 1)), 1.6, 3), .12, .1)), vatten=.6))
    fj = [trad(l3, b1, 5.2, 2.2, 6500, .42, 'skog', 7, stamr=.3), trad(l1, b1, 6.2, 2.2, 6500, .42, 'skog', 8, stamr=.3), trad(l2, bj, 6., 1.7, 5500, .38, 'skog', 7, platt=1.2, stamr=.2)]; P = spridd(420, -110, 110, -150, -27, lambda x, z: (fbm(x * .05 + 5, 1, z * .05, 2) > skogok(x, z)) & (h(x, z) > -.6) & ibild(x, h(x, z) + 2, z, .15)[0], avst=2.7); n = len(P); stro('skog', fj, np.stack([P[:, 0], h(P[:, 0], P[:, 1]) - .15, P[:, 1]], -1), rs.uniform(0, 6.28, n), rs.uniform(.75, 1.35, n) * (1 + kl((-P[:, 1] - 90) / 40) * .6)); return b1, bj, l1, l2, l3
def molnen(l, sk=1.):
    mm = molnmat('#ffffff', .22, '#cfe0ff'); mo = [moln(mm, 24, i, .022, topp=t) for i, t in enumerate((1.25, .9, 1.05))]
    for i, (x, y, z, s) in enumerate(l): o = mo[i % 3].copy(); lagg(satt(o, (x, y, z), s * sk, rs.uniform(-.3, .3)))
def ut_i(h, L, forma, typ):  # ställ ut saker: (x, z, skala, vrid, form)
    for x, z, s, r, k in L: o = forma[k].copy(); lagg(satt(o, (x, float(h(x, z)) - .08, z), s, r))
def dynga(h, Q, forma, namn, dy=0.): stro(namn, forma, [(x, float(h(x, z)) + dy * s - .05, z) for x, z, s in Q], rs.uniform(0, 6, len(Q)), [s for *_, s in Q], val=[i % len(forma) for i in range(len(Q))])
def bygg(vy, hog):
    sol(SOL, '#ffe9c4', 4.7, 1.4); himmel('#3f8fe0', '#93cbf8', '#eef5fb', '#a3bb7c', SOL, '#fff0cc', .8, 1., ('#86bcf5', '#dcecfb', 1.1)); w = bpy.context.scene.world.mist_settings; w.start = 14; w.depth = 170; w.falloff = 'LINEAR'; gm = gransmat()
    xs = np.unique(np.concatenate([tatare(-170, 170, 240, 0, .2), np.linspace(-12, 12, 170)])); zs = np.unique(np.concatenate([np.linspace(-170, -30, 110), np.linspace(-30, 13, 280)]))
    bib.MARK = h_karta if vy in ('karta', 'park') else h_spel
    if vy == 'karta': karta(hog, gm, xs, zs)
    else: spel(hog, gm, xs, zs)
def spel(hog, gm, xs, zs):
    h = h_spel; vag = Vag([(-.2, -1.6), (.5, -3.6), (2.0, -6.0), (4.0, -8.0), (5.7, -9.3), (6.6, -10.2)] if not hog else [(-.3, -1.6), (.1, -3.8), (1.0, -6.6), (2.4, -9.6), (3.6, -11.9)], [.3, .6, .75, .7]); hus = (7.2, .1, -11.6) if not hog else (4.3, .1, -13.6); rutnat(xs, zs, h, markmat(), attr={'stig': lambda x, z, y: vag(x, z)})
    scen_ = lambda x, z: steg(1.2, .75, np.hypot(x / 7.4, (z - 1.6) / 5.6)); husfri = lambda x, z: steg(1.0, 1.25, np.maximum(np.abs((x - hus[0]) * .94 + (z - hus[2]) * .34) / 2.5, np.abs((z - hus[2]) * .94 - (x - hus[0]) * .34) / 2.05)); fr = lambda x, z: steg(.0, .22, vag(x, z)) * husfri(x, z)
    grasmatta(h, (-9.5, 9.5, -7, 9.8), 1500, (.07, .15), .017, gm, lambda x, z: scen_(x, z) * fr(x, z), .5, .35, TON, 'klippt', 9.); grasmatta(h, (-40, 40, -36, 9.8), 620, (.17, .46), .02, gm, lambda x, z: (1 - scen_(x, z)) * fr(x, z), .45, .65, TON, 'langt', 11.); grasmatta(h, (-70, 70, -60, -32), 60, (.5, 1.1), .07, gm, lambda x, z: h(x, z) > -.5, .4, .6, TON, 'fjarran', 40.)
    ang = lambda x, z: (scen_(x, z) < .12) * (vag(x, z) > .25) * (husfri(x, z) > .9) * .75; mk, ms, gul = blommor(h, ang, (-28, 28, -28, 8.6)); lupiner(h, [(9.9, -9.0, .7, 34), (4.4, -11.4, .6, 26), (-9.6, -7.4, .9, 40), (-1.2, -11.8, .8, 26), (12.4, -7.2, .8, 30), (-13.5, -9.5, 1.2, 40), (1.6, -13.5, .9, 24)], mk, ms, gul)
    P = spridd(110, -7, 7, -3.5, 7.5, lambda x, z: (scen_(x, z) > .3) & (vag(x, z) > .2) & ((np.abs(x) > 3.4) | (z < -1.2)), avst=.35); stro('sma', [blomma('prastkrage', mk, ms, gul, .16), blomma('smor', mk, ms, gul, .15)], np.stack([P[:, 0], h(P[:, 0], P[:, 1]), P[:, 1]], -1), rs.uniform(0, 6, len(P)), rs.uniform(.5, .7, len(P)), farg=np.array([[1., 1, 1] if i else lin('#ffd21a') for i in rs.integers(0, 2, len(P))]))
    stuga(hus, -.36, 1.12); staket([(-16.5, -6.6), (-12.5, -7.6), (-8.6, -8.2), (-5.2, -8.7), (-2.6, -9.1)], h, 78); stang((-3.6, float(h(-3.6, -13.4)) - .05, -13.4), .92, .25); flagga((11.6 if not hog else -.4, float(h(11.6 if not hog else -.4, -13.5 if not hog else -16)) - .05, -13.5 if not hog else -16), 1., 2.75)
    b1, bj, l1, l2, l3 = omgivning(h, hus, lambda x, z: .02 + .25 * steg(-40, -25, z) + .5 * np.exp(-((x + 9 + z * .02) / (8 - z * .14)) ** 2) * steg(-108, -98, z)); ek = trad(l1, b1, 7.4, 3.3, 60000, .17, 'ek', 14, stamr=.42); lagg(satt(ek, (-11.4, float(h(-11.4, -12.5)) - .1, -12.5), 1, .6)); bk = [trad(l2, bj, rs.uniform(5.4, 6.4), 1.5, 19000, .12, 'bjork', 12, (1, .75), 1.35, .13) for _ in range(2)]
    ut_i(h, [(10.4, -16.6, 1.05, 0, 0), (13.6, -12.6, .92, 2, 1), (3.2, -19.5, 1.05, 4, 1), (15.8, -17, 1.15, 5, 0), (-15.5, -17, 1.1, 1, 0), (5.4, -17.5, .85, 3, 0)], bk, 'bjork'); bs = [buske(l1, .8, 5600, .1), buske(l2, .7, 5000, .09), buske(l3, .75, 5400, .1)]; dynga(h, [(-8.2, -10.4, 1.0), (-14.2, -10.6, 1.3), (-6.4, -11.2, .7), (4.6, -13.8, 1.0), (9.8, -10.2, .7), (10.9, -10.9, .95), (-15.5, -4, 1.1), (14.6, -8.8, 1.2), (.4, -16.6, .9)], bs, 'buske')
    dynga(h, [(-8.7, -5.6, .55), (-8.0, -5.2, .3), (9.4, -6.2, .6), (3.4, -8.6, .28), (-3.2, -7.4, .3), (8.6, -5.9, .28)], [sten(stenmat(), (1, .68, .85), .35, 5, i) for i in range(3)], 'sten', .2); molnen([(-62, 26, -190, 1.6), (22, 34, -205, 1.9), (84, 27, -190, 1.5), (-20, 47, -200, 1.5), (-110, 44, -200, 1.7), (52, 56, -200, 1.5), (130, 48, -210, 1.8), (-6, 21, -240, 1.5)])
def karta(hog, gm, xs, zs):
    h = h_karta; hx, hz = (4.6, -19.5) if not hog else (-2.8, -21.); p, s, bo, sb, P = lagen(h, hog); vag = Vag([*P, (mix(bo[0], hx, .6), mix(bo[2], hz, .5)), (hx - .9, hz + 1.9)], .52); pastig(vag, h); rutnat(xs, zs, h, markmat(), attr={'stig': lambda x, z, y: np.minimum(vag(x, z), np.min([np.hypot(x - q[0], z - q[2]) - 1.02 * k for q, k in zip(p, s)], 0) + .1 * fbm(x * 2.5, 1, z * 2.5, 2))}); e = [*p, bo]; r = [1.05 * k for k in s] + [1.0 * sb]
    nara = lambda x, z: fri(x, z, e, [q + .9 for q in r], .8) * steg(.9, 1.6, vag(x, z)); vagfri = lambda x, z: steg(.0, .2, vag(x, z)) * fri(x, z, p, [q - .02 for q in r[:-1]], .12); hus = np.array([hx, 0, hz]); hus[1] = h(hus[0], hus[2]) - .06; husfri = lambda x, z: steg(1., 1.2, np.maximum(np.abs(x - hus[0]) / 2.6, np.abs(z - hus[2]) / 2.2))
    grasmatta(h, (-26, 26, -26, 9), 900, (.08, .17), .02, gm, lambda x, z: (1 - nara(x, z)) * vagfri(x, z) * husfri(x, z), .5, .35, TON, 'klippt', 10.); grasmatta(h, (-34, 34, -30, 9), 520, (.18, .46), .021, gm, lambda x, z: nara(x, z) * husfri(x, z), .45, .65, TON, 'langt', 11.); grasmatta(h, (-70, 70, -60, -30), 60, (.5, 1.1), .07, gm, lambda x, z: h(x, z) > -.5, .4, .6, TON, 'fjarran', 40.)
    mk, ms, gul = blommor(h, lambda x, z: (nara(x, z) > .5) * (husfri(x, z) > .9) * .75, (-28, 28, -26, 7), 1.5, 1.05); L = [(hus[0] + 3, hus[2] + 1.6, .6, 30), (hus[0] - 3.2, hus[2] + 1., .6, 26), (-8.5, -4, .9, 40), (9.5, -3, .9, 34), (-6.5, -13, .9, 34), (11, -11, 1., 34)]; L = [q for q in L if nara(q[0], q[1]) > .9]; lupiner(h, L, mk, ms, gul)
    fl = [flatsten(stenmat('#8f8b92', '#cfc8c6', '#6a9440', .35), i) for i in range(3)]; stro('sockel', fl, [(q[0], q[1] + .02, q[2]) for q in p], rs.uniform(0, 6, 6), s, val=[i % 3 for i in range(6)])
    stuga(tuple(hus), -.16 if not hog else .3, 1.25); flagga((hus[0] + 4.1, float(h(hus[0] + 4.1, hus[2])) - .05, hus[2] - .5), 1.05, 2.75 if not hog else 2.9); b1, bj, l1, l2, l3 = omgivning(h, hus, lambda x, z: .02 + .5 * np.exp(-((x + 9 + z * .02) / (8 - z * .14)) ** 2) * steg(-108, -98, z)); ek = trad(l1, b1, 6.6, 3.0, 52000, .17, 'ek', 14, stamr=.4); bk = [trad(l2, bj, rs.uniform(5.2, 6.), 1.5, 19000, .12, 'bjork', 12, (1, .75), 1.35, .13) for _ in range(2)]
    if not hog: lagg(satt(ek, (-10.6, float(h(-10.6, -12.6)) - .1, -12.6), 1.05, .6)); ut_i(h, [(11.6, -17.5, 1., 0, 0), (13.6, -13.4, .95, 2, 1), (-5.2, -21.8, .95, 4, 1), (16.5, -17, 1.1, 5, 0), (-15.5, -18, 1.1, 1, 0), (-7.4, -20, .8, 3, 0), (13.6, -6.4, .85, 3, 0)], bk, 'bjork'); stang((-2.4, float(h(-2.4, -18.6)) - .05, -18.6), .9, .2)
    else: lagg(satt(ek, (6.6, float(h(6.6, -19)) - .1, -19), 1., .6)); ut_i(h, [(-8.4, -19.5, 1., 0, 0), (-7.6, -13, .8, 2, 1), (2.4, -24, .95, 4, 1), (8.4, -11.5, .8, 5, 0)], bk, 'bjork')
    bs = [buske(l1, .8, 5600, .1), buske(l2, .7, 5000, .09), buske(l3, .75, 5400, .1)]; Q = [(x, z, k) for x, z, k in [(-9.4, -8.6, 1.), (-12.4, -7, 1.2), (10.6, -8.6, .9), (12.4, -9.4, 1.1), (-8.4, 1.6, .8), (9.2, 2., .8), (-3.4, -14.4, .7), (hus[0] - 2.9, hus[2] + 1.4, .6), (hus[0] + 2.8, hus[2] + 1.2, .6), (6.4, -11.4, .6)] if nara(x, z) > .8]; dynga(h, Q, bs, 'buske')
    dynga(h, [(x, z, k) for x, z, k in [(-7.6, -2.6, .5), (-7., -2.1, .28), (8.8, -5.6, .55), (3.6, -3.2, .35), (-2.2, -8.8, .4), (7.2, 2.2, .35), (-4.6, 3.2, .3)] if nara(x, z) > .5], [sten(stenmat(), (1, .68, .85), .35, 5, i) for i in range(3)], 'sten', .2); molnen([(-72, 26, -190, 1.7), (30, 33, -205, 1.9), (92, 27, -190, 1.6), (-24, 40, -210, 1.6), (0, 20, -240, 1.7)])
