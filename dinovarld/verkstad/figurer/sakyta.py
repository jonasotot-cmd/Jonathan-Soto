# Ytor för kläder och saker: filt, fluff, stickat, läder, guld, trä, kvistar, tårta … Metall får alfa 0 (glänser som metall i appen).
import numpy as np
from sorter import SORTER, FIG, SORT
def _B():
    import bak; return bak
def _a(k, f, v=1.): k['_a'] = np.full(int(f.sum()), float(v))
def _ett(k, f): return k['P'][f], k['c'][f], k['N'][f]
def _lang(k, f): # riktning längs formen och avstånd längs den
    q = k['Q'][k['ip'][f]]; P = k['P'][f]; a = q[:, 3:6] - q[:, :3]; b = k['TY'][k['ip'][f]] != 2; a[b] = [1, 0, 0]; a = a / (np.linalg.norm(a, axis=1)[:, None] + 1e-9); d = P - q[:, :3]; l = (d * a).sum(1); u = np.cross(a, [.31, .87, .38]); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; w = np.cross(a, u); return a, l, np.arctan2((d * u).sum(1), (d * w).sum(1)), np.sqrt(np.maximum((d * d).sum(1) - l * l, 0)), k['ip'][f]
def filt2(k, f, fig):
    B = _B(); P, c, N = _ett(k, f); _a(k, f); s = B.brus(P, 55, 3); t = B.brus(P, 190, 2); g = B.brus(P, 5, 3); return c * (1 + .10 * s + .10 * t + .10 * g)[:, None], .0028 * s + .0018 * t, np.full(len(P), .93)
def fluff(k, f, fig): # mjukt ludd av korta, krusiga hårstrån
    B = _B(); P, c, N = _ett(k, f); _a(k, f); q = P + .020 * np.c_[B.brus(P + 3, 14, 2), B.brus(P + 7, 14, 2), B.brus(P + 11, 14, 2)]; w = np.c_[B.brus(P + 1, 8, 2), -.55 + .4 * B.brus(P + 5, 8, 2), B.brus(P + 9, 8, 2)]; w = w - N * (w * N).sum(1)[:, None]; w /= np.linalg.norm(w, axis=1)[:, None] + 1e-9; qs = q - w * ((q * w).sum(1) * .86)[:, None]; s = B.brus(qs, 74, 2); t = B.brus(qs + 4, 170, 2); g = B.brus(P, 13, 2); return c * np.clip(.93 + .10 * s + .06 * t + .05 * g, .5, 1.)[:, None] * [1., .985, .97], .0052 * s + .0022 * t + .0060 * g, np.full(len(P), .97)
def stick2(k, f, fig): # stickat med ränder
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a, l, v, r, ip = _lang(k, f); hang = P[:, 1] < -.13; an = np.arctan2(P[:, 0], P[:, 2]); u = np.where(hang, v / 6.283 * 14, np.arctan2(P[:, 1], np.hypot(P[:, 0], P[:, 2]) - .5) / 6.283 * 14); y = np.where(hang, P[:, 1] / .034, an / 6.283 * 92); fx = u - np.floor(u); s = np.abs(fx - .5) * 2; yy = y + .55 * s; fy = yy - np.floor(yy); hh = np.sqrt(np.clip(1 - (2 * fy - 1) ** 2, 0, 1)) * np.clip(1 - (np.abs(s - .5) * 2) ** 2, 0, 1) ** .45
    rad = np.floor(np.where(hang, -P[:, 1] / .034 / 4, an / 6.283 * 92 / 4 + 50)).astype(int) % 2 == 0; c = np.where(rad[:, None], B.lin('#fff1dc'), c); return c * (.5 + .5 * hh ** .7)[:, None] * (1 + .08 * B.brus(P, 90, 2))[:, None], .0095 * hh + .001 * B.brus(P, 150, 2), np.full(len(P), .86)
def garn(k, f, fig):
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a, l, v, r, ip = _lang(k, f); s = np.cos(v * 2 + l * 150); return c * (.82 + .18 * s + .05 * B.brus(P, 120, 2))[:, None], .003 * s, np.full(len(P), .9)
def duk2(k, f, fig):
    B = _B(); P, c, N = _ett(k, f); _a(k, f); m = np.abs(N).argmax(1); u = np.where(m == 0, P[:, 2], P[:, 0]); w = np.where(m == 1, P[:, 2], P[:, 1]); p = 6.283 / .0125; v = np.sin(u * p) * np.sin(w * p); g = B.brus(P, 24, 3); som = np.exp(-((k['D2'][f] - .035) / .004) ** 2) * (np.sin((P.sum(1)) * 210) > -.1); c = c * (1 + .10 * v + .12 * g)[:, None]; c = B.mix(c, [.95, .9, .75], som * .85); return c, .0011 * v + .0012 * g + .003 * som, .78 + .05 * g
def keps(k, f, fig): # sex våder med sömmar
    B = _B(); P, c, N = _ett(k, f); c, h, r = duk2(k, f, fig); a = np.arctan2(P[:, 0], P[:, 2]) / 6.283 * 6; e = np.abs(a - np.round(a)) * 6.283 / 6 * np.hypot(P[:, 0], P[:, 2]); som = B.steg(.012, .0, e); st = (np.abs(e - .022) < .0035) & (np.sin(P[:, 1] * 190) > -.2); h = h - .006 * som + .002 * st; c = c * (1 - .22 * som)[:, None]; c = np.where(st[:, None], B.lin('#a8d0ff'), c); q = np.hypot((P[:, 0] % .16) - .08, 0); return c, h, r
def skarm(k, f, fig):
    B = _B(); P, c, N = _ett(k, f); c, h, r = duk2(k, f, fig); q = np.hypot(P[:, 0], (P[:, 2] - .1) * .95); s = q / .072; e = np.abs(s - np.round(s)) * .072; st = (e < .0045) & (np.sin(np.arctan2(P[:, 0], P[:, 2] - .1) * q * 180) > -.3); return np.where(st[:, None], B.lin('#a8d0ff'), c), h + .003 * st, r
def papphatt(k, f, fig): # blanka spiralränder och prickar
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a = np.arctan2(P[:, 0], P[:, 2]) / 6.283; s = P[:, 1] * 2.6 + a; t = (s % 1.); i = np.floor(s).astype(int); u = B.steg(.02, .035, t) * B.steg(.52, .505, t); c = B.mix(np.tile(B.lin('#ff4f9c'), (len(P), 1)), B.lin('#2f9cf0'), u); g = B.steg(.012, .0, np.minimum(np.abs(t - .02), np.abs(t - .51))); c = B.mix(c, B.lin('#ffd84a'), g); gl = B.steg(.55, .7, B.brus(P, 85)); return B.mix(c, [1, 1, 1], gl * .35), .0012 * g + .0004 * gl, .30 - .1 * gl
def lader(k, f, fig):
    B = _B(); P, c, N = _ett(k, f); _a(k, f); v = np.abs(B.brus(P + .04 * B.brus(P, 9)[:, None], 26, 2)); s = B.steg(.12, .0, v); g = B.brus(P, 7, 3); w = B.brus(P, 90, 2); kant = B.steg(.0, 1., g); c = c * (1 + .20 * g - .16 * s + .05 * w)[:, None]; return c, -.0022 * s + .0009 * w, .56 + .1 * g + .08 * s
def band(k, f, fig):
    B = _B(); P, c, N = _ett(k, f); _a(k, f); s = np.sin(P[:, 1] / .0125 * 6.283); return c * (1 + .1 * s)[:, None], .0009 * s, np.full(len(P), .45)
def guld(k, f, fig):
    B = _B(); P, c, N = _ett(k, f); _a(k, f, 0.); g = B.brus(P, 9, 3); s = B.brus(P * [1, 5, 1], 30, 2); c = np.tile(B.lin('#ffc64a'), (len(P), 1)) * np.clip(c.max(1) / .9, .7, 1.1)[:, None]; return c * (1 + .05 * g)[:, None], .0006 * g + .0002 * s, .22 + .08 * np.abs(g) + .03 * s
def metall2(k, f, fig):
    B = _B(); P, c, N = _ett(k, f); _a(k, f, 0.); g = B.brus(P, 7, 3); s = B.brus(P * [1, 7, 1], 26, 2); return np.clip(c * 1.7 + .05, 0, 1) * (1 + .12 * g)[:, None], .0010 * g + .0004 * s, .34 + .1 * g + .06 * s
def ben(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); s = B.brus(P, 30, 3); return c * (1 + .06 * s)[:, None] * [1, .985, .94], .0010 * s, .4 + .05 * s
def _stjarnor(P, B, n=9., r=.2): # små femuddiga stjärnor utspridda på ytan
    q = P * n; i = np.floor(q); best = np.full(len(P), 9.); rg = lambda i, a: (np.sin((i * [127.1, 311.7, 74.7]).sum(1) + a) * 43758.5) % 1.
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                j = i + [dx, dy, dz]; o = np.c_[rg(j, 1.), rg(j, 2.), rg(j, 3.)] * .7 + .15; d = np.linalg.norm(q - j - o, axis=1) + (rg(j, 4.) > .55) * 9; best = np.minimum(best, d)
    return best
def stjarntyg(k, f, fig):
    B = _B(); P, c, N = _ett(k, f); c, h, r = sammet(k, f, fig); d = _stjarnor(P, B, 5.2); s = B.steg(.23, .19, d); d2 = _stjarnor(P + 3.1, B, 12.); s2 = B.steg(.17, .13, d2); c = B.mix(c, B.lin('#ffe07a'), s); c = B.mix(c, B.lin('#ffffff'), s2 * .8); return c, h + .003 * s, r * (1 - .5 * np.maximum(s, s2))
def parla(k, f, fig): _a(k, f); return k['c'][f] * [1, .97, .95], np.zeros(f.sum()), np.full(f.sum(), .14)
def adelsten(k, f, fig): # slipade fasetter
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a = np.round(N * 2.6); lj = .75 + .5 * ((np.sin((a * [12.9, 78.2, 37.7]).sum(1)) * 43758.5) % 1.); return np.clip(c * lj[:, None] * 1.1 + .02, 0, 1), np.zeros(len(P)), np.full(len(P), .08)
def glas(k, f, fig): _a(k, f); P = k['P'][f]; t = np.clip(P[:, 1] / .45 + .5, 0, 1); return k['c'][f] * (.5 + 1.6 * (1 - t))[:, None], np.zeros(f.sum()), np.full(f.sum(), .06)
def sidenband(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); d = np.abs(P[:, 0]); t = (P[:, 1] - .02) / .44; m = np.abs(d - (.04 + t * .24)); vit = B.steg(.030, .024, m); c = B.mix(c, B.lin('#ffffff'), vit); s = np.sin(P[:, 1] * 900); return c * (1 + .04 * s)[:, None], .0003 * s, np.full(len(P), .38)
def sammet(k, f, fig):
    B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 6, 3); s = B.brus(P, 140, 2); return c * (1 + .18 * g + .10 * s)[:, None], .0016 * s, np.full(len(P), .80)
def jord(k, f, fig):
    B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 5, 4); s = B.brus(P, 24, 4); t = np.abs(B.brus(P + 9, 60, 2)); ko = B.steg(.42, .6, B.brus(P + 4, 42)); c = c * (1 + .28 * g + .30 * s)[:, None]; c = B.mix(c, c * [1.7, 1.6, 1.45], ko * .6); return c, .016 * s + .010 * ko - .004 * t, .95 + 0 * g
def sten(k, f, fig):
    B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 6, 4); s = B.brus(P, 30, 4); v = B.steg(.05, .0, np.abs(B.brus(P + 2, 4.5, 3))); m = B.steg(.15, .5, N[:, 1] * .7 + .5 * g) * (1 if fig.get('mossa') else 0); c = c * (1 + .24 * g + .20 * s - .25 * v)[:, None]; c = B.mix(c, B.lin('#7a9a4a') * (1 + .4 * s)[:, None], m * .8); return c, .010 * s + .006 * g - .010 * v, .82 + .08 * s
def _ved(P, a, l, v, r, B, n=5.): # ådring längs stammen
    q = np.c_[np.cos(v) * n * r / .1, np.sin(v) * n * r / .1, l * 2.2]; g = B.brus(q, 1., 4); s = B.brus(q * [3.4, 3.4, 1.], 1., 3); return g, s
def tra(k, f, fig):
    B = _B(); P, c, N = _ett(k, f); _a(k, f); ip = k['ip'][f]; q = k['Q'][ip]; box = k['TY'][ip] == 3; L = q[:, 3:6]; e = np.argmax(np.where(box[:, None], L, 0), 1); M = q[:, 7:16].reshape(-1, 3, 3); d = np.einsum('nij,nj->ni', M, P - q[:, :3]); a2, l2, v2, r2, _ = _lang(k, f); i = np.arange(len(P)); l = np.where(box, d[i, e], l2); u = np.where(box, d[i, (e + 1) % 3], np.cos(v2) * r2); w = np.where(box, d[i, (e + 2) % 3], np.sin(v2) * r2); o = ip * 1.7; g = B.brus(np.c_[u * 16 + o, w * 16, l * 1.6], 1., 4); s = B.brus(np.c_[u * 70 + o, w * 70, l * 4], 1., 2); ton = ((np.sin(ip * 91.7) * 43758.5) % 1. - .5) * .22; return c * np.clip(1 + .30 * g + .16 * s + ton, .4, 1.5)[:, None], .0030 * g + .0018 * s, .62 + .08 * s
def stock(k, f, fig): # rund stock med bark i ränder och ljus ände med årsringar
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a, l, v, r, ip = _lang(k, f); g, s = _ved(P, a, l, v, r, B); kv = np.exp(-(((l - .7 - (ip % 5) * .23) / .05) ** 2 + ((np.cos(v) - .4) / .22) ** 2)); and_ = np.abs((N * a).sum(1)) > .8; ring = np.sin(r * 210 + 1.5 * B.brus(P, 9)); c = c * np.clip(1 + .34 * g + .18 * s - .4 * kv, .3, 1.5)[:, None]; c = np.where(and_[:, None], B.lin('#e6bd80') * (1 + .16 * ring)[:, None], c); return c, np.where(and_, .0012 * ring, .008 * g + .003 * s - .006 * kv), .7 + .08 * s
def kvist(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); a, l, v, r, ip = _lang(k, f); q = np.c_[np.cos(v) * 2.4 + ip * 1.3, np.sin(v) * 2.4, l * 9]; g = B.brus(q, 1., 3); ton = ((np.sin(ip * 12.9898) * 43758.5) % 1. - .5) * .34; djup = B.steg(.0, .03, k['D3'][f]); return c * np.clip(1 + .3 * g + ton, .4, 1.5)[:, None] * (.62 + .38 * djup)[:, None], .0045 * g, .74 + .06 * g
def gras2(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 2.2, 3); s = B.brus(P * [26, 9, 26], 1., 2); fl = B.steg(.22, .42, B.brus(P + 4, 7, 2)); c = B.mix(c, B.lin('#a8d84c'), np.clip(.35 + .9 * g, 0, 1) * .55); c = B.mix(c, B.lin('#3f8f2a'), B.steg(.05, -.12, P[:, 1]) * .6); return c * np.clip(1 + .30 * s - .10 * fl, .45, 1.5)[:, None], .010 * s + .006 * g, .78 + .05 * s
def sand2(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 3, 3); s = B.brus(P, 90, 2); vat = B.steg(-.06, -.17, P[:, 1]); c = B.mix(c, B.lin('#b98f57'), vat * .62); return c * (1 + .07 * g + .09 * s)[:, None], .0022 * s + .004 * g, .86 - .42 * vat
def lavasten(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f, .02); g = B.brus(P, 6, 4); s = B.brus(P, 30, 3); d = np.abs(B.brus(P + 3, 3.4, 2)); v = B.steg(.075, .012, d); h = B.steg(.20, .02, d) * .5; c = c * (1 + .3 * g + .22 * s)[:, None]; c = B.mix(c, np.array([.95, .20, .03]), h); c = B.mix(c, np.array([1., .62, .12]), v); return c, .010 * s + .006 * g - .012 * v, .82 - .4 * v
def halm(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); a, l, v, r, ip = _lang(k, f); g = B.brus(np.c_[np.cos(v) * 3 + ip, np.sin(v) * 3, l * 5], 1., 2); ton = ((np.sin(ip * 7.13) * 43758.5) % 1. - .5) * .3; return c * np.clip(1 + .22 * g + ton, .5, 1.4)[:, None] * (.6 + .4 * B.steg(.0, .025, k['D3'][f]))[:, None], .002 * g, .6 + .05 * g
def lack(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 5, 3); s = B.brus(P, 60, 2); kant = B.steg(.02, .0, k['D2'][f]); return c * (1 + .06 * g - .10 * kant)[:, None], .0006 * g + .0002 * s, .20 + .05 * np.abs(g)
def skinn2(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 4, 4); r = np.hypot(P[:, 0], P[:, 2]); sl = B.steg(.42, .1, r); return c * (1 + .08 * g - .07 * sl)[:, None] * [1, .98, .93], .0008 * B.brus(P, 50, 2), .5 + .06 * g
def rep(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); a, l, v, r, ip = _lang(k, f); s = np.cos(v * 2 + l * 170); return c * (.78 + .22 * s)[:, None], .004 * s, np.full(len(P), .85)
def papp(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); s = B.brus(P, 34, 4); g = B.brus(P, 6, 3); fl = B.steg(.5, .62, B.brus(P + 6, 46)); return c * (1 + .10 * s + .08 * g - .14 * fl)[:, None], .0050 * s, np.full(len(P), .95)
def porslin(k, f, fig): _a(k, f); return k['c'][f], np.zeros(f.sum()), np.full(f.sum(), .12)
def fondant(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); s = B.brus(P, 9, 3); return c * (1 + .05 * s)[:, None], .0014 * s, .46 + .05 * s
def gradde(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); s = B.brus(P, 8, 3); return c * (1 + .03 * s)[:, None], .0030 * s, .34 + .06 * s
def bar(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); q = k['Q'][k['ip'][f]]; d = (P - q[:, :3]) / q[:, 3:6]; a = np.arctan2(d[:, 0], d[:, 2]) / 6.283 * 9; v = np.arccos(np.clip(d[:, 1], -1, 1)) / 3.1416 * 6; a = a + .5 * (np.floor(v) % 2); fr = B.steg(.24, .12, np.hypot(a - np.floor(a) - .5, (v - np.floor(v) - .5) * 1.1)); return B.mix(c, B.lin('#ffe08a'), fr * .9), -.004 * fr, np.full(len(P), .2)
SORTER.update(lavasten=lavasten, gras2=gras2, sand2=sand2, filt2=filt2, fluff=fluff, stick2=stick2, garn=garn, duk2=duk2, keps=keps, skarm=skarm, papphatt=papphatt, lader=lader, band=band, guld=guld, metall2=metall2, ben=ben, stjarntyg=stjarntyg, parla=parla, adelsten=adelsten, glas=glas, sidenband=sidenband, sammet=sammet, jord=jord, sten=sten, tra=tra, stock=stock, kvist=kvist, halm=halm, lack=lack, skinn2=skinn2, rep=rep, papp=papp, porslin=porslin, fondant=fondant, gradde=gradde, bar=bar)
NYA = ['lavasten', 'gras2', 'sand2', 'filt2', 'fluff', 'stick2', 'garn', 'duk2', 'keps', 'skarm', 'papphatt', 'band', 'guld', 'metall2', 'ben', 'stjarntyg', 'parla', 'adelsten', 'glas', 'sidenband', 'sammet', 'jord', 'kvist', 'lack', 'skinn2', 'rep', 'stock', 'papp', 'porslin', 'fondant', 'gradde', 'bar', 'plast2']
def _pl(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 14, 3); return c * (1 + .04 * g)[:, None], .0006 * g, .22 + .06 * g
def _sl(k, f, fig): _a(k, f); return k['c'][f], np.zeros(f.sum()), np.full(f.sum(), .6)
SORTER['plast2'] = _pl; SORTER['slat2'] = _sl; NYA.append('slat2')
KLADER = dict(tomteluva=12000, halsduk=9000, keps=8000, partyhatt=9000, cowboy=9000, pirathatt=9000, trollhatt=9000, krona=11000, solglas=6000, medalj=7000, mantel=10000, rygga=9000)
for id, n in KLADER.items(): FIG['ting-' + id] = dict(skala=.6, tri=n, S=768, skara=.3, kn=78)
for id, n in dict(hog=5000, rede=12000, korg=10000, trumma=9000, flotte=9000, steg=1400, kartong=5000, tarta=14000, kanon=10000, maskin=10000, lok=12000, vagn=8000, krokU=6000, krokO=9000, disk=8000, bagge=7000).items(): FIG['ting-' + id] = dict(skala=.9, tri=n, S=768, skara=.3, kn=78)
for id, n in dict(raket=9000, gruvvagn=9000, klump=3600, meteor=2600, komet=2800).items(): FIG['ting-' + id] = dict(skala=.9, tri=n, S=768 if n > 5000 else 512, skara=.3, kn=78)
FIG['ting-holme'] = dict(skala=.9, tri=7000, S=768, skara=.3, kn=78); FIG['ting-steg'].update(S=512); FIG['ting-hog']['S'] = 512

def ogat(k, f, fig): # målat öga med iris, pupill och glimt
    B = _B(); P, c, N = _ett(k, f); _a(k, f); q = k['Q'][k['ip'][f]]; d = (P - q[:, :3]) / q[:, 3:6]; d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; s = np.sign(q[:, 2] if fig.get('oga_ax', 0) == 0 else q[:, 0]); g = np.c_[np.full(len(P), .80), np.full(len(P), .12), s * .58] if fig.get('oga_ax', 0) == 0 else np.c_[-s * .10, np.full(len(P), -.04), np.ones(len(P))]
    g /= np.linalg.norm(g, axis=1)[:, None]; a = np.arccos(np.clip((d * g).sum(1), -1, 1)); up = np.array([0, 1., 0]); r = np.cross(g, up); r /= np.linalg.norm(r, axis=1)[:, None]; u = np.cross(r, g); x, y = (d * r).sum(1), (d * u).sum(1); v = np.arctan2(y, x); iris = B.lin(fig.get('iris', '#e8a51c')); fi = .5 + .2 * np.sin(v * 23 + 2 * np.sin(v * 7)) + .15 * np.sin(v * 41 + 1.3); ro = a / .74
    ic = iris * (.45 + .95 * fi)[:, None] * (1.15 - .5 * y)[:, None]; ic = B.mix(ic, iris * .16, B.steg(.78, 1., ro)); ic = B.mix(np.array([.006, .004, .008]), ic, B.steg(.52, .56, ro)); c = B.mix(ic, [.93, .92, .9], B.steg(.98, 1.03, ro)); c = c * (1 - .35 * B.steg(.1, .9, y))[:, None]; gl = np.maximum(B.steg(.21, .17, np.hypot(x + .24, y - .32)), .8 * B.steg(.10, .07, np.hypot(x - .26, y + .28))) * ((d * g).sum(1) > 0); return B.mix(c, [1, 1, 1], gl), np.zeros(len(P)), np.full(len(P), .10)
def _hud(k, f, fig):
    from sorter import hud; r = hud(k, f, fig); return r
SORTER['ogat'] = ogat; NYA.append('ogat')
def _krok(k, f, Q, P, N, c, B): # ljus undersida och mörka fläckar på ryggen
    c = B.mix(c, B.lin('#d6eaa4'), B.steg(-.15, -.75, N[:, 1]) * .85); g = B.brus(Q, 2.6, 2); return c * (1 - .28 * B.steg(.12, .3, g) * B.steg(-.1, .4, N[:, 1]))[:, None]
FIG['ting-krokU'].update(mal=_krok, fjall=.075, amp=.2); FIG['ting-krokO'].update(mal=_krok, fjall=.075, amp=.2); FIG['ting-bagge'].update(oga_ax=1, iris='#4a7bd8')
