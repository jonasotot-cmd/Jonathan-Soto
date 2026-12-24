# Ytor och mönster för de tolv dinosaurierna: krage, skal, päls, plåtar, vingar, segel, rymddräkt …
import numpy as np
from sorter import SORTER, FIG, hud, ax
def _B():
    import bak; return bak
def _n(p, a): # punkterna hoptryckta längs riktningen a, så att bruset blir strimmor
    return p - a * ((p * a).sum(1) * .92)[:, None]
def krage(k, f, fig):
    B = _B(); P = k['P'][f]; f2 = {a: b for a, b in fig.items() if a != 'mal'}; f2.update(fjall=.075, amp=.12, ton=.12); c, h, r = hud(k, f, f2); a = np.arctan2(P[:, 1] - 1.05, P[:, 0]); q = np.hypot(P[:, 0] / .77, (P[:, 1] - 1.46) / .72); s = np.cos(a * 30 + 1.6 * B.brus(P, 3)); u = B.steg(.25, .8, q); h = h + .009 * s * u; c = c * (1 + .1 * s * u - .22 * B.steg(.82, 1.02, q))[:, None]; ut = np.array(B.lin('#d8481f')); c = B.mix(c, ut, B.steg(.72, 1.02, q) * .45 * (c[:, 0] > c[:, 2] * 3)); return c, h, r
def skal(k, f, fig):
    B = _B(); P = k['P'][f]; f2 = {a: b for a, b in fig.items() if a != 'mal'}; f2.update(fjall=fig.get('skal', .115), amp=.26, ton=.34, radie=None); c, h, r = hud(k, f, f2); g = B.brus(P, 26, 3); return c * (1 + .16 * g)[:, None], h + .0022 * g, r - .08
def strimmor(P, a, fr, L, B, n=9, o=1): # brus som smetas ut längs riktningen a, så att det blir strån
    s = np.zeros(len(P)); w = 0.
    for t in np.linspace(-1, 1, n): v = 1 - .7 * t * t; s += v * B.brus(P + a * (t * L), fr, o); w += v * v
    return s / w ** .5 * .8
def pals(k, f, fig):
    B = _B(); P, c, N = k['P'][f], k['c'][f], k['N'][f]; sk = k['sk']; d = np.array(fig.get('fall', [0, -1, -.45])) + .5 * np.c_[B.brus(P, 2.2 / sk), 0 * P[:, 0], B.brus(P + 9, 2.2 / sk)]; a = d - N * (d * N).sum(1)[:, None]; a /= np.linalg.norm(a, axis=1)[:, None] + 1e-6; fin = strimmor(P, a, 105 / sk, .05 * sk, B); mel = strimmor(P + 3, a, 46 / sk, .08 * sk, B); tova = strimmor(P + 7, a, 13 / sk, .13 * sk, B, 7); s = .5 * fin + .5 * mel
    c = c * np.clip(1. + .3 * s + .3 * tova, .4, 1.6)[:, None]; c = B.mix(c, c * [1.22, 1.12, .98], B.steg(.1, .8, s + .5 * tova) * .5); return c, sk * (.0048 * fin + .0065 * mel + .011 * tova), .78 - .08 * s
def snabel(k, f, fig):
    B = _B(); P, c, t = k['P'][f], k['c'][f], k['t'][f]; sk = k['sk']; r = .5 + .5 * np.cos((t + .008 * B.brus(P, 5)) * 6.283 * 22); s = B.brus(P * [1, .35, 1], 60, 2); c = B.mix(c * [.86, .8, .78], c * [1.1, 1.02, .98], r ** .5); return c * (1 + .1 * s)[:, None], .0065 * sk * r ** .7 + .0016 * s, .66 - .06 * r
def len_(k, f, fig):
    B = _B(); P, c = k['P'][f], k['c'][f]; g = B.brus(P, 24, 3); return c * (1 + .08 * g)[:, None], .0012 * g, .55 + .05 * g
def platta(k, f, fig):
    B = _B(); P, c = k['P'][f], k['c'][f]; q = k['Q'][k['ip'][f]]; r = q[:, 4] * 1.62; d = P - q[:, :3]; y = d[:, 1] + r * .95; a = np.arctan2(d[:, 2], y); L = np.hypot(d[:, 2], y) / r; s = B.brus(np.c_[a * 9, L * .8, k['ip'][f] * 1.7], 1., 2); v = np.abs(B.brus(np.c_[a * 4.2, L * 1.6, k['ip'][f] * 2.3 + 5], 1., 2)); v = B.steg(.1, .0, v); c = B.mix(c * [.62, .55, .6], c, B.steg(.35, 1.15, L)); c = B.mix(c, c * [1.35, 1.25, 1.1], B.steg(1.3, 1.95, L) * .7); return np.clip(c * (1 + .16 * s - .2 * v)[:, None], 0, 1), .009 * s + .005 * v, .48 + .08 * s
def kam(k, f, fig):
    B = _B(); P, c, t = k['P'][f], k['c'][f], k['t'][f]; a = ax(k, f); s = B.brus(_n(P, a), 22, 2); b = B.steg(.25, .7, np.cos(t * 6.283 * 3.5 + .8 * B.brus(P, 5))); c = B.mix(c, c * [.6, .42, .5], b * .55); c = B.mix(c, B.lin('#ffc25a'), B.steg(.82, 1.05, t) * .6); return c * (1 + .12 * s)[:, None], .005 * s, .46 + .06 * s
def fena(k, f, fig):
    B = _B(); P, c = k['P'][f], k['c'][f]; s = B.brus(P * [.35, 1, 1], 26, 2); return c * (1 + .13 * s)[:, None], .004 * s, .42 + .05 * s
def segel(k, f, fig):
    B = _B(); P, c = k['P'][f], k['c'][f]; z = (P[:, 2] - .34 + .02 * np.sin(P[:, 1] * 5)) / .155; r = .5 + .5 * np.cos(z * 6.283); y = B.steg(1.3, 2.05, P[:, 1]); s = B.brus(P * [1, .3, 1], 22, 2); band = B.steg(.55, .85, np.sin(P[:, 1] * 15 + 1.4 * np.sin(z * 3.14) + 1.2 * B.brus(P, 3))); c = B.mix(c, c * [.6, .45, .72], band * .5 * (1 - r * .4)); c = c * (.78 + .3 * y + .16 * r)[:, None]; c = B.mix(c, B.lin('#fff1c4'), r ** 5 * .28); return np.clip(c * (1 + .1 * s)[:, None], 0, 1), .017 * r ** 1.6 + .003 * s, .46 - .06 * r
def vinge(k, f, fig):
    B = _B(); P, c = k['P'][f], k['c'][f]; u = np.abs(P[:, 0]); s = B.brus(P * [.6, 1, 1], 9, 3); v = B.steg(.09, .0, np.abs(B.brus(P * [1, .7, .7], 6.5, 2))); w = np.sin(u * 46 + 2 * B.brus(P, 4)) * .5; ut = B.steg(.4, 1.7, u); c = B.mix(c * [.92, .74, .72], np.clip(c * [1.12, 1.12, 1.05], 0, 1), ut); return np.clip(c * (1 + .12 * s - .17 * v)[:, None], 0, 1), .004 * s + .005 * v + .0022 * w, .5 + .05 * s
def drakt(k, f, fig):
    B = _B(); P, c, t = k['P'][f], k['c'][f], k['t'][f]; cap = k['TY'][k['ip'][f]] == 2; r = np.where(cap, (.5 + .5 * np.cos(t * 6.283 * 4.5)) ** .6, 0); w = np.sin(P[:, 0] * 420) * np.sin(P[:, 1] * 420); y = P[:, 1]; som = np.zeros(len(P))
    for d in (np.abs(P[:, 0]) - .3, y - 1.02, y - .62): som = np.maximum(som, np.where(cap, 0, np.exp(-(d / .006) ** 2))); 
    st = np.where(cap, 0, np.exp(-((np.abs(np.abs(P[:, 0]) - .3) - .02) / .0035) ** 2) * (np.sin(y * 210) > 0)); g = B.brus(P, 9, 3); c = c * (1 + .05 * g + .025 * w - .3 * som - .2 * st - .2 * (1 - r) * cap)[:, None]; return c, .012 * r + .0005 * w - .006 * som + .004 * g, .7 + .05 * g
def plast(k, f, fig): B = _B(); P, c = k['P'][f], k['c'][f]; g = B.brus(P, 14 / k['sk'], 3); return c * (1 + .04 * g)[:, None], .0006 * k['sk'] * g, .26 + .06 * g
def metall(k, f, fig): B = _B(); P, c = k['P'][f], k['c'][f]; g = B.brus(P * [1, 6, 1], 12 / k['sk'], 3); return c * (1 + .1 * g)[:, None], .0006 * k['sk'] * g, .24 + .08 * g
SORTER.update(len=len_, krage=krage, skal=skal, pals=pals, snabel=snabel, platta=platta, kam=kam, fena=fena, segel=segel, vinge=vinge, drakt=drakt, plast=plast, metall=metall)

def monster(mork=(.6, .55, .6), rand=None, flack=None, prick=None, sida=.0, y0=.0): # mörkare rygg, ränder och fläckar som följer fjällen
    def m(k, f, Q, P, N, c, B):
        n = N[:, 1]; u = B.steg(-.15, .85, n + .35 * B.brus(Q, 1.6, 2)); c = B.mix(c, c * mork, u * .75)
        if rand: fr, st, fa, lut = rand; s = Q @ np.array(lut) + .16 * B.brus(Q, 2.2, 2) + .12 * np.abs(Q[:, 0]); b = B.steg(.3, .7, np.cos(s * fr)) * B.steg(-.35, .35, n + .25 * B.brus(Q, 3)); c = B.mix(c, c * fa, b * st)
        if flack: fr, gr, fa, st = flack; b = B.steg(gr, gr + .1, B.brus(Q + 4.4, fr, 2)) * B.steg(-.45, .1, n); c = B.mix(c, c * fa if len(np.shape(fa)) else B.lin(fa), b * st)
        if prick: fr, gr, fa, st = prick; b = B.steg(gr, gr + .06, B.brus(Q + 8.8, fr, 1)) * B.steg(-.3, .2, n); c = B.mix(c, B.lin(fa), b * st)
        return c
    return m
lang = lambda P: P[:, 2] * 1.0 + .12 * np.abs(P[:, 0]); hals = lambda P: P[:, 1] * .9 + P[:, 2] * .55
D = dict(S=1024, kf=86, kn=78)
FIG['triceratops'] = dict(D, fjall=.058, plat=.13, magled=lang, amp=.2, ton=.2, mal=monster((.5, .62, .62), (9.5, .7, (.42, .56, .62), (0, .25, 1)), None, (7., .5, '#a8f0c0', .55)), veck=[([0, 1.02, .66], [0, .3, 1], 3, .06), ([-.36, .5, .32], [0, 1, 0], 2, .06), ([.36, .5, .32], [0, 1, 0], 2, .06), ([-.36, .5, -.42], [0, 1, 0], 2, .06), ([.36, .5, -.42], [0, 1, 0], 2, .06)])
FIG['plesiosaurus'] = dict(D, fjall=.05, plat=.11, magled=hals, amp=.1, ton=.16, mal=monster((.42, .52, .68), (8, .5, (.5, .62, .8), (0, .5, 1)), None, (8.5, .42, '#d6f6ff', .75)), blot=.16)
FIG['ankylosaurus'] = dict(D, fjall=.055, skal=.12, plat=.12, magled=lang, amp=.22, ton=.24, mal=monster((.62, .55, .55), None, (3.2, .2, (.66, .56, .52), .6)))
FIG['mammut'] = dict(D, fjall=.05, amp=.1, ton=.08)
FIG['parasaurolophus'] = dict(D, fjall=.054, plat=.12, amp=.19, ton=.18, mal=monster((.82, .58, .5), (10, .72, (.68, .36, .28), (0, .7, 1)), None, (8, .5, '#ffd9a0', .45)))
FIG['stegosaurus'] = dict(D, fjall=.055, plat=.125, magled=lang, amp=.19, ton=.18, mal=monster((.8, .5, .68), None, (3.4, .16, (.72, .4, .62), .7), (8, .5, '#ffe0ea', .5)))
FIG['velociraptor'] = dict(D, fjall=.043, plat=.095, amp=.18, ton=.18, mal=monster((.6, .6, .74), (15, .85, (.3, .3, .5), (0, .55, 1)), None, None))
FIG['brachiosaurus'] = dict(D, fjall=.066, plat=.15, magled=hals, amp=.2, ton=.2, mal=monster((.62, .72, .5), None, (2.7, .1, (.5, .66, .42), .75), (7, .52, '#d8f08a', .5)))
FIG['pteranodon'] = dict(D, fjall=.04, amp=.12, ton=.12, fall=[0, -1, -.2])
FIG['spinosaurus'] = dict(D, fjall=.054, plat=.12, amp=.2, ton=.18, mal=monster((.5, .62, .68), (12, .75, (.3, .5, .62), (0, .6, 1)), None, (8, .5, '#b8fff0', .45)))
FIG['rymddino'] = dict(D, fjall=.05, plat=.12, amp=.16, ton=.18, mal=monster((.66, .82, .72), None, (3.2, .2, (.6, .8, .75), .6), (7.5, .46, '#f2ffb0', .6)))
FIG['drake'] = dict(D, fjall=.056, plat=.115, amp=.22, ton=.2, mal=monster((.6, .42, .5), (9, .45, (.55, .35, .45), (0, .7, 1)), None, (8, .5, '#ffb060', .5)))
from sorter import SORT
for i, b in dict(triceratops='#d8f5c4', plesiosaurus='#e6f8ff', ankylosaurus='#ffe0b8', parasaurolophus='#fff0c9', stegosaurus='#fff0d6', velociraptor='#e4e9ff', brachiosaurus='#f3f7c4', spinosaurus='#e0fff6', rymddino='#c8ffd0', drake='#ffe2a8').items(): SORT[i] = {b: 'mage'}
