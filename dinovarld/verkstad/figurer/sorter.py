# Hur varje sorts yta ser ut: fjäll, magplåtar, horn, klor, taggar, mun, tyg, stickat, hår, trä, metall …
import numpy as np
from scipy.spatial import cKDTree

STANDARD = {'#fff3dc': 'horn', '#ffffff': 'slat'}
SORT = {
    'hero': {'#dca871': 'mage', '#e0b07c': 'mage', '#fff3dc': 'klo', '#cf2438': 'tagg'},
}
FIG = {}

def _B():
    import bak; return bak
def ax(k, f): # riktningen längs formen, för strimmor
    q = k['Q'][k['ip'][f]]; a = q[:, 3:6] - q[:, :3]; b = k['TY'][k['ip'][f]] != 2; a[b] = [0, 1, 0]; return a / (np.linalg.norm(a, axis=1)[:, None] + 1e-9)

def hud(k, f, fig):
    B = _B(); P, N = k['P'][f], k['N'][f]; c = k['c'][f]; sk = k['sk']; x = k['x']; M = k['M']; og = x.get('ogon') or []
    def smatt(p): # 1 där fjällen ska vara små: runt ögon, mun, händer och fötter
        s = np.zeros(len(p))
        for o in og: s = np.maximum(s, B.steg(o['r'] * 2.1, o['r'] * 1.15, np.linalg.norm(p - o['p'], axis=1)))
        if M: s = np.maximum(s, B.steg(M['b'] * 1.5, M['b'] * .9, np.hypot(p[:, 0], (p[:, 1] - M['y']) * 1.6)) * B.steg(M['zs'] - M['b'] * 1.6, M['zs'] - M['b'] * .5, p[:, 2]))
        return s
    ri = fig.get('radie'); bl = fig.get('blot', 0); r0 = fig.get('fjall', .056) * sk; radie = lambda p: (r0 * (1 - .52 * smatt(p)) * (ri(p) if ri else 1.) * (1 + .22 * B.brus(p, 2.1 / sk)))
    C, RC = B.spridda(k['V'], k['I'], radie, 5); i, topp, d0 = B.fjall(P, C, RC, .42); u = np.random.default_rng(8).random(len(C)); s = smatt(P)
    amp = fig.get('amp', .2) * (1 - .45 * s) * (1 + .25 * B.brus(P, 1.4 / sk)); h = RC[i] * amp * topp ** .62 + .0011 * sk * B.brus(P, 60 / sk, 2)
    # mönster som följer fjällen, så att varje fjäll har en egen färgton
    Q = P + (C[i] - P) * .72; m = np.zeros(len(P))
    if 'mal' in fig: c = fig['mal'](k, f, Q, P, N, c, B)
    c = c * (1 + (u[i] - .5) * fig.get('ton', .2) * (1 - .5 * s))[:, None]; c = c * (1 + .1 * B.brus(P, 3.1 / sk, 3))[:, None]
    c = c * (.62 + .38 * B.steg(0, .5, topp) * (1 - .0 * s))[:, None] ** (1 - .45 * s)[:, None]
    lj = B.steg(.55, 1., topp) * .07; c = c * (1 + lj)[:, None]
    # veck vid lederna
    for p, d, n, b in fig.get('veck', []): q = P - np.array(p); a = q @ (np.array(d) / np.linalg.norm(d)); rr = np.linalg.norm(q, axis=1); v = np.exp(-(a / (b * n * .6)) ** 2) * B.steg(b * n * 2.6, b * n * 1.2, rr); a = a + .25 * b * B.brus(P, 9 / sk); y = (.5 + .5 * np.cos(a / b * 6.283)) ** 3; h = h - v * y * b * .16; c = c * (1 - .28 * v * y)[:, None]
    if M: # läpparna är släta och lite mörkare
        yy = P[:, 1] - M['y']; q = np.hypot(P[:, 0] / M['b'], yy / M['h']); e1 = (q - 1) * M['h']; e2 = M['R'] - np.hypot(P[:, 0], yy - (M['R'] - M['h'] * .12)); e = np.abs(np.maximum(e1, e2)); v = B.steg(.055 * sk, .012 * sk, e) * B.steg(M['zs'] - M['b'] * 1.5, M['zs'] - M['b'], P[:, 2]); h = h * (1 - v) + v * .002; c = B.mix(c, c * [.8, .62, .6], v * .8)
    return c, h, .6 - .1 * topp + .06 * B.brus(P, 8 / sk) - .08 * s - bl
def mage(k, f, fig):
    B = _B(); P, c = k['P'][f], k['c'][f]; sk = k['sk']; p = fig.get('plat', .125) * sk; y = fig.get('magled', lambda P: P[:, 1] + .22 * P[:, 0] ** 2)(P); y = y / p + .05 * B.brus(P, 3 / sk); t = y - np.floor(y); n = np.floor(y); h = p * .075 * (B.steg(0, .16, t) * (1 - .3 * t)) + .0009 * sk * B.brus(P * [1, 2.4, 1], 34 / sk, 2)
    fog = B.steg(.13, .02, t) + B.steg(.97, 1., t) * .6; c = c * (1 - .3 * fog)[:, None]; c = c * (1 + .05 * np.sin(n * 2.4) + .07 * B.brus(P, 5 / sk, 3) - .05 * t)[:, None]; c = B.mix(c, c * [1.03, .93, .84], B.steg(.5, .0, t) * .4)
    return c, h, .55 + .05 * B.brus(P, 20 / sk)
def horn(k, f, fig, klo=False):
    B = _B(); P, c, t = k['P'][f], k['c'][f], k['t'][f]; sk = k['sk']; a = ax(k, f); Pp = P - a * ((P * a).sum(1) * .93)[:, None]; s = B.brus(Pp, 46 / sk, 2); h = .0022 * sk * s; ring = .5 + .5 * np.cos(t * 6.283 * (3 if klo else 6)); h = h + (0 if klo else .0035 * sk * ring ** 4 * (1 - t))
    bas = c * [.62, .46, .32] if not klo else c * [.7, .56, .44]; c = B.mix(bas, c, B.steg(-.05, .62, t)); c = c * (1 + .08 * s)[:, None]; return c, h, .3 + .06 * s
def tagg(k, f, fig):
    B = _B(); P, c, t = k['P'][f], k['c'][f], k['t'][f]; sk = k['sk']; a = ax(k, f); Pp = P - a * ((P * a).sum(1) * .9)[:, None]; s = B.brus(Pp, 30 / sk, 3); h = .006 * sk * s; sp = B.lin(fig.get('spets', '#ffb14a')); c = B.mix(c * [.62, .5, .55], c, B.steg(-.1, .5, t)); c = B.mix(c, sp, B.steg(.55, 1.08, t) * .7); c = c * (1 + .16 * s)[:, None]; return c, h, .42 + .08 * s
def lock(k, f, fig):
    B = _B(); P, c = k['P'][f], k['c'][f]; sk = k['sk']; v = np.zeros(len(P))
    for o in k['x'].get('ogon') or []: d = np.linalg.norm(P - o['p'], axis=1) / o['r']; v = np.maximum(v, np.where(d < 1.9, (.5 + .5 * np.cos(d * 26)) ** 2, 0))
    return c * (1 - .12 * v)[:, None], -.0022 * sk * v + .0008 * sk * B.brus(P, 40 / sk, 2), np.full(len(P), .46)
def mun(k, f, fig):
    B = _B(); P = k['P'][f]; M = k['M']; t = np.clip((M['zs'] - P[:, 2]) / M['dj'], 0, 1) if M else np.zeros(len(P)); c = B.mix(np.tile(B.lin('#c4505c'), (len(P), 1)), B.lin('#3a0b14'), B.steg(.05, .95, t)); s = np.cos(P[:, 2] * 105 / k['sk']) * B.steg(.15, .4, t); return c * (1 + .08 * s)[:, None], .002 * k['sk'] * s, np.full(len(P), .28)
def tunga(k, f, fig):
    B = _B(); P, c = k['P'][f], k['c'][f]; sk = k['sk']; g = np.exp(-(P[:, 0] / (.016 * sk)) ** 2); s = B.brus(P, 70 / sk, 2); return c * (1 - .22 * g + .1 * s)[:, None], -.007 * sk * g + .0024 * sk * s, .34 + .1 * s
def tand(k, f, fig):
    B = _B(); P, c, N = k['P'][f], k['c'][f], k['N'][f]; g = np.zeros(len(P))
    if k['M']: rad = np.array([r.get('rad', 0) for r in k['l']])[k['ip'][f]]; u = P[:, 0] / (k['M']['b'] * .23); g = rad * B.steg(.13, .02, np.abs(u - np.round(u))) # en rad med små mellanrum
    return c * (1 - .06 * B.steg(.2, 1, N[:, 1]) - .07 * g)[:, None] * [1, .99, .96], -.0014 * k['sk'] * g, np.full(len(P), .16)
def slat(k, f, fig): return k['c'][f], np.zeros(f.sum()), np.full(f.sum(), fig.get('r', .5))
def klo(k, f, fig): return horn(k, f, fig, True)
def skinn(k, f, fig): # tunna vingar och segel: ådror och strålar
    B = _B(); P, c, t = k['P'][f], k['c'][f], k['t'][f]; sk = k['sk']; s = B.brus(P * [1, .5, 1], 14 / sk, 3); v = np.abs(B.brus(P, 5 / sk, 2)); v = B.steg(.07, .0, v); return c * (1 + .12 * s - .16 * v)[:, None], .004 * sk * s + .004 * sk * v, .5 + .06 * s

SORTER = dict(hud=hud, mage=mage, horn=horn, klo=klo, tagg=tagg, lock=lock, mun=mun, tunga=tunga, tand=tand, slat=slat, skinn=skinn)
def mala(k, fig):
    B = _B(); n = len(k['P']); al = np.zeros(n); har_a = False; T = k['T'] / k['T'].sum(1, keepdims=True); C = np.zeros((n, 3)); H = np.zeros(n); R = np.zeros(n)
    for j, s in enumerate(B.TY_):
        w = T[:, j]; f = w > .003
        if not f.any(): continue
        c, h, r = (np.nan_to_num(np.asarray(q, float), nan=0., posinf=0., neginf=0.) for q in SORTER.get(s, slat)(k, f, fig)); C[f] += c * w[f, None]; H[f] += h * w[f]; R[f] += r * w[f]; a = k.pop('_a', None); har_a = har_a or a is not None; al[f] += w[f] * (1. if a is None else a)
    # skåra där två sorters yta möts, till exempel runt klor och taggar
    g = B.steg(.011, .001, k['D2'] / k['sk']) * fig.get('skara', 1.); H -= .006 * k['sk'] * g; C *= (1 - .3 * g)[:, None]
    if 'sist' in fig: C, H, R = fig['sist'](k, C, H, R, B)
    if har_a: k['alfa'] = np.clip(al, 0, 1)
    return C, H, np.clip(R, .05, .98)
import barnyta, figurval, dinoyta, sakyta
