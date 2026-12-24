# Bakar en figur: former → nät med ben → utvikning → bilder med färg, struktur, blankhet och skuggor.
# Kör: python bak.py id [storlek]      → ut/<id>.json, ut/<id>-f.webp (färg), ut/<id>-n.webp (struktur)
import sys, json, zlib, base64, time, os
import numpy as np, xatlas
from numba import njit, prange
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from PIL import Image
import sdf
from sdf import falt, prim, grad_n, falt_n, avst

def lin(h):
    h = h.lstrip('#'); c = np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def steg(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t):
    t = np.asarray(t)
    if t.ndim == 1 and (np.ndim(a) == 2 or np.ndim(b) == 2 or (np.ndim(b) == 1 and len(np.atleast_1d(b)) == 3)): t = t[:, None]
    return a + (b - a) * t

@njit(fastmath=True, cache=True)
def hsh(i, j, k):
    h = (i * 374761393 + j * 668265263 + k * 1440670441) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffffff) / 16777215.
@njit(parallel=True, fastmath=True, cache=True)
def brus(P, f, okt=1): # mjukt brus -1…1
    n = len(P); ut = np.zeros(n)
    for q in prange(n):
        s = 0.; a = 1.; tot = 0.; fr = f
        for o in range(okt):
            x, y, z = P[q, 0] * fr + 17.3 * o, P[q, 1] * fr + 5.1 * o, P[q, 2] * fr - 9.7 * o; i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); u, v, w = x - i, y - j, z - k
            u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); w = w * w * w * (w * (w * 6 - 15) + 10)
            a00 = hsh(i, j, k) * (1 - u) + hsh(i + 1, j, k) * u; a10 = hsh(i, j + 1, k) * (1 - u) + hsh(i + 1, j + 1, k) * u; a01 = hsh(i, j, k + 1) * (1 - u) + hsh(i + 1, j, k + 1) * u; a11 = hsh(i, j + 1, k + 1) * (1 - u) + hsh(i + 1, j + 1, k + 1) * u
            s += a * (((a00 * (1 - v) + a10 * v) * (1 - w) + (a01 * (1 - v) + a11 * v) * w) * 2 - 1); tot += a; a *= .5; fr *= 2.03
        ut[q] = s / tot
    return ut

# ---------- Utvikning och punkt för varje bildpunkt ----------
def vik(V, I, N, stl, pad=4):
    at = xatlas.Atlas(); at.add_mesh(V.astype(np.float32), I.astype(np.uint32), N.astype(np.float32)); co = xatlas.ChartOptions(); co.max_iterations = 1; co.max_cost = 4.; po = xatlas.PackOptions(); po.resolution = stl - 8; po.padding = pad; po.bilinear = True; po.create_image = False; at.generate(co, po)
    m, J, uv = at[0]; w, h = at.width, at.height; st = max(w, h); uv = (uv * [w, h] / st * (stl - 8) + 4) / stl; return m.astype(np.int32), J.astype(np.int32), uv, at.chart_count, at.texels_per_unit * (stl - 8) / st
def glesa(kod, V, I, mal): # färre trianglar där ytan är slät, fler där den är liten och krökt
    import fast_simplification as fs
    if len(I) <= mal: return V, I, grad_n(*kod, V, .006)
    P, F = fs.simplify(V.astype(np.float32), I.astype(np.int32), target_count=mal, agg=5); P = P.astype(float)
    for _ in range(2): G = grad_n(*kod, P, .006); d = np.clip(falt_n(*kod, P), -.02, .02); P = P - G * (d * .9)[:, None]
    a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1); F = F[ar > 1e-9]; anv = np.unique(F); ny = -np.ones(len(P), int); ny[anv] = np.arange(len(anv)); P = P[anv]; return P, ny[F].astype(np.int32), grad_n(*kod, P, .006)

@njit(fastmath=True, cache=True)
def rastra(UV, I, V, N, extra, S):
    nx = extra.shape[1]; mask = np.zeros((S, S), np.uint8); P = np.zeros((S, S, 3)); Q = np.zeros((S, S, 3)); X = np.zeros((S, S, nx)); L = np.zeros((S, S, 2)); basta = np.full((S, S), -9e9)
    for t in range(len(I)):
        a, b, c = I[t]; ax, ay = UV[a, 0] * S, UV[a, 1] * S; bx, by = UV[b, 0] * S, UV[b, 1] * S; cx, cy = UV[c, 0] * S, UV[c, 1] * S
        det = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(det) < 1e-9: continue
        e1 = V[b] - V[a]; e2 = V[c] - V[a]; du1, dv1, du2, dv2 = bx - ax, by - ay, cx - ax, cy - ay; r = 1 / det
        Tu = (e1 * dv2 - e2 * dv1) * r; Tv = (e2 * du1 - e1 * du2) * r; lu = (Tu[0] ** 2 + Tu[1] ** 2 + Tu[2] ** 2) ** .5; lv = (Tv[0] ** 2 + Tv[1] ** 2 + Tv[2] ** 2) ** .5
        x0, x1 = int(max(0, np.floor(min(ax, bx, cx) - 1.5))), int(min(S - 1, np.ceil(max(ax, bx, cx) + 1.5))); y0, y1 = int(max(0, np.floor(min(ay, by, cy) - 1.5))), int(min(S - 1, np.ceil(max(ay, by, cy) + 1.5)))
        kk = 1.2 / abs(det) ** .5
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5 - ax, y + .5 - ay; v = (px * dv2 - du2 * py) * r; w = (du1 * py - px * dv1) * r; u = 1 - v - w; m = min(u, v, w)
                if m < -kk or m <= basta[y, x]: continue
                if m < 0 and mask[y, x] == 1: continue
                basta[y, x] = m if m < 0 else 1e-9; mask[y, x] = 1 if m >= 0 else 2
                P[y, x] = V[a] * u + V[b] * v + V[c] * w; Q[y, x] = N[a] * u + N[b] * v + N[c] * w; L[y, x, 0] = lu; L[y, x, 1] = lv
                for q in range(nx): X[y, x, q] = extra[a, q] * u + extra[b, q] * v + extra[c, q] * w
    return mask, P, Q, X, L

@njit(fastmath=True, cache=True)
def lutning(H, M, L): # höjdkarta → lutning i u och v
    S = H.shape[0]; ut = np.zeros((S, S, 2))
    for y in range(S):
        for x in range(S):
            if M[y, x] == 0: continue
            for ax in range(2):
                dx = 1 - ax; dy = ax; xa = x - dx; ya = y - dy; xb = x + dx; yb = y + dy; a = H[y, x]; b = H[y, x]; n = 0
                if 0 <= xa and 0 <= ya and M[ya, xa]: a = H[ya, xa]; n += 1
                if xb < S and yb < S and M[yb, xb]: b = H[yb, xb]; n += 1
                if n and L[y, x, ax] > 0: ut[y, x, ax] = (b - a) / n / L[y, x, ax]
    return ut

# ---------- Fjäll: jämnt spridda punkter över ytan, olika stora på olika ställen ----------
def spridda(V, I, radie, fro=1, tat=26):
    rg = np.random.default_rng(fro); e1, e2 = V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]; A = .5 * np.linalg.norm(np.cross(e1, e2), axis=1); mitt = V[I].mean(1); r = radie(mitt); vikt = A / r ** 2; n = int(vikt.sum() * tat / 3.1); n = min(n, 420000)
    t = rg.choice(len(I), n, p=vikt / vikt.sum()); u, v = rg.random(n), rg.random(n); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; P = V[I[t, 0]] + e1[t] * u[:, None] + e2[t] * v[:, None]; R = radie(P); pri = rg.random(n); kvar = np.ones(n, bool); vald = np.zeros(n, bool)
    for _ in range(12): # maximal spridning utan att hamna för nära
        i = np.flatnonzero(kvar)
        if not len(i): break
        tr = cKDTree(P[i] / 1.); pa = tr.query_pairs(R[i].max() * 1.02, output_type='ndarray'); d = np.linalg.norm(P[i[pa[:, 0]]] - P[i[pa[:, 1]]], axis=1); ok = d < np.minimum(R[i[pa[:, 0]]], R[i[pa[:, 1]]]); pa = i[pa[ok]]; hog = np.zeros(n); np.maximum.at(hog, pa[:, 0], pri[pa[:, 1]]); np.maximum.at(hog, pa[:, 1], pri[pa[:, 0]]); ny = kvar & (pri > hog); vald |= ny; kvar &= ~ny
        bort = np.zeros(n, bool); bort[pa[ny[pa[:, 0]], 1]] = True; bort[pa[ny[pa[:, 1]], 0]] = True; kvar &= ~bort
    C = P[vald]; RC = R[vald]
    for _ in range(3): # jämna ut så att fjällen blir lika sexhörniga
        tr = cKDTree(C); d, j = tr.query(P, k=4, workers=2); q = np.argmin(d / RC[j], axis=1); j = j[np.arange(n), q]; s = np.zeros_like(C); np.add.at(s, j, P); a = np.bincount(j, minlength=len(C)); s = s / np.maximum(a, 1)[:, None]; _, nara = cKDTree(P).query(s, workers=2); C = P[nara]; RC = radie(C)
    return C, RC
def fjall(P, C, RC, topp=.5):
    d, j = cKDTree(C).query(P, k=5, workers=3); d = d / RC[j]; o = np.argsort(d, axis=1); d = np.take_along_axis(d, o, 1); j = np.take_along_axis(j, o, 1); k = (d[:, 1] ** 2 - d[:, 0] ** 2) * .5; return j[:, 0], np.clip(k / topp, 0, 1), d[:, 0]

# ---------- Sorter: vad varje färg i figuren är gjord av ----------
from sorter import SORT, STANDARD, FIG
TY_ = ['hud', 'mage', 'horn', 'klo', 'tagg', 'lock', 'slat', 'mun', 'tunga', 'tand', 'tyg', 'stick', 'har', 'lader', 'gummi', 'tra', 'metall', 'pals', 'skinn', 'plast', 'denim', 'sten', 'halm', 'fena', 'mansk', 'frans', 'ribb', 'filt', 'duk', 'strumpa', 'snore', 'stubb', 'krull', 'len', 'krage', 'skal', 'snabel', 'platta', 'kam', 'segel', 'vinge', 'drakt']
import sakyta; TY_ += [t for t in sakyta.NYA if t not in TY_]
def sort_av(id, r):
    if r.get('ty'): return {'plast': 'plast2', 'metall': 'metall2', 'slat': 'slat2'}.get(r['ty'], r['ty']) if id.startswith('ting-') else r['ty']
    return SORT.get(id, {}).get(r['c'].lower(), STANDARD.get(r['c'].lower(), SORT.get(id, {}).get('*', 'hud')))

def zfram(kod, x, y, z1=3., z0=-1.):
    z = np.linspace(z1, z0, 900); d = np.array([sdf.yta0(*kod, x, y, q) for q in z]); i = np.flatnonzero(d < 0); return z[i[0]] if len(i) else 0.
def munnen(x, l): # gör en riktig öppen mun med tänder och tunga i stället för en påklistrad bild
    m = x.get('mun')
    if not m or m.get('ingen'): return [], None
    y, z, b, h = m['y'], m['z'], m['b'], m['h'] * m.get('hk', .8); R = b * m.get('bage', 2.6); kod = sdf.koda([r for r in l if not r.get('farg')]); zs = zfram(kod, 0, y - h * .3); dj = m.get('djup', b * 1.1); B = {n[0]: i for i, n in enumerate(x['ben'])}; kak = B.get('kak', B['huvud']); hu = B['huvud']; ut = []
    ut.append(dict(typ='mun', q=[0, y, zs - dj, b, h, R, .12], c='#7a1f2b', k=m.get('lapp', .035), ben=hu, bort=1, fyll=1, ty='mun'))
    over = lambda u: y - h * .12 + u * u / 2 / R
    ut.append(dict(typ='e', q=[0, y - h * .74, zs - dj * .52, b * .6, h * .34, dj * .42], c='#e8707a', k=.02, ben=kak, sen=1, ty='tunga'))
    zt = lambda u: zfram(kod, u, over(u) - h * .1)
    if m.get('tand') == 'hugg':
        for u, L, r in ((-.52, .62, .17), (.52, .62, .17), (-.26, .34, .12), (.26, .34, .12), (0, .3, .11), (-.74, .34, .1), (.74, .34, .1)): u_ = u * b; ut.append(dict(typ='c', q=[u_, over(u_) + h * .12, zt(u_) - h * .34, u_ * .98, over(u_) - h * L, zt(u_) - h * .2, h * r, h * .035], c='#fffaf0', k=.006, ben=hu, sen=1, ty='tand'))
        for u in (-.36, .36): u_ = u * b; ut.append(dict(typ='c', q=[u_, y - h * 1.02 + u_ * u_ * 1.4, zt(u_) - h * .36, u_, y - h * .62 + u_ * u_ * 1.4, zt(u_) - h * .3, h * .13, h * .035], c='#fffaf0', k=.006, ben=kak, sen=1, ty='tand'))
    else:
        n = 10; pt = [(-.7 + 1.4 * i / n) * b for i in range(n + 1)]
        for i in range(n):
            for dy, r in ((.0, .15), (-.17, .13)): u, v = pt[i], pt[i + 1]; ra = lambda q: h * r * (1 - .45 * abs(q / b) ** 3); ut.append(dict(typ='c', q=[u, over(u) + h * dy, zt(u) - h * .3, v, over(v) + h * dy, zt(v) - h * .3, ra(u), ra(v)], c='#fffaf0', k=.012, ben=hu, sen=1, ty='tand', rad=1))
    return ut, dict(y=y, b=b, h=h, R=R, zs=zs, dj=dj, over=over, kak=kak, hu=hu)

def vikterna(id, x, l, kod, V, M, fig): # ben: varje punkt följer närmaste form
    TY, Q, K, GR = kod; add = np.flatnonzero(GR == 0); sen = np.flatnonzero(GR == 3); nb = len(x['ben']); led = np.array([l[i].get('led', x['led']) for i in range(len(l))])
    def lagg(sel, P):
        D = avst(TY, Q, sel, P); mi = D.min(1, keepdims=True); w = np.exp(-(D - mi) / led[sel]); U = np.zeros((len(P), nb))
        for j, i in enumerate(sel): b = l[i]['ben']; U[:, b] = np.maximum(U[:, b], w[:, j])
        return U, mi[:, 0]
    W, _ = lagg(add, V)
    if M: # munnens insida: övre halvan följer huvudet, nedre halvan käken
        u = V[:, 0]; yc = M['over'](u) - M['h'] * .42; s = M['h'] * .08 + .5 * np.maximum(0, np.abs(u) - .72 * M['b']); wk = steg(-1, 1, (yc - V[:, 1]) / s); nara = steg(M['h'] * 1.5, M['h'] * .9, np.hypot(u / M['b'] * M['h'], V[:, 1] - M['y'])) * steg(-.05 * M['b'], .15 * M['b'], V[:, 2] - (M['zs'] - M['dj'] - .09 * M['b'])); hk = np.maximum(W[:, M['hu']], W[:, M['kak']]); W[:, M['kak']] = W[:, M['kak']] * (1 - nara) + wk * nara; W[:, M['hu']] = W[:, M['hu']] * (1 - nara) + (1 - wk) * nara
    if len(sen): kod0 = tuple(a[GR != 3] for a in kod); U, ds = lagg(sen, V); dc = falt_n(*kod0, V); inne = (ds < dc - .0015); W[inne] = U[inne]
    if 'ben' in fig: W = fig['ben'](V, W, x)
    o = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, o, 1); w[w < .02] = 0; w /= w.sum(1, keepdims=True); return o.astype(np.uint8), w

def farglagg(id, x, l, kod, srt, P, n, M, fig, sk, V0, I0, ao): # färg, sort och struktur i varje bildpunkt
    TY, Q, K, GR = kod; add = np.flatnonzero(GR == 0); sen = np.flatnonzero(GR == 3); c_ = np.array([lin(r['c']) for r in l]); mjj = np.array([r.get('mj') or x['mjuk'] for r in l]); D = avst(TY, Q, add, P); mi = D.min(1, keepdims=True); ip = add[D.argmin(1)]; w = np.exp(-(D - mi) / np.minimum(mjj[add][None, :], mjj[ip][:, None]) * 1.6); w /= w.sum(1, keepdims=True); c = w @ c_[add]; T = np.zeros((len(P), len(TY_)), np.float32); sorter_ = np.array([TY_.index(s) for s in srt])
    for j, i in enumerate(add): T[:, sorter_[i]] += w[:, j]
    D2 = np.full(len(P), 9.); D3 = np.full(len(P), 9.); eg = sorter_[ip]
    for j, i in enumerate(add): f = sorter_[i] != eg; g = D[:, j] - mi[:, 0]; D2[f] = np.minimum(D2[f], g[f]); f = i != ip; D3[f] = np.minimum(D3[f], g[f])
    for i in np.flatnonzero(GR == 4):
        r = l[i]; e = avst(TY, Q, np.array([i]), P)[:, 0]; ka = r.get('kant') or fig.get('kant', .02); u = steg(0, 1, .5 - e / ka) * r.get('styrka', 1); c = mix(c, c_[i], u)
        if r.get('ty') or srt[i] not in ('hud',): T *= (1 - u)[:, None]; T[:, sorter_[i]] += u
    du = np.array(falt_n(TY[GR == 0], Q[GR == 0], K[GR == 0], GR[GR == 0], P)); u0 = .003 * sk; u1 = .016 * sk
    for i in np.flatnonzero(GR == 1):
        if not l[i].get('fyll'): continue
        e = np.abs(avst(TY, Q, np.array([i]), P)[:, 0]); u = steg(u0, u1, -du) * (e < (.05 if srt[i] == 'mun' else .03) * sk); c = mix(c, c_[i], u); T *= (1 - u)[:, None]; T[:, TY_.index('mun' if srt[i] == 'mun' else 'slat')] += u
    if len(sen): kod0 = tuple(a[GR != 3] for a in kod); Ds = avst(TY, Q, sen, P); dc = falt_n(*kod0, P); js = Ds.argmin(1); f = Ds.min(1) < dc - .0008 * sk; c[f] = c_[sen[js[f]]]; T[f] = 0; T[f, sorter_[sen[js[f]]]] = 1; ip[f] = sen[js[f]]; D2[f] = np.abs(Ds.min(1)[f] - dc[f])
    # läge längs formen (0 = rot, 1 = spets)
    q = Q[ip]; t = np.zeros(len(P)); f = TY[ip] == 2; ba = q[:, 3:6] - q[:, :3]; t[f] = np.clip(((P[f] - q[f, :3]) * ba[f]).sum(1) / ((ba[f] ** 2).sum(1) + 1e-9), 0, 1); f = (TY[ip] == 0) | (TY[ip] == 1); t[f] = np.clip((P[f, 1] - q[f, 1]) / (np.maximum(q[f, 3:6].max(1), 1e-3)) * .5 + .5, 0, 1); tt = np.array([r.get('tt', [0, 1]) for r in l]); t = tt[ip, 0] + (tt[ip, 1] - tt[ip, 0]) * t
    k = dict(id=id, P=P, N=n, c=c, T=T, ip=ip, t=t, D2=D2, D3=D3, l=l, x=x, V=V0, I=I0, M=M, ao=ao, Q=Q, TY=TY, sk=sk, srt=srt, alfa=None); from sorter import mala; return (*mala(k, fig), k['alfa'])

def baka(id, S=1024, delar=None, ut='ut', visa=True, skala=None, extra=()): # delar: flera kroppar på samma skelett och i samma bild
    t0 = time.time(); pr = lambda *a: visa and print(f'{time.time() - t0:5.1f} s', *a, flush=True); D = []
    for z, d in enumerate(delar or [id]):
        x = sdf.las(d); l = x['l']; fig = FIG.get(d, {}); mu, M = munnen(x, l); l = l + mu; kod = sdf.koda(l); cell = fig.get('cell') or x.get('cell') or .04; V0, I0, N0 = sdf.bygg_nat(kod, l, cell); V, I, N = glesa(kod, V0, I0, fig.get('tri', 26000)); srt = [sort_av(d, r) for r in l]
        D.append(dict(d=d, z=z, x=x, l=l, fig=fig, M=M, kod=kod, V0=V0, I0=I0, V=V, I=I, N=N, srt=srt, cell=cell, w=vikterna(d, x, l, kod, V, M, fig) if x.get('ben') else None))
    pr(id, *(f"{len(q['V'])}" for q in D), 'punkter'); sk = skala or FIG.get(id, {}).get('skala', 1.)
    alla = [q['kod'] for q in D] + [sdf.koda(sdf.las(e)['l']) for e in extra]; ofs = np.cumsum([0] + [len(k[0]) for k in alla]); kod_ = tuple(np.concatenate([k[a] for k in alla]) for a in range(4)); V = np.concatenate([q['V'] for q in D]); N = np.concatenate([q['N'] for q in D]); n0_ = np.cumsum([0] + [len(q['V']) for q in D]); I = np.concatenate([q['I'] + n0_[i] for i, q in enumerate(D)]); zon = np.concatenate([np.full(len(q['V']), q['z'], float) for q in D]); w = None if D[0]['w'] is None else tuple(np.concatenate([q['w'][a] for q in D]) for a in range(2))
    rg = np.random.default_rng(3); v = rg.normal(size=(40, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; ao = sdf.skuggor(*kod_, ofs, V, N, v, np.array([.02, .05, .1, .19, .34]) * sk); pr('skuggor')
    m, J, uv, nch, tpu = vik(V, I, N, S); pr('utvikt', nch, 'bitar', f'{tpu:.0f} bildpunkter per enhet')
    mask, P_, N_, X, L = rastra(uv, J, V[m], N[m], np.c_[ao, zon][m], S); ok = mask > 0; P = P_[ok]; n0 = N_[ok]; n0 /= np.linalg.norm(n0, axis=1)[:, None] + 1e-9; zz = np.round(X[..., 1][ok]).astype(int); aoo = X[..., 0][ok]; c = np.zeros((len(P), 3)); h = np.zeros(len(P)); r = np.full(len(P), .5); alfa = np.ones(len(P)); harAlfa = False
    for q in D:
        f = zz == q['z']; p = P[f]; kod = q['kod']
        for _ in range(2): d = np.clip(falt_n(*kod, p), -q['cell'], q['cell']); p = p - n0[f] * d[:, None]
        c[f], h[f], r[f], a = farglagg(q['d'], q['x'], q['l'], kod, q['srt'], p, grad_n(*kod, p, .004 * sk), q['M'], q['fig'], q['fig'].get('skala', sk), q['V0'], q['I0'], aoo[f])
        if a is not None: alfa[f] = a; harAlfa = True
    pr('målat', len(P))
    # strukturen blir lutningar, groparna blir mörkare
    H = np.zeros((S, S)); H[ok] = h; g = lutning(H, mask, L); g = np.clip(g, -1.6, 1.6); ln = (1 + g[..., 0] ** 2 + g[..., 1] ** 2) ** -.5; nx, ny = -g[..., 0] * ln, -g[..., 1] * ln; W = ok.astype(float); cav = np.zeros((S, S))
    for s, a in ((2.2 * S / 1024, .5), (7 * S / 1024, .5)): b = nd.gaussian_filter(H * W, s) / np.maximum(nd.gaussian_filter(W, s), 1e-3); cav += a * np.clip((H - b) * tpu / (s * 1.1), -1, 1)
    A = np.clip(X[..., 0], 0, 1) * np.clip(1 + cav * .9, .35, 1.12); C = np.zeros((S, S, 3)); C[ok] = c * np.clip(1 + cav[ok] * .55, .5, 1.12)[:, None]; R_ = np.zeros((S, S)); R_[ok] = r; i = nd.distance_transform_edt(~ok, return_distances=False, return_indices=True); fyll = lambda a: a[i[0], i[1]]; C, A, R_, nx, ny = map(fyll, (C, A, R_, nx, ny)); os.makedirs(ut, exist_ok=True)
    b8 = lambda a: np.clip(a * 255 + .5, 0, 255).astype(np.uint8); fa = b8(srgb(C)); bild = Image.fromarray(fa)
    if harAlfa: a2 = np.zeros((S, S)); a2[ok] = alfa; bild = Image.fromarray(np.dstack([fa, b8(fyll(a2))]))
    bild.convert('RGB').save(f'{ut}/{id}-f.webp', quality=FIG.get(id, {}).get('kf', 86), method=6); harAlfa and bild.getchannel('A').convert('RGB').save(f'{ut}/{id}-m.webp', quality=82, method=6); ruta = np.vstack([np.hstack([b8(nx * .5 + .5), b8(ny * .5 + .5)]), np.hstack([b8(np.clip(A, 0, 1)), b8(R_)])]); Image.fromarray(ruta, 'L').convert('RGB').save(f'{ut}/{id}-n.webp', quality=FIG.get(id, {}).get('kn', 80), method=6)
    skriv(f'{ut}/{id}.json', V[m], N[m], uv, J, None if w is None else (w[0][m], w[1][m]), dict(mun=any(bool(q['M']) for q in D), **({'me': 1} if harAlfa and id.startswith('ting-') else {}), **({'ma': 1} if harAlfa else {})), zon[m].astype(np.uint8) if len(D) > 1 else None); pr('klart', *(f'{os.path.getsize(f"{ut}/{id}{e}") // 1024} kB' for e in ('.json', '-f.webp', '-n.webp')))

# ---------- Spara nätet litet ----------
def skriv(fil, V, N, uv, I, vikter, mer, zon=None):
    lo, hi = V.min(0), V.max(0); bit = []
    def delta(a, bitar=16): # skillnaden mot förra värdet, höga och låga byte för sig
        a = a.astype(np.int64); d = np.diff(a, prepend=0) & 65535; bit.append((d & 255).astype(np.uint8).tobytes()); bit.append((d >> 8).astype(np.uint8).tobytes())
    p = np.round((V - lo) / (hi - lo) * 65535)
    for a in range(3): delta(p[:, a])
    s = np.abs(N).sum(1); o = N[:, :2] / s[:, None]; neg = N[:, 2] < 0; o2 = (1 - np.abs(o[:, ::-1])) * np.where(o >= 0, 1, -1); o[neg] = o2[neg]
    for a in range(2): delta(np.round((o[:, a] * .5 + .5) * 4095))
    for a in range(2): delta(np.round(np.clip(uv[:, a], 0, 1) * 65535))
    i = I.reshape(-1).astype(np.int64); d = np.diff(i, prepend=0); z = np.where(d < 0, -d * 2 - 1, d * 2); stor = z.max() > 65535
    for q in range(2 if stor else 1): y = (z >> 16 if q else z & 65535); bit.append((y & 255).astype(np.uint8).tobytes()); bit.append((y >> 8).astype(np.uint8).tobytes())
    h = dict(n=len(V), m=int(I.size), lo=[round(float(a), 5) for a in lo], hi=[round(float(a), 5) for a in hi], **mer)
    if stor: h['x'] = 1
    if vikter: h['s'] = 1; [bit.append(vikter[0][:, a].tobytes()) for a in range(4)]; w = np.round(vikter[1] * 255).astype(np.uint8); [bit.append(w[:, a].tobytes()) for a in range(4)]
    if zon is not None: h['z'] = 1; bit.append(zon.tobytes())
    json.dump(dict(h=h, z=base64.b64encode(zlib.compress(b''.join(bit), 9)).decode()), open(fil, 'w'))

SAMMAN = {'barn': dict(delar=['barn-hud', 'barn-troja', 'barn-byxor', 'barn-skor', 'barn-bryn'], S=1536)}
if __name__ == '__main__':
    for id in sys.argv[1].split(','):
        o = SAMMAN.get(id, {}); S = int(sys.argv[2]) if len(sys.argv) > 2 else o.get('S') or FIG.get(id, {}).get('S', 1024); baka(id, S, o.get('delar'), extra=FIG.get(id, {}).get('extra', ()))
