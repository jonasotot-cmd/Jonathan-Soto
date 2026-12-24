# Barnets ytor: hud, stickat, denim, tygskor och hår. Vitt betyder "färgas i appen" (hudton, tröja, hår).
import numpy as np
from sorter import SORTER, FIG
def _B():
    import bak; return bak
def _alfa(k, f, v): k['_a'] = np.broadcast_to(np.asarray(v, float), (int(f.sum()),))
def mansk(k, f, fig):
    B = _B(); P, N = k['P'][f], k['N'][f]; c = np.ones((len(P), 3)); ax = np.abs(P[:, 0]); huv = P[:, 1] > 1.0
    rod = .62 * B.steg(.115, .03, np.sqrt((ax - .222) ** 2 + ((P[:, 1] - 1.222) * 1.25) ** 2)) * (P[:, 2] > .12) + .3 * B.steg(.07, .02, np.linalg.norm(P - [0, 1.3, .42], axis=1)) + .45 * B.steg(.4, .46, ax) * (np.abs(P[:, 1] - 1.32) < .13) + .3 * (~huv) * B.steg(.53, .46, P[:, 1])
    c = B.mix(c, [1, .66, .6], np.clip(rod, 0, 1)); c = c * (1 + .035 * B.brus(P, 9, 3))[:, None]; h = .00009 * B.brus(P, 90, 2); r = .54 + .03 * B.brus(P, 40)
    # fräknar över näsan
    fr = B.steg(.52, .64, B.brus(P + 3.3, 44)) * B.steg(.25, .12, ax) * B.steg(.05, .02, np.abs(P[:, 1] - 1.292)) * (P[:, 2] > .2); c = B.mix(c, [.8, .62, .5], fr * .42)
    # veck vid fingrar och ögonlock
    M = k['M']; yy = P[:, 1] - M['y']; q = np.hypot(P[:, 0] / M['b'], yy / M['h']); e = np.abs(np.maximum((q - 1) * M['h'], M['R'] - np.hypot(P[:, 0], yy - (M['R'] - M['h'] * .12)))); v = B.steg(.026, .008, e) * (P[:, 2] > .2) * huv; c = B.mix(c, [1, .6, .56], v * .75); r = r - .14 * v
    for s in (-1, 1): d = np.linalg.norm(P - [s * .158, 1.378, .258], axis=1) / .124; v = B.steg(1.45, 1.1, d) * huv; c = c * (1 - v[:, None] * np.array([.05, .12, .13])); vk = np.exp(-((d - 1.34) / .05) ** 2) * (P[:, 1] > 1.41) * huv; h = h - .004 * vk; c = c * (1 - .16 * vk)[:, None]
    _alfa(k, f, 1.); return c, h, r
def frans(k, f, fig): _alfa(k, f, 0.); return k['c'][f], np.zeros(f.sum()), np.full(f.sum(), .45)
def _otintad(fn):
    def g(k, f, fig):
        if k['id'].startswith('barn'): _alfa(k, f, 0.)
        return fn(k, f, fig)
    return g
for s in ('mun', 'tunga', 'tand'): SORTER[s] = _otintad(SORTER[s])
AX = {}
def _runt(k, f): # varv och längd: kring bålen, eller längs ärmen eller benet
    P = k['P'][f]; b = np.array([r['ben'] for r in k['l']])[k['ip'][f]]; arm = (b == 3) | (b == 4); s = np.sign(P[:, 0]); s[s == 0] = 1; u = np.arctan2(P[:, 0], P[:, 2]) / 6.28318; v = P[:, 1].copy(); a = np.c_[s * .2, np.full(len(P), .885), np.zeros(len(P))]; d = np.c_[s * .0565, np.full(len(P), -.293), np.full(len(P), .033)]; d /= np.linalg.norm(d, axis=1)[:, None]; q = P - a; l = (q * d).sum(1); e1 = np.cross(d, [0, 0, 1.]); e1 /= np.linalg.norm(e1, axis=1)[:, None]; e2 = np.cross(d, e1); u2 = np.arctan2((q * e1).sum(1), (q * e2).sum(1)) / 6.28318
    return np.where(arm, u2, u), np.where(arm, -l, v), arm
def _maska(u, v, B): # en slätstickad maska: två lutande ögleben som bildar ett V
    fx = u - np.floor(u); s = np.abs(fx - .5) * 2; y = v + .55 * s; fy = y - np.floor(y); tr = 1 - (2 * fy - 1) ** 2; br = 1 - (np.abs(s - .5) * 2) ** 2; return np.sqrt(np.clip(tr, 0, 1)) * np.clip(br, 0, 1) ** .45, np.floor(u), np.floor(v + .27)
def stick(k, f, fig):
    B = _B(); P = k['P'][f]; u, v, arm = _runt(k, f); n = np.where(arm, 15, 40); hh, i, j = _maska(u * n, v / .0262, B); rnd = B.brus(np.c_[i * 1.7 + 31 * arm, j * 1.3, 0 * i] + .5, 1.); c = np.ones((len(P), 3)); c = c * (1 + .07 * rnd)[:, None] * (.5 + .5 * hh ** .7)[:, None] * (1 + .08 * B.brus(P, 90, 2))[:, None]; h = .0085 * hh + .001 * B.brus(P, 150, 2)
    # sicksack i en annan färg, inlagd maska för maska
    j0 = np.floor(.775 / .0262); tri = np.abs((i % 8) - 4); m = (np.abs(j - j0 - tri + 2) < 1) | ((j == j0 - 6) & (i % 2 == 0)) | ((j == j0 + 6) & (i % 2 == 0)); ja = np.floor(-.2 / .0262); m = np.where(arm, (np.abs(j - ja) == 2) | ((j == ja) & (i % 2 == 0)), m)
    lj = np.exp(-((k['P'][f][:, 1] - .5) / 1.) ** 2); _alfa(k, f, np.where(m, 0., 1.)); return c, h, .82 + .06 * B.brus(P, 60)
def ribb(k, f, fig):
    B = _B(); P = k['P'][f]; u, v, arm = _runt(k, f); y = P[:, 1]; n = np.where(arm, 18, np.where(y > .9, 26, 44)); c_ = np.abs(np.cos(u * n * 3.14159)) ** .7; b = .5 + .5 * np.cos(v / .015 * 6.283); h = .0075 * c_ + .0016 * b * c_; _alfa(k, f, 1.); return np.ones((len(P), 3)) * (.52 + .46 * c_ + .05 * b)[:, None] * (1 + .06 * B.brus(P, 90, 2))[:, None], h, np.full(len(P), .84)
def filt(k, f, fig): B = _B(); P = k['P'][f]; s = B.brus(P, 70, 3); _alfa(k, f, 0.); return np.ones((len(P), 3)) * (.93 + .16 * s)[:, None], .0022 * s, np.full(len(P), .92)
def denim(k, f, fig):
    B = _B(); P, c, N = k['P'][f], k['c'][f], k['N'][f]; ax_ = np.abs(P[:, 0]) - .12; a = np.arctan2(ax_, P[:, 2]) ; tw = np.sin((P[:, 1] * 1.0 + a * .1) * 6.283 / .0072); g = B.brus(P * [1, .25, 1], 120, 2); ljus = B.steg(.1, .9, N[:, 2]) * (.5 + .5 * B.brus(P, 6, 2)); c = B.mix(c, c * [1.7, 1.55, 1.35], ljus * .55); c = c * (1 + .13 * tw * .6 + .16 * g)[:, None]; h = .0006 * tw + .0007 * g
    vk = lambda y0, b, n: np.exp(-((P[:, 1] - y0) / b) ** 2) * np.sin(P[:, 1] * n + 2.2 * np.sin(a * 2 + np.sign(P[:, 0])) + 1.8 * B.brus(P, 14)); h = h + .0055 * vk(.235, .05, 120) + .0045 * vk(.155, .025, 170) + .004 * vk(.4, .05, 95)
    som = np.exp(-((np.abs(a) - 1.57) / .035) ** 2) * (P[:, 1] < .45); h = h - .003 * np.exp(-((np.abs(a) - 1.57) / .012) ** 2); tr = (np.abs(np.abs(a) - 1.70) < .02) & (np.sin(P[:, 1] / .011 * 6.283) > -.2) & (P[:, 1] < .46); fa = (np.abs(P[:, 1] - .121) < .0022) & (np.sin(a * 60) > -.2); c = np.where((tr | fa)[:, None], B.lin('#e8a04a') * .9, c * (1 - .15 * som)[:, None]); h = h + .0015 * (tr | fa); return c, h, .8 + .05 * g
def duk(k, f, fig): B = _B(); P, c = k['P'][f], k['c'][f]; v = np.sin(P[:, 0] * 900) * np.sin((P[:, 2] + P[:, 1]) * 900); g = B.brus(P, 60, 2); return c * (1 + .06 * v + .1 * g)[:, None], .0005 * v + .0006 * g, .72 + .05 * g
def strumpa(k, f, fig): B = _B(); P, c = k['P'][f], k['c'][f]; a = np.arctan2(np.abs(P[:, 0]) - .122, P[:, 2]); r = np.abs(np.cos(a * 11)); return c * (.75 + .25 * r)[:, None], .003 * r, np.full(len(P), .85)
def gummi(k, f, fig): B = _B(); P, c = k['P'][f], k['c'][f]; g = B.brus(P, 30, 2); return c * (1 + .05 * g)[:, None], .0004 * g, .45 + .05 * g
def snore(k, f, fig): B = _B(); P, c = k['P'][f], k['c'][f]; s = np.sin(k['t'][f] * 40 + P[:, 2] * 600); return c * (.9 + .1 * s)[:, None], .0012 * s, np.full(len(P), .75)
def _vinkel(k, f): # vinkel runt tovans mitt
    q = k['Q'][k['ip'][f]]; P = k['P'][f]; a = q[:, 3:6] - q[:, :3]; ell = k['TY'][k['ip'][f]] != 2; a[ell] = [0, .93, -.36]; a /= np.linalg.norm(a, axis=1)[:, None] + 1e-9; u = np.cross(a, [.3, .2, .93]); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; w = np.cross(a, u); d = P - q[:, :3]; return np.arctan2((d * u).sum(1), (d * w).sum(1)), ell, (d * a).sum(1)
def har(k, f, fig):
    B = _B(); P, t, ip = k['P'][f], k['t'][f], k['ip'][f]; fi, ell, le = _vinkel(k, f); K = np.where(ell, 14., 3.2); id_ = np.floor(ip / 4.) * 5.7; q = lambda m, l: np.c_[np.cos(fi) * K * m + id_, np.sin(fi) * K * m, le * l + id_ * .3]; a, b, e = B.brus(q(1., 5.), 1.), B.brus(q(2.6, 7.), 1.), B.brus(q(6., 9.), 1.); s = .5 * a + .32 * b + .22 * e
    g = B.steg(.014, .0, k['D3'][f]) * (~ell); c = np.ones((len(P), 3)) * np.clip(.74 + .3 * t + .42 * s - .3 * g, .25, 1.5)[:, None]; c = c * np.where(ell, .8, 1.)[:, None]; _alfa(k, f, 1.); return np.clip(c * .86, 0, 1), .0042 * s * np.where(ell, 1.2, 1) - .002 * g, .46 - .1 * s
def stubb(k, f, fig): B = _B(); P = k['P'][f]; a = B.brus(P, 120, 2); s = B.brus(P, 200); _alfa(k, f, 1.); return np.clip(np.ones((len(P), 3)) * (.74 + .34 * a + .14 * s)[:, None], 0, 1), .0024 * a + .001 * s, np.full(len(P), .72)
def krull(k, f, fig):
    B = _B(); P, ip = k['P'][f], k['ip'][f]; q = k['Q'][ip][:, :3]; o = q - [0, 1.4, -.025]; o /= np.linalg.norm(o, axis=1)[:, None]; u = np.cross(o, [.2, .1, .97]); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(o, u); d = P - q; x, y = (d * u).sum(1), (d * w).sum(1); r = np.hypot(x, y); a = np.arctan2(y, x); hd = np.where(ip % 2 == 0, 1, -1); sp = r / .021 * 1. + hd * a / 6.283 + ip * .37; t = sp - np.floor(sp); s = np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)); st = B.brus(np.c_[r * 190, a * 1.2, ip * 3.1], 1., 2)
    g = B.steg(.016, 0, k['D3'][f]); _alfa(k, f, 1.); return np.clip(np.ones((len(P), 3)) * (.5 + .36 * s + .2 * st - .2 * g + .1 * (d * o).sum(1) / .08)[:, None], .1, 1), .011 * s + .002 * st - .003 * g, .48 - .08 * s
SORTER.update(mansk=mansk, frans=frans, stick=stick, ribb=ribb, filt=filt, denim=denim, duk=duk, strumpa=strumpa, gummi=gummi, snore=snore, har=har, stubb=stubb, krull=krull)
FIG['barn'] = dict(skala=.62, kn=78, kf=86)
FIG['barn-hud'] = dict(skala=.62, tri=15000, skara=.0); FIG['barn-troja'] = dict(skala=.62, tri=9000, skara=.5, cell=.0135); FIG['barn-byxor'] = dict(skala=.62, tri=4500, skara=.6); FIG['barn-skor'] = dict(skala=.62, tri=9000, skara=.4); FIG['barn-bryn'] = dict(skala=.62, tri=1400, skara=0)
for h in ('kort', 'lugg', 'lockigt', 'kalufs', 'rakat', 'langt'): FIG['barn-har-' + h] = dict(skala=.62, tri=11000, S=768, skara=0, extra=['barn-hud'], kn=76)
