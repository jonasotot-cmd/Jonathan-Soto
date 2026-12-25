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

# ---------- Djuren som man räknar ----------
def ull(k, f, fig): # tät, krullig ull
    B = _B(); P, c, N = _ett(k, f); _a(k, f); q = P + .012 * np.c_[B.brus(P + 3, 22, 2), B.brus(P + 7, 22, 2), B.brus(P + 11, 22, 2)]; s = B.brus(q, 30, 2); t = B.brus(q + 4, 78, 2); lk = 1 - np.abs(s) ** .6; return c * np.clip(.95 + .06 * s - .10 * lk + .03 * t, .5, 1.02)[:, None] * [1., .985, .955], .0085 * (1 - lk) + .0024 * t, np.full(len(P), .95)
def mjuk(k, f, fig): # kort, len päls eller gummi med mjuka skiftningar
    B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 5, 3); s = B.brus(P, 120, 2); ner = B.steg(.2, -.9, N[:, 1]); return c * (1 + .07 * g + .035 * s - .08 * ner)[:, None], .0011 * s, .50 + .05 * g
def dun(k, f, fig): # små täta fjädrar
    B = _B(); P, c, N = _ett(k, f); _a(k, f); s = B.brus(P * [1, .34, 1], 62, 2); g = B.brus(P, 5, 3); return c * (1 + .12 * s + .08 * g)[:, None], .0022 * s, .55 + .06 * g
def _tegel(y, az, m, b=1.5): # fjädrar och fjäll som överlappar som takpannor: höjd, skugga under kanten och egen ton
    n = np.floor(y); s = y - n
    def u_(n): M = np.maximum(m(n), 3); x = az * M + .5 * (n % 2); return x - np.floor(x) - .5, np.floor(x) % M
    u0, i0 = u_(n); u1, i1 = u_(n + 1); u2, _ = u_(n - 1); e0 = 1 - b * u0 * u0; e1 = 1 - b * u1 * u1; e2 = 1 - b * u2 * u2; inne = s < e0; h = np.where(inne, .3 + .7 * s / e0, .3 + .7 * (s - 1) / e1); p = np.where(inne, s + 1 - e2, s - e0); ton = (np.sin((n + ~inne) * 12.9 + np.where(inne, i0, i1) * 78.2) * 43758.5) % 1. - .5; return h, np.exp(-np.maximum(p, 0) / .11), ton, np.where(inne, u0, u1)
def fjader(k, f, fig): # fjädrar från halsen och bakåt; små dun på huvudet
    B = _B(); P, c, N = _ett(k, f); _a(k, f); y0, z0, yh = fig.get('hals', (.80, .22, .95)); q = P - np.array([0, y0, z0]); up = np.array([0, .976, -.22]); d = fig.get('fj', .070); r = np.linalg.norm(q, axis=1); az = np.arctan2(q[:, 0], q @ up) / 6.283; h, sk, ton, u = _tegel(r / d + .10 * B.brus(P, 9), az, lambda n: np.round(6.283 * np.clip(n * d * .82, .05, .25) / (d * 1.05))); s = B.brus(P * [3, 1, 1], 60, 2); skaft = B.steg(.07, .0, np.abs(u))
    hu = B.steg(yh - .06, yh + .04, P[:, 1]); sd = B.brus(P * [1, .4, 1], 70, 2); c1 = c * np.clip(1 + .14 * ton - .30 * sk + .05 * s + .05 * skaft, .4, 1.3)[:, None]; c2 = c * (1 + .11 * sd)[:, None]; return B.mix(c1, c2, hu), (.0058 * h + .0008 * s) * (1 - hu) + .0018 * sd * hu, .56 + .04 * s
def fiskfjall(k, f, fig): # fiskfjäll i jämna rader, slätt på huvudet
    B = _B(); P, c, N = _ett(k, f); _a(k, f); d = .088; az = np.arctan2(P[:, 2], P[:, 1]) / 6.283; h, sk, ton, u = _tegel((.75 - P[:, 0]) / d, az, lambda n: np.full(n.shape, 18.)); hu = B.steg(.26, .38, P[:, 0]); g = B.brus(P, 5, 2); rygg = B.steg(.1, .42, P[:, 1]); c = B.mix(c, c * [1., .72, .55], rygg * .6); return c * np.clip(1 + (.16 * ton - .30 * sk + .10 * h) * (1 - hu) + .05 * g, .4, 1.3)[:, None], .0060 * h * (1 - hu), .30 + .06 * g
def stjart(k, f, fig): # långa stjärtfjädrar med skaft och fina strån
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a, l, v, r, ip = _lang(k, f); s = B.brus(np.c_[np.cos(v) * 5 + ip * .7, np.sin(v) * 5, l * 5 + np.abs(np.sin(v)) * 3], 1.6, 3); sk = np.exp(-(np.abs(P[:, 0] - k['Q'][k['ip'][f]][:, 0]) / .010) ** 2) * (N[:, 0] ** 2 < .3); g = B.brus(P, 7, 2); c = c * (1 + .20 * s + .10 * g)[:, None]; return B.mix(c, c * 1.5 + .02, sk * .5), .0026 * s + .0022 * sk, .40 + .06 * s
def vat(k, f, fig): # slät och blank, som en delfin
    B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 4, 3); s = B.brus(P * [.4, 1, 1], 40, 2); ner = B.steg(.5, -.2, N[:, 1]); return c * (1 + .06 * g - .04 * ner + .02 * s)[:, None], .0005 * s, .24 + .05 * np.abs(g)
def fenan(k, f, fig): # fenor med strålar
    B = _B(); P, c, N = _ett(k, f); _a(k, f); q = k['Q'][k['ip'][f]]; M = q[:, 6:15].reshape(-1, 3, 3) if q.shape[1] > 14 else None; e = k['TY'][k['ip'][f]]; d = P - q[:, :3]; a = np.arctan2(d[:, 1], d[:, 0] + .28 * np.sign(d[:, 0] + 1e-9)); s = np.sin(a * 26); g = B.brus(P, 9, 2); return c * (1 + .13 * s + .08 * g)[:, None], .0034 * s, .38 + .04 * g
def gummib(k, f, fig): # blank ballong
    B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 3, 2); topp = B.steg(.6, 1.75, P[:, 1]); return c * (.90 + .10 * topp + .015 * g)[:, None], np.zeros(len(P)), np.full(len(P), .13)
def appelskal(k, f, fig): # rött skal med gulgrönt vid stjälken och små runda prickar
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a = np.arctan2(P[:, 0], P[:, 2]); r = np.hypot(P[:, 0], P[:, 2]); s = B.brus(np.c_[np.sin(a) * 9, P[:, 1] * 1.2, np.cos(a) * 9], 1.6, 3); g = B.brus(P, 3, 2); topp = B.steg(.26, .05, r + .06 * s) * (P[:, 1] > .5); sida = B.steg(.25, .75, g) * .55; c = c * (1 + .16 * s)[:, None]; c = B.mix(c, B.lin('#ffb52e'), np.clip(sida * (.6 + .6 * s), 0, .7)); c = B.mix(c, B.lin('#c8d84a'), topp * .85); pr = B.steg(.115, .075, _stjarnor(P, B, 13.)); return B.mix(c, [1, .80, .45], pr * .5), .0006 * s, .20 + .05 * np.abs(s)
def blad(k, f, fig): # blad med mittnerv
    B = _B(); P, c, N = _ett(k, f); _a(k, f); q = k['Q'][k['ip'][f]]; d = P - q[:, :3]; z = np.abs(d[:, 2]); n = B.steg(.010, .002, z); a = np.sin((np.hypot(d[:, 0], d[:, 1]) * np.sign(d[:, 0]) - z * .9) * 130); g = B.brus(P, 12, 2); return c * (1 + .16 * n + .07 * a + .1 * g)[:, None], .0016 * a - .003 * n, .42 + 0 * g
def lakan(k, f, fig): # tunt tyg med mjuka veck
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a = np.arctan2(P[:, 0], P[:, 2]); v = B.steg(.62, .1, P[:, 1]); w = np.cos(a * 9 + 1.2 * B.brus(P, 3)) * v; s = np.sin(P[:, 0] * 520) * np.sin(P[:, 1] * 520); g = B.brus(P, 6, 3); return c * (1 + .03 * g + .012 * s - .05 * np.maximum(-w, 0))[:, None] * (1 - .16 * v[:, None] * [1., .92, .45]), .004 * w + .0007 * s, .62 + .04 * g
def pumpskal(k, f, fig): # randigt skal med små vårtor
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a = np.arctan2(P[:, 0], P[:, 2]); s = B.brus(np.c_[np.sin(a) * 7, P[:, 1] * 1.6, np.cos(a) * 7], 2.6, 3); t = B.brus(P, 46, 2); fara = B.steg(.55, .97, np.abs(np.sin(a * 5.5))); g = B.steg(.55, .80, B.brus(P + 5, 30)); c = c * (1 + .16 * s - .10 * (1 - fara) * 0 + .05 * t)[:, None]; c = B.mix(c, B.lin('#ffb347'), g * .35 + B.steg(.6, .8, P[:, 1]) * .25); return c, .0016 * t + .002 * g + .0022 * s, .34 + .08 * np.abs(t)
SORTER.update(ull=ull, mjuk=mjuk, dun=dun, fjader=fjader, lakan=lakan, pumpskal=pumpskal, stjart=stjart, vat=vat, fenan=fenan, gummib=gummib, appelskal=appelskal, blad=blad, fiskfjall=fiskfjall); NYA += ['ull', 'mjuk', 'dun', 'fjader', 'lakan', 'pumpskal', 'stjart', 'vat', 'fenan', 'gummib', 'appelskal', 'blad', 'fiskfjall']
for id, n in dict(far=4200, tupp=4600, gris=3600, pingvin=3200, spoke=3400, pumpa=3600, anka=3600, sal=3200, hona=4200, kyckling=3000, dinounge=3800, delfin=3600, fisk=3200, ufo=5200, ballong=1500, apple=1500, larv=3800, hacka=1800).items(): FIG['ting-' + id] = dict(skala=.7, tri=n, S=512, skara=.3, kn=80, kf=88)
FIG['ting-anka'].update(hals=(.60, .25, .68), fj=.060); FIG['ting-hona'].update(hals=(.72, .20, .84)); FIG['ting-tupp'].update(hals=(.80, .22, .96)); FIG['ting-fisk'].update(fjall=.085, amp=.16, ton=.12, S=640); FIG['ting-dinounge'].update(fjall=.075, plat=.09, amp=.18); FIG['ting-delfin'].update(S=640)

# ---------- Sakerna på stoppen i kartorna ----------
def kex(k, f, fig): # gräddat bröd eller kaka: knottrigt, mörkare i kanten
    B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 6, 3); s = B.brus(P, 26, 3); t = B.brus(P, 70, 2); spr = B.steg(.055, .0, np.abs(B.brus(P + 3, 7, 2))) * B.steg(.2, .7, N[:, 2]); sida = B.steg(.75, .15, np.abs(N[:, 2])); c = c * (1 + .12 * g + .10 * s + .05 * t)[:, None]; c = B.mix(c, c * [.80, .62, .42], np.clip(sida * .55 + spr * .5, 0, .8)); return c, .0055 * s + .0018 * t - .0045 * spr, .72 + .08 * s
def choklad(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 14, 2); return c * (1 + .12 * g)[:, None], .0010 * g, .30 + .06 * g
def glasyr(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 5, 2); return c * (1 + .05 * g)[:, None], .0014 * g, .17 + .03 * np.abs(g)
def isyta(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 9, 3); s = B.steg(.5, .8, B.brus(P, 90)); c = B.mix(c, [1, 1, 1], np.clip(.25 + .5 * g, 0, 1) * .5); return B.mix(c, [1, 1, 1], s * .5), .0018 * g + .0010 * s, .16 + .1 * np.abs(g)
def schack(k, f, fig): # rutig målflagga
    B = _B(); P, c, N = _ett(k, f); _a(k, f); u, v = (P[:, 0] + .445) / .1235, (P[:, 1] - .59) / .1235; r = (np.floor(u) + np.floor(v)) % 2 > .5; c = np.where(r[:, None], B.lin('#23203a'), B.lin('#ffffff')); t = np.sin(P[:, 0] * 620) * np.sin(P[:, 1] * 620); return c * (1 + .04 * t)[:, None], .0007 * t, .62 + 0 * t
def klubbspiral(k, f, fig): # godisklubba med snurrade ränder
    B = _B(); P, c, N = _ett(k, f); _a(k, f); x, y = P[:, 0], P[:, 1] - .84; r = np.hypot(x, y); a = np.arctan2(y, x) / 6.283; s = (a * 6 + r * 5.2) % 3.; F = np.array([B.lin(q) for q in ('#ff4f9c', '#ffffff', '#ffb52e')]); i = np.floor(s).astype(int) % 3; t = s - np.floor(s); e = B.steg(.0, .08, t); c = B.mix(F[(i + 2) % 3], F[i], e); g = np.minimum(t, 1 - t); return c, .0022 * B.steg(0, .2, g), np.full(len(P), .13)
def sidenband2(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); s = np.sin(P[:, 0] * 260); return c * (1 + .05 * s)[:, None], .0008 * s, np.full(len(P), .34)
def sidor(k, f, fig): # boksidor: rader med låtsastext framtill, tunna blad på kanten
    B = _B(); P, c, N = _ett(k, f); _a(k, f); q = k['Q'][k['ip'][f]]; M = q[:, 7:16].reshape(-1, 3, 3); d = np.einsum('nij,nj->ni', M, P - q[:, :3]); L = q[:, 3:6]; fram = B.steg(.2, .7, np.einsum('nij,nj->ni', M, N)[:, 2]); u, v = d[:, 0] / L[:, 0], d[:, 1] / L[:, 1]; ho = q[:, 0] > 0; rad = (v * 5.2) % 1.; txt = B.steg(.30, .36, rad) * B.steg(.66, .60, rad) * B.steg(.76, .72, np.abs(u)) * (np.abs(v) < .80) * np.where(ho, v < -.18, True); ord_ = B.steg(.02, .06, np.abs(((u * 3.1 + np.floor(v * 5.2) * .37) % 1.) - .5)); kant = np.sin(d[:, 2] * 900) * (1 - fram); c = B.mix(c, B.lin('#7c86ad'), txt * ord_ * fram * .9); return c * (1 + .12 * kant)[:, None], .0010 * kant, np.full(len(P), .75)
SORTER.update(kex=kex, choklad=choklad, glasyr=glasyr, isyta=isyta, schack=schack, klubbspiral=klubbspiral, sidenband2=sidenband2, sidor=sidor); NYA += ['kex', 'choklad', 'glasyr', 'isyta', 'schack', 'klubbspiral', 'sidenband2', 'sidor']
for id, n in {'hatt': 4600, 'kaka': 2600, 'not': 1800, 'ben': 1400, 'sno': 2800, 'flagga': 2200, 'klubba': 1800, 'munk': 3600, 'bok': 1800, 'lampa': 2600, 'tavla': 2200, 'las': 1600}.items(): FIG['ting-' + id] = dict(skala=.7, tri=n, S=512, skara=.3, kn=80, kf=88)

# ---------- Sakerna som orden betyder ----------
def _brus1(n): return ((np.sin(n * 127.1 + 3.7) * 43758.5) % 1.) - .5
def brador(k, f, fig): # stående träpanel
    B = _B(); P, c, N = _ett(k, f); _a(k, f); u = np.where(np.abs(N[:, 0]) > .6, P[:, 2], P[:, 0]) / .082 + .37; i = np.floor(u); s = u - i; sp = B.steg(.11, .02, np.minimum(s, 1 - s)); g = B.brus(np.c_[P[:, 0] * 26, P[:, 1] * 2.2, P[:, 2] * 26], 1., 3); return c * np.clip(1 + .16 * g + .16 * _brus1(i) - .42 * sp, .3, 1.4)[:, None], .0016 * g - .0055 * sp, .62 + .06 * g
def tegel(k, f, fig): # takpannor i rader
    B = _B(); P, c, N = _ett(k, f); _a(k, f); h, w = .072, .088; y = P[:, 1] / h; n = np.floor(y); s = y - n; u = np.where(np.abs(N[:, 2]) > .75, P[:, 0], P[:, 2]) / w + .5 * (n % 2); i = np.floor(u); t = u - i - .5; b = B.steg(.26, .0, s) ; sp = B.steg(.42, .5, np.abs(t)); ton = _brus1(n * 7.3 + i * 3.1); g = B.brus(P, 24, 3); return c * np.clip(1 + .34 * ton + .14 * g - .40 * b - .25 * sp, .3, 1.5)[:, None], .0060 * (1 - b) * (1 - 2.2 * t * t) - .003 * sp + .0010 * g, .62 + .08 * g
def lovyta(k, f, fig): # löv med mittnerv och sidonerver
    B = _B(); P, c, N = _ett(k, f); _a(k, f); x = np.abs(P[:, 0]); y = P[:, 1]; m = B.steg(.020, .006, x); t = (y - x * .85 - .9 * x * x) / .118; q = np.abs(t - np.floor(t) - .5) * .118; v = B.steg(.012, .002, q) * B.steg(.31, .20, x); g = B.brus(P, 5, 3); bukt = np.cos((t - np.floor(t) - .5) * 6.283); c = c * (1 + .16 * g + .06 * bukt)[:, None]; c = B.mix(c, B.lin('#a8dc5a'), np.clip(m + .62 * v, 0, 1) * .8); c = B.mix(c, B.lin('#8fd04a'), B.steg(.15, .33, x) * .35); return c, .0050 * bukt * B.steg(.0, .06, x) - .0035 * np.maximum(m, v), .42 + .05 * g
def valbuk(k, f, fig): # ljus buk med fåror
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a = np.arctan2(P[:, 2], -(P[:, 1] - .42)); s = np.sin(a * 26); fr = B.steg(.55, 1., s); return c * (1 - .20 * fr)[:, None], -.0045 * fr, .34 + 0 * s
def vag(k, f, fig): # klart vatten med ljusa stråk och skum längs kanten
    B = _B(); P, c, N = _ett(k, f); _a(k, f); q = P + .05 * np.c_[B.brus(P + 3, 5, 2), 0 * P[:, 1], B.brus(P + 8, 5, 2)]; r = 1 - np.abs(B.brus(q, 5.5, 2)) * 5; l = B.steg(.55, .95, r); s = B.brus(P * [1, .4, 1], 12, 2); up = B.steg(.2, .7, N[:, 1]); c = B.mix(c * [.62, .80, .95], c, .4 + .6 * up); c = B.mix(c, [.86, .98, 1.], l * .62 * up); return c, .0045 * s + .0022 * l, .16 + .05 * np.abs(s)
def palmstam(k, f, fig): # palmstam med ringar
    B = _B(); P, c, N = _ett(k, f); _a(k, f); y = P[:, 1] / .058 + .12 * B.brus(P, 6); s = y - np.floor(y); r = B.steg(.30, .0, s); g = B.brus(P * [1, .4, 1], 24, 3); ton = _brus1(np.floor(y)); return c * np.clip(1 + .18 * g + .22 * ton - .42 * r, .35, 1.4)[:, None], .0075 * s - .004 * r + .0018 * g, .78 + .05 * g
def rakskal(k, f, fig): # blankt skal med ljusa prickar
    B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 5, 3); pr = B.steg(.42, .62, B.brus(P + 4, 26)); return B.mix(c * (1 + .10 * g)[:, None], [1, .86, .76], pr * .35), .0008 * g, .24 + .06 * np.abs(g)
SORTER.update(brador=brador, tegel=tegel, lovyta=lovyta, valbuk=valbuk, vag=vag, palmstam=palmstam, rakskal=rakskal); NYA += ['brador', 'tegel', 'lovyta', 'valbuk', 'vag', 'palmstam', 'rakskal']
ORDTRI = dict(sol=2600, ros=4600, ko=4600, bi=4200, mus=3800, hus=4200, lov=1200, val=3400, haj=3400, bat=3200, o=4600, raka=4200)
for id, n in ORDTRI.items(): FIG['ting-' + id] = dict(skala=.7, tri=n, S=512, skara=.3, kn=80, kf=88)

def bipals(k, f, fig): # gul och svartrandig päls
    B = _B(); P, c, N = _ett(k, f); _a(k, f); z = P[:, 2] + .012 * B.brus(P, 9, 2); r = np.zeros(len(P))
    for m in (-.06, -.24, -.42): r = np.maximum(r, B.steg(.056, .040, np.abs(z - m)))
    c = B.mix(c, B.lin('#33232a'), r); s = B.brus(P * [1, 1, .34], 62, 2); g = B.brus(P, 5, 3); return c * (1 + .12 * s + .08 * g)[:, None], .0022 * s, .56 + .06 * g
def laga(k, f, fig): # eldslåga: ljusare nertill
    B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P * [1, .4, 1], 6, 3); y = B.steg(.95, .05, P[:, 1] + .12 * g); c = B.mix(c, c * [1.25, 1.9, 1.3], .55 * y); c = B.mix(c, B.lin('#e02a1a'), B.steg(.75, 1.25, P[:, 1]) * .5); return c * (1 + .08 * g)[:, None], .0015 * g, .32 + .05 * g
def aggskal(k, f, fig): # gräddvitt ägg med runda gröna fläckar, som ett dinoägg
    B = _B(); P, c, N = _ett(k, f); _a(k, f); d = np.full(len(P), 9.); e = np.full(len(P), 9.)
    for i in range(19):
        y = 1 - 2 * (i + .5) / 19; q = np.sqrt(1 - y * y); a = i * 2.39996 + .5; R = (.115, .070, .095, .055)[i % 4]; p = np.array([np.sin(a) * q * .40, .62 + y * .56, np.cos(a) * q * .40]); h = np.linalg.norm(P - p, axis=1) / R; d = np.minimum(d, h)
    s = B.brus(P, 60, 2); g = B.brus(P, 7, 2); pr = B.steg(1.32, 1.24, d + .10 * g); kant = B.steg(1.0, 1.25, d + .10 * g); return B.mix(c * (1 + .03 * s)[:, None], B.lin('#5cc06a') * (1 - .25 * kant + .05 * s)[:, None], pr), .0007 * s + .0012 * pr, .34 + .03 * s
def ormskinn(k, f, fig): # orm med ljus mage och gula fläckar på ryggen
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a, l, v, r, ip = _lang(k, f); L = l + .0; up = N[:, 1]; q = np.abs(((np.arctan2(P[:, 0], P[:, 2]) * 2.6 + P[:, 1] * 3) % 1.) - .5); fl = B.steg(.20, .14, q) * B.steg(.35, .62, up); c = B.mix(c, B.lin('#ffe04d'), fl); c = B.mix(c, B.lin('#e4f2a4'), B.steg(-.15, -.6, up)); s = B.brus(P, 60, 2); g = B.brus(P, 6, 2); return c * (1 + .06 * g + .05 * s)[:, None], .0016 * s, .36 + .05 * g
def berg2(k, f, fig): # vulkanens sidor med fåror neråt
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a = np.arctan2(P[:, 0], P[:, 2]); g = B.brus(np.c_[np.sin(a) * 3.4, P[:, 1] * .9, np.cos(a) * 3.4], 1.8, 4); s = B.brus(P, 22, 3); c = B.mix(c, B.lin('#a87a72'), B.steg(-.05, .30, g) * .55); c = B.mix(c, B.lin('#48303f'), B.steg(.0, -.26, g) * .6); return c * (1 + .20 * s)[:, None], .020 * g + .006 * s, .80 + .05 * s
def lava2(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P * [1, .4, 1], 9, 3); c = B.mix(c, B.lin('#ffd23e'), B.steg(.0, .30, g) * .75); return c * (1.25 + .1 * g)[:, None], .003 * g, .30 + .06 * g
def isbit(k, f, fig): # klar isbit med sprickor och bubblor
    B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 3.2, 3); d = np.abs(B.brus(P + 5, 3.6, 2)); sp = B.steg(.030, .004, d); b = B.steg(.52, .66, B.brus(P + 9, 22)); k2 = B.steg(.045, .0, k['D2'][f]) if 'D2' in k else 0 * g; c = B.mix(c, B.lin('#e9f8ff'), np.clip(.30 + .9 * g, 0, 1) * .75); c = B.mix(c, [1, 1, 1], np.clip(.55 * sp + .5 * b, 0, 1)); return c, .0016 * g - .0016 * sp, .10 + .05 * np.abs(g)
def barr(k, f, fig): # granbarr
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a = np.arctan2(P[:, 0], P[:, 2]); s = B.brus(np.c_[np.sin(a) * 15, P[:, 1] * 9, np.cos(a) * 15], 1.6, 3); t = B.brus(P * [1, .3, 1], 46, 2); return c * np.clip(1 + .34 * s + .26 * t, .4, 1.6)[:, None], .009 * s + .004 * t, .74 + .05 * t
def taltduk(k, f, fig): # tältduk med ljusa ränder och sömmar
    B = _B(); P, c, N = _ett(k, f); _a(k, f); z = P[:, 2] / .26; s = z - np.floor(z); r = B.steg(.46, .50, s) * B.steg(1., .96, s); t = np.sin(P[:, 0] * 560) * np.sin(P[:, 2] * 560); g = B.brus(P, 5, 3); c = B.mix(c, B.lin('#ffd23e'), r * (np.abs(N[:, 2]) < .7)); return c * (1 + .06 * g + .03 * t)[:, None], .003 * g + .0006 * t, .60 + .04 * g
def garn2(k, f, fig): # stickad vante, maskor i rader
    B = _B(); P, c, N = _ett(k, f); _a(k, f); w, h = .046, .040; x = P[:, 0] / w; i = np.floor(x); s = x - i - .5; y = P[:, 1] / h + np.abs(s) * 1.5; j = np.floor(y); t = y - j - .5; m = np.clip(1 - (np.abs(s) - .24) ** 2 / .055 * .9 - (t / .5) ** 2 * .55, 0, 1); g = B.brus(P, 60, 2); return c * np.clip(.66 + .42 * m + .08 * g, .4, 1.3)[:, None], .0065 * m + .0008 * g, .86 + .03 * g
def mudd(k, f, fig): # ribbad mudd
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a = np.where(np.abs(N[:, 2]) > .5, P[:, 0], P[:, 2] + .4) / .062; s = np.abs(a - np.floor(a) - .5) * 2; y = P[:, 1] / .034 + s; m = B.steg(1., .35, s); r = np.abs(y - np.floor(y) - .5) * 2; g = B.brus(P, 60, 2); return c * np.clip(.64 + .36 * m - .08 * r + .05 * g, .4, 1.1)[:, None], .0085 * m + .0012 * (1 - r), .88 + .02 * g
def man(k, f, fig): # man och svans med strån
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a, l, v, r, ip = _lang(k, f); s = B.brus(np.c_[np.cos(v) * 7 + ip * .4, np.sin(v) * 7, P[:, 1] * 3 + P[:, 2] * 2], 1.5, 3); return c * np.clip(1 + .42 * s, .5, 1.7)[:, None], .0055 * s, .50 + .06 * s
def morotsyta(k, f, fig): # morot med ringar
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a = np.arctan2(P[:, 0], P[:, 2]); g = B.brus(np.c_[np.sin(a) * 1.2, P[:, 1] * 13, np.cos(a) * 1.2], 1., 3); r = B.steg(.26, .42, g); s = B.brus(P, 30, 2); return c * (1 + .07 * s - .22 * r)[:, None], -.0048 * r + .0010 * s, .46 + .05 * s
def dack(k, f, fig): # däck med mönster på slitbanan, slät sida
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a, l, v, r, ip = _lang(k, f); q = k['Q'][ip]; L = np.maximum(np.linalg.norm(q[:, 3:6] - q[:, :3], axis=1), .01); rr = np.clip(q[:, 6], .02, .2); z = P[:, 2] - q[:, 2]; bana = B.steg(.62, .30, np.abs(N[:, 2])); s = np.cos(6.283 * (l / L * 2 + np.abs(z) / rr * .55)); m = B.steg(-.15, .30, s) * bana; g = B.brus(P, 40, 2); kant = B.steg(.80, .92, np.abs(N[:, 2])); return c * (1 + .45 * m + .10 * g + .25 * kant)[:, None], rr * .11 * m + .0008 * g, .74 + .04 * g
SORTER.update(bipals=bipals, laga=laga, aggskal=aggskal, ormskinn=ormskinn, berg2=berg2, lava2=lava2, isbit=isbit, barr=barr, taltduk=taltduk, garn2=garn2, mudd=mudd, man=man, morotsyta=morotsyta, dack=dack); NYA += ['bipals', 'laga', 'aggskal', 'ormskinn', 'berg2', 'lava2', 'isbit', 'barr', 'taltduk', 'garn2', 'mudd', 'man', 'morotsyta', 'dack']
ORDTRI2 = dict(eld=2200, agg=1200, orm=4200, sten=1800, odla=4200, vulkan=4000, ren=4800, gran=5200, talt=2600, slade=3600, vante=2000, katt=4400, hund=4400, hast=4800, morot=3800, traktor=5600)
for id, n in ORDTRI2.items(): FIG['ting-' + id] = dict(skala=.7, tri=n, S=512, skara=.3, kn=80, kf=88)
FIG['ting-is'] = dict(skala=.7, tri=1200, S=512, skara=.3, kn=80, kf=88); FIG['ting-odla'].update(fjall=.05, amp=.12, ton=.10)

def granit(k, f, fig): # gråsten med prickar och slitna kanter
    B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 3.4, 4); s = B.brus(P, 26, 3); t = B.brus(P + 4, 95, 2); mork = B.steg(.42, .62, B.brus(P + 9, 52)); ljus = B.steg(.45, .62, B.brus(P + 17, 60)); moss = B.steg(.55, .90, N[:, 1] + .55 * g) * B.steg(.30, .48, P[:, 1]); c = c * (1 + .30 * g + .14 * s + .05 * t)[:, None]; c = B.mix(c, c * .52, mork * .6); c = B.mix(c, [.86, .84, .82], ljus * .45); c = B.mix(c, B.lin('#7fb648') * (1 + .45 * s)[:, None], moss * .9); return c, .013 * s + .010 * g + .0030 * t + .006 * moss, .80 + .06 * s
def vaffla(k, f, fig): # rutigt glasstrut
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a = np.arctan2(P[:, 0], P[:, 2]) / 6.283; u, v = a * 10 + P[:, 1] * 7.5, a * 10 - P[:, 1] * 7.5; d = np.minimum(np.abs(u - np.round(u)), np.abs(v - np.round(v))); r = B.steg(.20, .06, d); g = B.brus(P, 24, 3); return c * np.clip(.80 + .34 * r + .12 * g, .4, 1.35)[:, None], .0085 * r + .0010 * g, .62 + .05 * g
def kula(k, f, fig): # glasskula: krämig med små gropar
    B = _B(); P, c, N = _ett(k, f); _a(k, f); s = B.brus(P * [1, 2.2, 1], 15, 4); t = B.brus(P + 3, 44, 2); gr = B.steg(.34, .60, t); return c * (1 + .08 * s - .09 * gr)[:, None], .0062 * s - .0040 * gr, .42 + .06 * s
def paketet(k, f, fig): # saftpaket med våg och blank kartong
    B = _B(); P, c, N = _ett(k, f); _a(k, f); y = P[:, 1] + .022 * np.sin(P[:, 0] * 16 + 1.2 * P[:, 2] * 9); v = B.steg(.180, .186, y); c = B.mix(B.lin('#ff8a2b'), c, v); c = B.mix(c, [1, 1, .96], B.steg(.012, .008, np.abs(y - .190))); return c, np.zeros(len(P)), np.full(len(P), .26)
def sugror(k, f, fig): # randigt sugrör
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a, l, v, r, ip = _lang(k, f); s = (l * 11 + v / 6.283) % 1.; return B.mix(c, [1, 1, 1], B.steg(.48, .54, s) * B.steg(1., .94, s)), 0 * s, np.full(len(P), .28)
def bananskal(k, f, fig): # slätt bananskal med små bruna prickar och grönare topp
    B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 5, 3); s = B.brus(P * [1, .35, 1], 26, 2); pr = B.steg(.52, .66, B.brus(P + 3, 20)) * .6; c = B.mix(c, B.lin('#b9cc3a'), B.steg(.90, 1.10, P[:, 1]) * .65); c = B.mix(c * (1 + .07 * g + .05 * s)[:, None], B.lin('#8a5a22'), pr); return c, .0008 * s, .40 + .04 * g
def melonyta(k, f, fig): # vattenmelon: rött kött med kärnor, vit kant och randigt skal
    B = _B(); P, c, N = _ett(k, f); _a(k, f); x, y = P[:, 0], P[:, 1] - .92; R = np.sqrt((x / .66) ** 2 + (y / .72) ** 2); skal = np.abs(N[:, 2]) < .55; rand = (np.abs(P[:, 2]) < .14) & (R > .93); g = B.brus(P, 7, 3); s = B.brus(P, 34, 3); c1 = B.mix(c, B.lin('#ff6a6a'), np.clip(.35 + .8 * g, 0, 1) * .5) * (1 + .12 * s)[:, None]
    d = np.full(len(P), 9.)
    for Rk, n, f0 in ((.66, 9, .0), (.42, 6, .22), (.20, 3, .1)):
        for i in range(n):
            a = np.pi * (i + .5 + f0) / (n + .3) ; px, py = np.cos(a) * Rk * .66, -np.sin(a) * Rk * .72; u, w = x - px, y - py; ro, ta = u * np.cos(a) - w * np.sin(a), u * np.sin(a) + w * np.cos(a); d = np.minimum(d, np.hypot(ro / .034, ta / .020))
    k1 = B.steg(1.08, .92, d) * (np.abs(N[:, 2]) > .7); c1 = B.mix(c1, B.lin('#2a1a1c'), k1); c1 = B.mix(c1, [.98, .97, .86], B.steg(.845, .875, R)); c1 = B.mix(c1, B.lin('#8fd04a'), B.steg(.925, .945, R)); st = np.sin(np.arctan2(y, x) * 26 + 2.4 * B.brus(P, 7, 2) + 0 * x); gr = B.mix(np.tile(B.lin('#4fb03a'), (len(P), 1)), B.lin('#1f7a34'), B.steg(-.1, .35, st)); ut = B.steg(.955, .985, R) ; c1 = B.mix(c1, gr, ut); return c1, .0016 * s * (1 - ut) + .0030 * k1, np.where(ut > .5, .30, .42)
def karamell(k, f, fig): # randig karamell under blankt papper
    B = _B(); P, c, N = _ett(k, f); _a(k, f); r = .42; q = P - [0, .56, 0]; u = q[:, 0] * np.cos(r) + q[:, 1] * np.sin(r); w = -q[:, 0] * np.sin(r) + q[:, 1] * np.cos(r); a = np.arctan2(w, q[:, 2]) / 6.283; s = (u * 3.2 + a * 1.) % 1. * 2; t = s - np.floor(s); F = np.array([B.lin('#ff3f6c'), B.lin('#ffd23e')]); i = np.floor(s).astype(int) % 2; c = F[i]; g = B.brus(P, 9, 2); e = np.minimum(t, 1 - t); return c * (1 + .04 * g)[:, None], .0040 * B.steg(0, .16, e) + .0010 * g, .13 + .03 * np.abs(g)
def papper(k, f, fig): # blankt godispapper med veck
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a, l, v, r, ip = _lang(k, f); s = np.cos(v * 3); return c * (1 + .12 * s)[:, None], .0030 * s, np.full(len(P), .20)
def droppe(k, f, fig): # vattendroppe: mörkare upptill, ljus båge nertill
    B = _B(); P, c, N = _ett(k, f); _a(k, f); y = B.steg(.95, .05, P[:, 1]); b = B.steg(.55, .9, -N[:, 1] * .5 + N[:, 0] * .5 + .25); c = B.mix(c * .92, B.lin('#8fdcff'), .55 * y); c = B.mix(c, [.92, .98, 1.], b * .35); return c, np.zeros(len(P)), np.full(len(P), .10)
def ruta(k, f, fig): # fönsterglas med snett ljusstråk
    B = _B(); P, c, N = _ett(k, f); _a(k, f); s = (P[:, 0] * .8 + P[:, 2] * .8 + P[:, 1] * 1.) * 3.1; t = s - np.floor(s); st = np.maximum(B.steg(.10, .14, t) * B.steg(.34, .30, t), B.steg(.40, .43, t) * B.steg(.50, .47, t)); y = B.steg(.45, .75, P[:, 1]); c = B.mix(c * .80, c * 1.05, y); return B.mix(c, [.97, 1., 1.], st * .55), np.zeros(len(P)), np.full(len(P), .08)
def jalusi(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); s = np.cos(P[:, 1] * 6.283 / .036); return c * (1 + .13 * s)[:, None], .0045 * s, np.full(len(P), .34)
def plat(k, f, fig): # korrugerad plåt
    B = _B(); P, c, N = _ett(k, f); _a(k, f); u = np.where(np.abs(N[:, 0]) > .6, P[:, 2], P[:, 0]); s = np.cos(u * 6.283 / .075) * (np.abs(N[:, 1]) < .6); m = B.steg(-.3, .3, s); return c * (.88 + .14 * m)[:, None], .0060 * m, np.full(len(P), .34)
def glaslampa(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); s = np.cos(np.arctan2(P[:, 0] - k['Q'][k['ip'][f]][:, 0], P[:, 2] - k['Q'][k['ip'][f]][:, 2]) * 12); return c * (1.15 + .12 * s)[:, None], .0020 * s, np.full(len(P), .10)
def polisband(k, f, fig): # vit lack med blå och gula rutor längs sidan
    B = _B(); P, c, N = _ett(k, f); _a(k, f); u, v = P[:, 0] / .098, (P[:, 1] - .27) / .066; r = (np.floor(u) + np.floor(v)) % 2 > .5; inne = (P[:, 1] > .27) & (P[:, 1] < .402) & (np.abs(N[:, 2]) > .55) & (np.abs(P[:, 0]) < .56); q = np.where(r[:, None], B.lin('#1f5fd8'), B.lin('#ffe13a')); return np.where(inne[:, None], q, c), np.zeros(len(P)), np.full(len(P), .20)
SORTER.update(granit=granit, vaffla=vaffla, kula=kula, paketet=paketet, sugror=sugror, bananskal=bananskal, melonyta=melonyta, karamell=karamell, papper=papper, droppe=droppe, ruta=ruta, jalusi=jalusi, plat=plat, glaslampa=glaslampa, polisband=polisband); NYA += ['granit', 'vaffla', 'kula', 'paketet', 'sugror', 'bananskal', 'melonyta', 'karamell', 'papper', 'droppe', 'ruta', 'jalusi', 'plat', 'glaslampa', 'polisband']
ORDTRI3 = dict(glass=3800, saft=1600, banan=2600, melon=1600, godis=2400, vatten=1600, bil=4600, buss=4400, brandbil=5600, lastbil=5400, polisbil=4800)
for id, n in ORDTRI3.items(): FIG['ting-' + id] = dict(skala=.7, tri=n, S=512, skara=.3, kn=80, kf=88)
FIG['ting-odla'].update(tri=4600, fjall=.030, amp=.10); FIG['ting-traktor'].update(tri=5800)

def kokosskal(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); s = B.brus(P * [1, .3, 1], 60, 3); return c * np.clip(1 + .5 * s, .5, 1.6)[:, None], .004 * s, .80 + .05 * s
def rynkor(k, f, fig): # elefanthud med fina veck tvärs över
    B = _B(); P, c, N = _ett(k, f); _a(k, f); y = P[:, 1] + .02 * B.brus(P, 5, 2); fram = B.steg(.34, .44, P[:, 2]) * B.steg(.16, .10, np.abs(P[:, 0])); d = np.sin(P[:, 1] * 118 + P[:, 2] * 70); s = B.brus(P * [1, 3.2, 1], 11, 3); g = B.brus(P, 5, 3); t = B.brus(P, 80, 2); v = B.steg(.06, .0, np.abs(B.brus(P * [.8, 2.6, .8] + 5, 7, 2))); return c * (1 + .08 * g + .03 * t - .16 * v * (1 - fram) + .05 * d * fram)[:, None], .0030 * s - .0032 * v * (1 - fram) + .0044 * d * fram + .0006 * t, .60 + .05 * g
def bambu(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); a, l, v, r, ip = _lang(k, f); s = (l / .15) % 1.; r_ = B.steg(.07, .02, np.minimum(s, 1 - s)); return c * (1 - .35 * r_)[:, None], .004 * r_, .36 + 0 * s
def manyta(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 5, 3); s = B.brus(P, 22, 3); c = B.mix(c, B.lin('#ffb938'), np.clip(.15 + .8 * g, 0, 1) * .5); return c * (1 + .06 * s)[:, None], .0024 * s + .002 * g, .52 + .06 * g
def slipad(k, f, fig): # slipad sten: ljusa och mörka fasetter
    B = _B(); P, c, N = _ett(k, f); _a(k, f); n = np.round(N * 5) / 5; t = np.abs(np.sin((n * [12.9, 78.2, 37.7]).sum(1) * 7.31)); y = B.steg(-.6, .9, N[:, 1]); c = B.mix(c * .45, B.lin('#c8f4ff'), np.clip(.12 + .55 * t + .30 * y, 0, 1)); return c, np.zeros(len(P)), np.full(len(P), .06)
def sackvav(k, f, fig): # grovt vävt säcktyg med mjuka veck
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a = np.arctan2(P[:, 0], P[:, 2]); R = np.hypot(P[:, 0], P[:, 2]); u, v = a * 46, P[:, 1] / .0155; m = np.sin(u * 1.) * np.sin(v * 3.1416 + np.pi * (np.floor(u / np.pi) % 2)); veck = np.cos(a * 11 + 1.5 * B.brus(P, 3)) * B.steg(.42, .80, P[:, 1]); g = B.brus(P, 6, 3); s = B.brus(P, 50, 2); return c * np.clip(1 + .15 * m + .12 * g + .06 * s + .10 * veck, .5, 1.4)[:, None], .0034 * m + .0105 * veck + .0012 * s, .90 + .02 * s
def hattyta(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 5, 3); s = B.brus(P, 40, 2); return c * (1 + .10 * g + .03 * s)[:, None], .0014 * g, .20 + .05 * np.abs(g)
SORTER.update(kokosskal=kokosskal, rynkor=rynkor, bambu=bambu, manyta=manyta, slipad=slipad, sackvav=sackvav, hattyta=hattyta); NYA += ['kokosskal', 'rynkor', 'bambu', 'manyta', 'slipad', 'sackvav', 'hattyta']
ORDTRI4 = dict(apa=4600, palm=4600, groda=4600, tiger=4600, panda=4600, elefant=4600, krokodil=5600, papegoja=4600, mane=2400, troll=5600, uggla=4400, kvast=4400, spindel=4800, ring=2600, sack=3400, svamp=3400)
for id, n in ORDTRI4.items(): FIG['ting-' + id] = dict(skala=.7, tri=n, S=512, skara=.3, kn=80, kf=88)
FIG['ting-papegoja'].update(hals=(.86, .10, .93), fj=.050); FIG['ting-uggla'].update(hals=(.84, .10, .96), fj=.064); FIG['ting-krokodil'].update(fjall=.040, plat=.055, amp=.16, tri=6000)

def palmblad(k, f, fig): # palmblad: ljus mittnerv och strimmor utåt
    B = _B(); P, c, N = _ett(k, f); _a(k, f); q = k['Q'][k['ip'][f]]; M = q[:, 6:15].reshape(-1, 3, 3); d = np.einsum('nij,nj->ni', M, P - q[:, :3]); x, z = d[:, 0], d[:, 2]; r = np.linalg.norm(q[:, [0, 2]], axis=1); u = r + z; s = np.cos((u - np.abs(x) * .75) * 150); n = B.steg(.012, .003, np.abs(x)); g = B.brus(P, 9, 2); return B.mix(c * (1 + .13 * s + .10 * g)[:, None], B.lin('#a8dc5a'), n * .7), .0024 * s - .002 * n, .44 + .04 * g
def ljusoga(k, f, fig): _a(k, f); return k['c'][f] * 1.35, np.zeros(f.sum()), np.full(f.sum(), .25)
def slang(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); a, l, v, r, ip = _lang(k, f); s = np.cos(l * 6.283 / .034); return c * (1 + .16 * s)[:, None], .0060 * s, np.full(len(P), .42)
def planetyta(k, f, fig): # gasplanet med band
    B = _B(); P, c, N = _ett(k, f); _a(k, f); q = P - [0, .62, 0]; y = q[:, 1] * np.cos(.30) - q[:, 0] * np.sin(.34) + .018 * B.brus(P, 7, 3); s = np.sin(y * 30) * .5 + .5 * np.sin(y * 17 + 1.); c = B.mix(c, B.lin('#ffd27a'), B.steg(.05, .55, s)); c = B.mix(c, B.lin('#f0683a'), B.steg(-.25, -.75, s)); g = B.brus(P * [1, 3, 1], 12, 3); return c * (1 + .06 * g)[:, None], .0010 * g, .44 + .04 * g
def folie(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f, .10); g = B.brus(P, 13, 2); v = B.steg(.10, .0, np.abs(g)); return c * (1 + .16 * g)[:, None], .0075 * np.abs(g) - .002 * v, .24 + .06 * np.abs(g)
def solcell(k, f, fig): # solpanel med rutnät
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a = .42; q = P - [0, .62, 0]; x = q[:, 0] * np.cos(a) + q[:, 1] * np.sin(a); y = -q[:, 0] * np.sin(a) + q[:, 1] * np.cos(a); u, v = (np.abs(x) - .24) / .0717, (y + .175) / .070; d = np.minimum(np.abs(u - np.round(u)), np.abs(v - np.round(v))); r = B.steg(.07, .03, d); t = _brus1(np.floor(u) * 3.1 + np.floor(v) * 7.7 + np.sign(x)); c = c * (1 + .5 * t + .5 * (u - np.floor(u) + v - np.floor(v)) * .5)[:, None]; return B.mix(c, B.lin('#a9c4ff'), r), -.0014 * r, .16 + .2 * r
def drakt2(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P * [1, 1.8, 1], 9, 3); s = np.sin(P[:, 0] * 420) * np.sin(P[:, 1] * 420); return c * (1 + .05 * g + .02 * s)[:, None], .0060 * g + .0005 * s, .62 + .04 * g
def krull2(k, f, fig): # lockigt hår
    B = _B(); P, c, N = _ett(k, f); _a(k, f); q = P + .016 * np.c_[B.brus(P + 3, 18, 2), B.brus(P + 7, 18, 2), B.brus(P + 11, 18, 2)]; s = B.brus(q, 19, 2); lk = 1 - np.abs(s) ** .6; t = B.brus(q * [1, .5, 1], 60, 2); return c * np.clip(1.15 - .55 * lk + .25 * t, .3, 1.6)[:, None], .0115 * (1 - lk) + .0014 * t, .50 + .06 * s
def fotboll(k, f, fig): # vita sexkanter och blå femkanter med sömmar
    B = _B(); P, c, N = _ett(k, f); _a(k, f); d = P - [0, .55, 0]; d /= np.linalg.norm(d, axis=1)[:, None]; g = (1 + 5 ** .5) / 2; V = np.array([[0, a, b * g] for a in (-1, 1) for b in (-1, 1)] + [[a, b * g, 0] for a in (-1, 1) for b in (-1, 1)] + [[b * g, 0, a] for a in (-1, 1) for b in (-1, 1)], float); V /= np.linalg.norm(V, axis=1)[:, None]; F = []
    for i in range(12):
        for j in range(i + 1, 12):
            for m in range(j + 1, 12):
                if min(V[i] @ V[j], V[j] @ V[m], V[i] @ V[m]) > .4: q = V[i] + V[j] + V[m]; F.append(q / np.linalg.norm(q))
    a, b = .35, .2; R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]) @ np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); d = d @ R; W = np.concatenate([V, np.array(F)]); w = np.concatenate([np.full(12, .0), np.full(20, .0165)]); h = d @ W.T + w; o = np.sort(h, axis=1); i = h.argmax(1); e = (o[:, -1] - o[:, -2]); som = B.steg(.018, .004, e); bukt = B.steg(0, .09, e); n = B.brus(P, 60, 2); c = np.where((i < 12)[:, None], B.lin('#2f6fe8'), c); return c * (1 - .45 * som + .02 * n)[:, None], .010 * bukt - .006 * som + .0006 * n, .34 + .05 * n
def hermelin(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); s = B.brus(P * [1, .5, 1], 46, 2); g = B.steg(.045, .030, _prick(P, 11.)); return B.mix(c * (1 + .06 * s)[:, None], B.lin('#2a2230'), g * .9), .0034 * s, .85 + .04 * s
def _prick(P, n): # avstånd till närmaste punkt i ett jämnt, lite skakat rutnät
    q = P * n; i = np.floor(q); best = np.full(len(P), 9.); rg = lambda i, a: (np.sin((i * [127.1, 311.7, 74.7]).sum(1) + a) * 43758.5) % 1.
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1): j = i + [dx, dy, dz]; p = j + .5 + .5 * (np.c_[rg(j, 1.), rg(j, 2.), rg(j, 3.)] - .5); best = np.minimum(best, np.linalg.norm(q - p, axis=1))
    return best / n
def murblock(k, f, fig): # stenblock i rader
    B = _B(); P, c, N = _ett(k, f); _a(k, f); h, w = .062, .110; q = k['Q'][k['ip'][f]]; rund = k['TY'][k['ip'][f]] == 2; a = np.arctan2(P[:, 0] - q[:, 0], P[:, 2] - q[:, 2]) * np.maximum(q[:, 6], .05); u = np.where(rund, a, np.where(np.abs(N[:, 0]) > .7, P[:, 2], P[:, 0])); y = P[:, 1] / h; n = np.floor(y); x = u / w + .5 * (n % 2); i = np.floor(x); d = np.minimum(np.minimum(y - n, n + 1 - y) * h, np.minimum(x - i, i + 1 - x) * w); fog = B.steg(.0062, .0022, d) * (np.abs(N[:, 1]) < .8); t = _brus1(n * 5.3 + i * 2.7 + np.round(q[:, 0] * 9)); s = B.brus(P, 34, 3); return c * np.clip(1 + .16 * t + .09 * s - .30 * fog, .4, 1.2)[:, None], .0042 * (1 - fog) + .0014 * s, .82 + .04 * s
def vingyta(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 6, 3); v = B.steg(.05, .0, np.abs(B.brus(P + 4, 8, 2))); return c * (1 + .12 * g - .12 * v)[:, None], .0018 * g - .0016 * v, .46 + .05 * g
def spegelglas(k, f, fig): # blank spegel med ljusstråk
    B = _B(); P, c, N = _ett(k, f); _a(k, f); s = (P[:, 0] * .9 + P[:, 1]) * 1.55; t = s - np.floor(s); st = np.maximum(B.steg(.14, .17, t) * B.steg(.40, .37, t), B.steg(.47, .49, t) * B.steg(.56, .54, t)); y = B.steg(.35, 1.1, P[:, 1]); c = B.mix(c * [.72, .86, 1.], c, y); return B.mix(c, [1, 1, 1], st * .62), np.zeros(len(P)), np.full(len(P), .06)
def siden(k, f, fig): # glansigt tyg med långa veck
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a = np.arctan2(P[:, 0], P[:, 2]); w = np.cos(a * 14 + .8 * B.brus(P, 3)) * B.steg(.40, .16, P[:, 1]); g = B.brus(P, 6, 2); return c * (1 + .10 * w + .05 * g)[:, None], .0085 * w + .0006 * g, .34 + .05 * g
SORTER.update(palmblad=palmblad, ljusoga=ljusoga, slang=slang, planetyta=planetyta, folie=folie, solcell=solcell, drakt2=drakt2, krull2=krull2, fotboll=fotboll, hermelin=hermelin, murblock=murblock, vingyta=vingyta, spegelglas=spegelglas, siden=siden); NYA += ['palmblad', 'ljusoga', 'slang', 'planetyta', 'folie', 'solcell', 'drakt2', 'krull2', 'fotboll', 'hermelin', 'murblock', 'vingyta', 'spegelglas', 'siden']
ORDTRI5 = dict(robot=4800, planet=3600, antenn=4000, satellit=4000, astronaut=5000, boll=1400, kung=6000, vakt=5200, slott=6000, drake=6000, spegel=3000, trumpet=3800, prinsessa=5600, polis=5400)
for id, n in ORDTRI5.items(): FIG['ting-' + id] = dict(skala=.7, tri=n, S=512, skara=.3, kn=80, kf=88)
FIG['ting-drake'].update(fjall=.045, amp=.12, ton=.10)

def bjornhatt(k, f, fig): # tät, lång päls
    B = _B(); P, c, N = _ett(k, f); _a(k, f); s = B.brus(P * [1, .30, 1], 40, 3); t = B.brus(P * [1, .25, 1] + 4, 90, 2); return c * np.clip(1.05 + .55 * s + .25 * t, .4, 2.)[:, None], .0085 * s + .0030 * t, .72 + .05 * s
def kronblad(k, f, fig): # kronblad med tunna strimmor längs med
    B = _B(); P, c, N = _ett(k, f); _a(k, f); q = k['Q'][k['ip'][f]]; M = q[:, 6:15].reshape(-1, 3, 3); d = np.einsum('nij,nj->ni', M, P - q[:, :3]); s = np.cos(d[:, 0] * 260); y = d[:, 1] / np.maximum(q[:, 4], .01); g = B.brus(P, 9, 2); return B.mix(c * (1 + .06 * s + .08 * g)[:, None], B.lin('#ff8a1f'), B.steg(.2, -1., y) * .55), .0016 * s, .46 + .04 * g
def fron(k, f, fig): # solrosens mitt: frön i spiraler
    B = _B(); P, c, N = _ett(k, f); _a(k, f); x, y = P[:, 0], P[:, 1] - .88; r = np.hypot(x, y); a = np.arctan2(y, x); u, v = a * 8 / 6.283 * 2 + np.log(r + .03) * 5.5, a * 8 / 6.283 * 2 - np.log(r + .03) * 5.5; d = np.hypot(u - np.round(u), v - np.round(v)); h = B.steg(.60, .10, d); c = B.mix(c, B.lin('#a8652a'), B.steg(.06, .15, r) * .55); return c * np.clip(.55 + .75 * h, .3, 1.4)[:, None], .0085 * h, .62 + 0 * h
def snoyta(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 7, 3); s = B.brus(P, 40, 3); ner = B.steg(.3, -.8, N[:, 1]); c = B.mix(c, B.lin('#cfe4fb'), np.clip(ner * .55 + .22 * np.maximum(-s, 0), 0, 1)); return c, .0060 * g + .0036 * s, .72 + .05 * s
def smoryta(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P, 5, 3); s = B.brus(P * [1, 3, 1], 16, 2); return c * (1 + .06 * g)[:, None], .0014 * s, .32 + .05 * g
def brodskiva(k, f, fig): # brödskiva: ljust inkråm med små hål, brun kant
    B = _B(); P, c, N = _ett(k, f); _a(k, f); n = N[:, 2] * np.cos(.30) + N[:, 1] * np.sin(.30); sida = B.steg(.80, .35, np.abs(n)); g = B.brus(P, 6, 3); h = B.steg(.42, .62, B.brus(P, 30)) * (1 - sida); s = B.brus(P, 50, 2); c = B.mix(c * (1 + .08 * g - .16 * h + .05 * s)[:, None], B.lin('#b9702f') * (1 + .15 * g)[:, None], sida); return c, .0016 * s - .0045 * h, .80 + .04 * s
def gurkskiva(k, f, fig): # gurkskiva med kärnor
    B = _B(); P, c, N = _ett(k, f); _a(k, f); q = k['Q'][k['ip'][f]]; M = q[:, 6:15].reshape(-1, 3, 3); d = np.einsum('nij,nj->ni', M, P - q[:, :3]); R = np.maximum(q[:, 3], .01); x, y = d[:, 0] / R, d[:, 1] / R; r = np.hypot(x, y); a = np.arctan2(y, x) / 6.283 * 9; t = a - np.floor(a) - .5; kar = B.steg(1.1, .8, np.hypot((r - .52) / .17, t / .20)); mitt = B.steg(.30, .22, r); c = B.mix(c, B.lin('#fffbe0'), kar * .9); c = B.mix(c, B.lin('#a8d86a'), B.steg(.78, .98, r) * .7 + mitt * .25); return c, .0022 * kar, .26 + 0 * r
def blackglas(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); y = B.steg(.02, .5, P[:, 1]); st = B.steg(.80, .92, N[:, 2] * .6 - N[:, 0] * .7 + .25); return B.mix(c * (.75 + .4 * y)[:, None], [.7, .8, 1.], st * .25), np.zeros(len(P)), np.full(len(P), .07)
def papper2(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); s = B.brus(P, 40, 2); return c * (1 + .04 * s)[:, None], .0004 * s, np.full(len(P), .75)
def fjaderpenna(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); a, l, v, r, ip = _lang(k, f); s = np.sin(l * 6 + r * 420 + v * 3); return c * (1 + .12 * s)[:, None], .0022 * s, .55 + 0 * s
def gummi2(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); s = B.steg(.010, .004, np.abs(P[:, 1] - .105)) * (np.abs(N[:, 1]) < .6); g = B.brus(P, 30, 2); return c * (1 - .28 * s + .02 * g)[:, None], -.0030 * s, .42 + .03 * g
def mocka(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); s = B.brus(P, 90, 2); g = B.brus(P, 6, 3); return c * (1 + .06 * s + .09 * g)[:, None], .0010 * s, .66 + .05 * g
def handske(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); s = np.sin(P[:, 0] * 480) * np.sin(P[:, 1] * 480); g = B.brus(P, 7, 2); ner = B.steg(.4, -.7, N[:, 1]); return c * (1 + .02 * s + .03 * g)[:, None] * (1 - .16 * ner[:, None] * [1., .75, .35]), .0006 * s, .62 + .03 * g
def emalj(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); y = B.steg(.45, .05, P[:, 1]); g = B.brus(P, 4, 2); return B.mix(c, B.lin('#ffe9c0'), y * .6) * (1 + .02 * g)[:, None], .0008 * g, .14 + .03 * np.abs(g)
def fjarilsvinge(k, f, fig): # fjärilsvinge: mörk kant med vita prickar och ådror
    B = _B(); P, c, N = _ett(k, f); _a(k, f); q = k['Q'][k['ip'][f]]; M = q[:, 6:15].reshape(-1, 3, 3); d = np.einsum('nij,nj->ni', M, P - q[:, :3]); x, y = d[:, 0] / np.maximum(q[:, 3], .01), d[:, 1] / np.maximum(q[:, 4], .01); r = np.hypot(x, y); s = np.sign(q[:, 0]); a = np.arctan2(y, x * s + .95) ; ad = B.steg(.10, .03, np.abs(np.sin(a * 6.5)) * (.35 + r)); ka = B.steg(.80, .88, r); az = np.arctan2(y, x) / 6.283 * 20; pr = B.steg(.36, .26, np.hypot((r - .925) / .16, az - np.floor(az) - .5)); mork = B.lin('#3a2434'); g = B.brus(P, 6, 2); c = B.mix(c * (1 + .10 * g)[:, None], B.lin('#ffd84a'), B.steg(.55, .1, np.hypot(x + s * .1, y)) * .55); c = B.mix(c, mork, np.maximum(ka, ad * .75)); return B.mix(c, [1, 1, .95], pr * ka), .0016 * ad + .002 * ka, .52 + .04 * g
def kartyta(k, f, fig): # karta med land, hav, streckad väg och kryss
    B = _B(); P, c, N = _ett(k, f); _a(k, f); q = k['Q'][k['ip'][f]]; M = q[:, 7:16].reshape(-1, 3, 3); d = np.einsum('nij,nj->ni', M, P - q[:, :3]); u = q[:, 0] + d[:, 0] * .93; v = P[:, 1] - .52; Z = np.c_[u, v, 0 * u]; g = B.brus(Z + [3.1, 1.7, 0], 3.1, 3); land = B.steg(-.02, .02, g + .10); fr = np.minimum(.58 - np.abs(u), .40 - np.abs(v)); inne = B.steg(.012, .022, fr); hav = B.lin('#5ac0f0'); gron = B.lin('#7cc850'); kust = B.steg(.05, .01, np.abs(g + .10)); s = B.brus(P, 40, 2); K = B.mix(np.tile(hav, (len(P), 1)), gron, land); K = B.mix(K, B.lin('#e8d08a'), kust * land); berg = B.steg(.26, .30, g); K = B.mix(K, B.lin('#c9a06a'), berg)
    x = np.linspace(-.42, .30, 40); y = -.20 + .30 * (x + .42) / .72 + .10 * np.sin(x * 9); D = np.min(np.hypot(u[:, None] - x[None, :], v[:, None] - y[None, :]), axis=1); ix = np.argmin(np.hypot(u[:, None] - x[None, :], v[:, None] - y[None, :]), axis=1); K = B.mix(K, [.98, .98, .95], B.steg(.016, .011, D) * ((ix % 4) < 2)); a, b = u - .33, v - .17; kr = np.minimum(np.abs(a - b), np.abs(a + b)) / 1.414; K = B.mix(K, B.lin('#e8232f'), B.steg(.020, .015, kr) * (np.maximum(np.abs(a), np.abs(b)) < .062)); return B.mix(c, K, inne) * (1 + .04 * s)[:, None], .0006 * s, .70 + .04 * s
def kudde(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); g = B.brus(P * [1, 1, 1.6], 9, 3); return c * (1 + .04 * g)[:, None], .0070 * g, .72 + .04 * g
def tacke(k, f, fig): # täcke med stjärnor och stickningar
    B = _B(); P, c, N = _ett(k, f); _a(k, f); a = _stjarnor(P, B, 7.); s = B.steg(.55, .48, a) if a.max() > 1.5 else B.steg(.09, .075, a); u, v = P[:, 0] / .145, P[:, 2] / .145; d = np.minimum(np.abs(u - np.round(u)), np.abs(v - np.round(v))); r = B.steg(.10, .0, d); g = B.brus(P, 8, 3); return B.mix(c * (1 + .06 * g - .16 * r)[:, None], B.lin('#fff0a0'), s * .0), -.0085 * r + .0030 * g, .70 + .04 * g
def snackskal(k, f, fig): # snigelskal med spiral
    B = _B(); P, c, N = _ett(k, f); _a(k, f); x, y = P[:, 0] + .06, P[:, 1] - .48; r = np.hypot(x, y) / .36; a = np.arctan2(y, x) / 6.283; t = r * 2.5 - a; s = t - np.floor(t); ra = B.steg(.10, .0, np.minimum(s, 1 - s)); q = np.sin(a * 6.283 * 22 + r * 6); g = B.brus(P, 9, 2); c = B.mix(c, B.lin('#ffc46a'), B.steg(.25, .75, s) * .75); return c * (1 + .06 * q + .08 * g - .45 * ra)[:, None], .0100 * np.sin(s * 3.1416) + .0014 * q, .30 + .04 * g
def pappersprick(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); X = np.where(np.abs(N[:, 0]) > .6, P[:, 2], P[:, 0]); Y = np.where(np.abs(N[:, 1]) > .6, P[:, 2], P[:, 1]); u = X / .115; v = Y / .115; j = np.floor(v); u = u + .5 * (j % 2); d = np.hypot(u - np.floor(u) - .5, v - j - .5); return B.mix(c, [1, .93, .90], B.steg(.21, .17, d)), 0 * d, np.full(len(P), .30)
SORTER.update(bjornhatt=bjornhatt, kronblad=kronblad, fron=fron, snoyta=snoyta, smoryta=smoryta, brodskiva=brodskiva, gurkskiva=gurkskiva, blackglas=blackglas, papper2=papper2, fjaderpenna=fjaderpenna, gummi2=gummi2, mocka=mocka, handske=handske, emalj=emalj, fjarilsvinge=fjarilsvinge, kartyta=kartyta, kudde=kudde, tacke=tacke, snackskal=snackskal, pappersprick=pappersprick); NYA += ['bjornhatt', 'kronblad', 'fron', 'snoyta', 'smoryta', 'brodskiva', 'gurkskiva', 'blackglas', 'papper2', 'fjaderpenna', 'gummi2', 'mocka', 'handske', 'emalj', 'fjarilsvinge', 'kartyta', 'kudde', 'tacke', 'snackskal', 'pappersprick']
ORDTRI6 = dict(solros=4800, gubbe=5400, snogubbe=4800, smor=2200, smorgas=4600, black=3600, blackfisk=4800, stol=3400, sko=3800, pil=2600, sag=2600, hand=3200, pekhand=3000, tand=2000, gas=4200, svan=4200, blixt=2600, kram=4200, hjarta=1200, zzz=2000, fjaril=3000, troja=2600, raknare=3600, karta=1600, sang=3800, snigel=3800, rav=4600, stjarna=1800, nyckel=2400, paket=3800, tomte=5400, kugg=2200, kokos=2000)
for id, n in ORDTRI6.items(): FIG['ting-' + id] = dict(skala=.7, tri=n, S=512, skara=.3, kn=80, kf=88)
FIG['ting-gas'].update(hals=(.86, .27, 1.0), fj=.060); FIG['ting-svan'].update(hals=(.60, .28, .80), fj=.060)

def svflagga(k, f, fig): # svensk flagga
    B = _B(); P, c, N = _ett(k, f); _a(k, f); u, v = P[:, 0] + .485, P[:, 1] - .87; kors = np.minimum(np.abs(u - .355), np.abs(v)); t = np.sin(P[:, 0] * 620) * np.sin(P[:, 1] * 620); return B.mix(c, B.lin('#ffd021'), B.steg(.066, .058, kors)) * (1 + .04 * t)[:, None], .0007 * t, .60 + 0 * t
SORTER.update(svflagga=svflagga); NYA += ['svflagga']
for id, n in dict(flagg2=2200, hatten=2600).items(): FIG['ting-' + id] = dict(skala=.7, tri=n, S=512, skara=.3, kn=80, kf=88)

def helmelon(k, f, fig): # hel vattenmelon: randigt skal utanpå, vit kant och rött kött i snittet
    B = _B(); P, c, N = _ett(k, f); _a(k, f); D = (P - [0, .55, 0]) / [.66, .54, .54]; R = np.linalg.norm(D, axis=1); ute = B.steg(.965, .985, R); a = np.arctan2(D[:, 2], D[:, 0]); g = B.brus(P, 6, 3); s = B.brus(P, 30, 3); ra = np.abs(np.sin(a * 5 + .8 * g + .5 * B.brus(P, 14, 2))); skal = B.mix(np.tile(B.lin('#8fd05a'), (len(P), 1)), B.lin('#1f6b34'), B.steg(.75, .35, ra)) * (1 + .10 * s)[:, None]
    kott = B.mix(np.tile(B.lin('#f23a4e'), (len(P), 1)), B.lin('#ff7a78'), np.clip(.35 + .8 * g, 0, 1) * .5) * (1 + .12 * s)[:, None]; kott = B.mix(kott, B.lin('#fdf3e0'), B.steg(.80, .86, R)); kott = B.mix(kott, B.lin('#9fd66a'), B.steg(.915, .945, R)); return B.mix(kott, skal, ute), .0016 * s * (1 - ute) + .0010 * g, np.where(ute > .5, .24, .30 + .05 * s)
def puts(k, f, fig): B = _B(); P, c, N = _ett(k, f); _a(k, f); s = B.brus(P, 44, 3); g = B.brus(P, 5, 3); sot = B.steg(.42, .95, P[:, 1] + .12 * g); return B.mix(c * (1 + .05 * s + .07 * g)[:, None], B.lin('#6a5650'), sot * .55), .0016 * s, .82 + .04 * s
SORTER.update(helmelon=helmelon, puts=puts); NYA += ['helmelon', 'puts']
for id, n in dict(vattenmelon=2800, brand=4200).items(): FIG['ting-' + id] = dict(skala=.7, tri=n, S=512, skara=.3, kn=80, kf=88)

FIG['ting-peng'] = dict(skala=.7, tri=1800, S=512, skara=.3, kn=80, kf=88)

FIG['ting-flamma'] = dict(skala=.7, tri=900, S=512, skara=.3, kn=80, kf=88)
