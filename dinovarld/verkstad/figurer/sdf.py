# Mjuka former som avståndsfält: räknar yta, nät, normaler, ben och skuggor. Samma former som appens "lera", men snabbt och fint.
import numpy as np, json
from numba import njit, prange
KOD = {'e': 0, 'er': 1, 'c': 2, 'b': 3, 't': 4, 'mun': 5}

@njit(fastmath=True, inline='always', cache=True)
def ellips(x, y, z, a, b, c):
    ia, ib, ic = 1 / a, 1 / b, 1 / c; u, v, w = x * ia, y * ib, z * ic; k0 = (u * u + v * v + w * w) ** .5
    if k0 < 1e-4: return -min(a, b, c)
    k1 = ((u * ia) ** 2 + (v * ib) ** 2 + (w * ic) ** 2) ** .5
    return k0 * (k0 - 1) / k1

@njit(fastmath=True, cache=True)
def prim(ty, q, x, y, z):
    if ty == 0: return ellips(x - q[0], y - q[1], z - q[2], q[3], q[4], q[5])
    if ty == 1:
        x -= q[0]; y -= q[1]; z -= q[2]
        return ellips(q[6] * x + q[7] * y + q[8] * z, q[9] * x + q[10] * y + q[11] * z, q[12] * x + q[13] * y + q[14] * z, q[3], q[4], q[5])
    if ty == 2:
        bx, by, bz = q[3] - q[0], q[4] - q[1], q[5] - q[2]; r1, r2 = q[6], q[7]; x -= q[0]; y -= q[1]; z -= q[2]
        l2 = bx * bx + by * by + bz * bz
        if l2 < 1e-10: return (x * x + y * y + z * z) ** .5 - r1
        rr = r1 - r2; a2 = l2 - rr * rr; il2 = 1 / l2; s = (1. if rr > 0 else -1. if rr < 0 else 0.) * rr * rr
        t = x * bx + y * by + z * bz; p = t - l2; u, v, w = x * l2 - bx * t, y * l2 - by * t, z * l2 - bz * t
        x2 = u * u + v * v + w * w; y2 = t * t * l2; z2 = p * p * l2; k = s * x2
        if (1. if p > 0 else -1.) * a2 * z2 > k: return (x2 + z2) ** .5 * il2 - r2
        if (1. if t > 0 else -1.) * a2 * y2 < k: return (x2 + y2) ** .5 * il2 - r1
        return ((x2 * a2 * il2) ** .5 + t * rr) * il2 - r1
    if ty == 3:
        x -= q[0]; y -= q[1]; z -= q[2]; r = q[6]
        u = abs(q[7] * x + q[8] * y + q[9] * z) - q[3] + r; v = abs(q[10] * x + q[11] * y + q[12] * z) - q[4] + r; w = abs(q[13] * x + q[14] * y + q[15] * z) - q[5] + r
        a, b, c = max(u, 0.), max(v, 0.), max(w, 0.)
        return (a * a + b * b + c * c) ** .5 + min(max(u, v, w), 0.) - r
    if ty == 4:
        x -= q[0]; y -= q[1]; z -= q[2]; p = (x * x + z * z) ** .5 - q[3]
        return (p * p + y * y) ** .5 - q[4]
    if ty == 5: # munhåla: x-mitt, y, z bak, b, h, R (smajlbåge), lyft
        yy = y - q[1]; b, h, R = q[3], q[4], q[5]
        k0 = ((x / b) ** 2 + (yy / h) ** 2) ** .5; k1 = ((x / b / b) ** 2 + (yy / h / h) ** 2) ** .5
        e = k0 * (k0 - 1) / k1 if k0 > 1e-4 else -min(b, h)
        cy = yy - (R - h * q[6]); d = R - (x * x + cy * cy) ** .5
        return max(max(e, d), q[2] - z)
    return 9e9

@njit(fastmath=True, cache=True)
def smin(a, b, k):
    h = k - abs(a - b)
    return min(a, b) - (h * h / k * .25 if h > 0 else 0.)

@njit(fastmath=True, cache=True)
def falt(TY, Q, K, GR, x, y, z):
    d = 9e9; forst = True
    for i in range(len(TY)):
        if GR[i] == 0:
            e = prim(TY[i], Q[i], x, y, z)
            if forst: d = e; forst = False
            else: d = smin(d, e, K[i])
    for i in range(len(TY)):
        if GR[i] == 1:
            e = -prim(TY[i], Q[i], x, y, z); h = K[i] - abs(d - e); d = max(d, e) + (h * h / K[i] * .25 if h > 0 else 0.)
    for i in range(len(TY)):
        if GR[i] == 2: d = max(d, prim(TY[i], Q[i], x, y, z))
    for i in range(len(TY)):
        if GR[i] == 3: d = smin(d, prim(TY[i], Q[i], x, y, z), K[i])
    return d

@njit(fastmath=True, cache=True)
def yta0(TY, Q, K, GR, x, y, z): # bara de vanliga formerna, utan hål
    d = 9e9; forst = True
    for i in range(len(TY)):
        if GR[i] == 0:
            e = prim(TY[i], Q[i], x, y, z)
            if forst: d = e; forst = False
            else: d = smin(d, e, K[i])
    return d

@njit(parallel=True, fastmath=True, cache=True)
def falt_n(TY, Q, K, GR, P):
    n = len(P); ut = np.empty(n)
    for i in prange(n): ut[i] = falt(TY, Q, K, GR, P[i, 0], P[i, 1], P[i, 2])
    return ut

@njit(parallel=True, fastmath=True, cache=True)
def grad_n(TY, Q, K, GR, P, e):
    n = len(P); G = np.empty((n, 3))
    for i in prange(n):
        x, y, z = P[i, 0], P[i, 1], P[i, 2]
        a = falt(TY, Q, K, GR, x + e, y - e, z - e); b = falt(TY, Q, K, GR, x - e, y - e, z + e); c = falt(TY, Q, K, GR, x - e, y + e, z - e); d = falt(TY, Q, K, GR, x + e, y + e, z + e)
        gx, gy, gz = a - b - c + d, -a - b + c + d, -a + b - c + d; l = (gx * gx + gy * gy + gz * gz) ** .5 + 1e-12
        G[i, 0] = gx / l; G[i, 1] = gy / l; G[i, 2] = gz / l
    return G

@njit(parallel=True, fastmath=True, cache=True)
def rutfalt(TY, Q, K, GR, lo, cell, nx, ny, nz):
    F = np.empty((nz + 1, ny + 1, nx + 1), np.float32); gr = 4 * cell * 1.05
    for kb in prange(nz // 4 + 1):
        k = kb * 4
        for j in range(0, ny + 1, 4):
            for i in range(0, nx + 1, 4):
                c = falt(TY, Q, K, GR, lo[0] + (i + 1.5) * cell, lo[1] + (j + 1.5) * cell, lo[2] + (k + 1.5) * cell); nara = abs(c) < gr
                for c3 in range(k, min(k + 4, nz + 1)):
                    for c2 in range(j, min(j + 4, ny + 1)):
                        for c1 in range(i, min(i + 4, nx + 1)):
                            F[c3, c2, c1] = falt(TY, Q, K, GR, lo[0] + c1 * cell, lo[1] + c2 * cell, lo[2] + c3 * cell) if nara else c
    return F

@njit(cache=True)
def ytnat(F, lo, cell):
    nz, ny, nx = F.shape[0] - 1, F.shape[1] - 1, F.shape[2] - 1; idx = -np.ones((nz, ny, nx), np.int32); V = []; I = []
    kant = ((0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)); h = np.zeros(8)
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                m = 0
                for q in range(8):
                    h[q] = F[k + (q >> 2), j + (q >> 1 & 1), i + (q & 1)]
                    if h[q] < 0: m |= 1 << q
                if m == 0 or m == 255: continue
                x = y = z = 0.; c = 0
                for a, b in kant:
                    if (h[a] < 0) != (h[b] < 0):
                        t = h[a] / (h[a] - h[b]); x += (a & 1) + ((b & 1) - (a & 1)) * t; y += (a >> 1 & 1) + ((b >> 1 & 1) - (a >> 1 & 1)) * t; z += (a >> 2) + ((b >> 2) - (a >> 2)) * t; c += 1
                idx[k, j, i] = len(V); V.append((lo[0] + (i + x / c) * cell, lo[1] + (j + y / c) * cell, lo[2] + (k + z / c) * cell))
    for k in range(1, nz):
        for j in range(1, ny):
            for i in range(1, nx):
                s = F[k, j, i] < 0
                for ax in range(3):
                    if ax == 0:
                        if s == (F[k, j, i + 1] < 0): continue
                        a, b, c, d = idx[k - 1, j - 1, i], idx[k - 1, j, i], idx[k, j, i], idx[k, j - 1, i]
                    elif ax == 1:
                        if s == (F[k, j + 1, i] < 0): continue
                        a, b, c, d = idx[k - 1, j, i - 1], idx[k, j, i - 1], idx[k, j, i], idx[k - 1, j, i]
                    else:
                        if s == (F[k + 1, j, i] < 0): continue
                        a, b, c, d = idx[k, j - 1, i - 1], idx[k, j - 1, i], idx[k, j, i], idx[k, j, i - 1]
                    if min(a, b, c, d) < 0: continue
                    if s: I.append((a, b, c)); I.append((a, c, d))
                    else: I.append((a, c, b)); I.append((a, d, c))
    return np.array(V), np.array(I, np.int32)

@njit(parallel=True, fastmath=True, cache=True)
def avst(TY, Q, sel, P): # avstånd till var och en av de valda formerna
    n, m = len(P), len(sel); D = np.empty((n, m), np.float32)
    for i in prange(n):
        for j in range(m): D[i, j] = prim(TY[sel[j]], Q[sel[j]], P[i, 0], P[i, 1], P[i, 2])
    return D

@njit(fastmath=True, cache=True)
def falt_fl(TY, Q, K, GR, ofs, x, y, z): # flera delar: närmaste ytan av alla
    d = 9e9
    for i in range(len(ofs) - 1): a, b = ofs[i], ofs[i + 1]; d = min(d, falt(TY[a:b], Q[a:b], K[a:b], GR[a:b], x, y, z))
    return d

@njit(parallel=True, fastmath=True, cache=True)
def skuggor(TY, Q, K, GR, ofs, P, N, rikt, steg_): # hur mycket öppen himmel varje punkt ser (mjuk inramningsskugga)
    n = len(P); ut = np.empty(n)
    for i in prange(n):
        nx, ny, nz = N[i]; s = 0.; tot = 0.
        for r in range(len(rikt)):
            dx, dy, dz = rikt[r]; c = dx * nx + dy * ny + dz * nz
            if c < 0: dx -= 2 * c * nx; dy -= 2 * c * ny; dz -= 2 * c * nz; c = -c
            if c < .05: continue
            v = 1.
            for t in steg_:
                d = falt_fl(TY, Q, K, GR, ofs, P[i, 0] + dx * t, P[i, 1] + dy * t, P[i, 2] + dz * t); v = min(v, max(0., .5 + d / (t * .6)))
                if v <= 0: break
            s += v * c; tot += c
        ut[i] = s / tot
    return ut

def las(id, mapp='def'):
    x = json.load(open(f'{mapp}/{id}.json')); return x
def koda(l):
    n = len(l); TY = np.array([KOD[r['typ']] for r in l], np.int32); Q = np.zeros((n, 20)); K = np.array([max(r.get('k') or .02, 1e-3) for r in l], float)
    for i, r in enumerate(l): Q[i, :len(r['q'])] = r['q']
    GR = np.array([4 if r.get('farg') else 2 if r.get('krav') else 1 if r.get('bort') else 3 if r.get('sen') else 0 for r in l], np.int32)
    return TY, Q, K, GR
def ram(l):
    lo, hi = np.full(3, 9e9), np.full(3, -9e9)
    for r in l:
        if r.get('farg') or r.get('krav') or r.get('bort'): continue
        q = np.array(r['q'], float); t = r['typ']
        if t == 'e': a, b = q[:3] - q[3:6], q[:3] + q[3:6]
        elif t == 'er': m = max(q[3:6]); a, b = q[:3] - m, q[:3] + m
        elif t == 'c': a, b = np.minimum(q[:3] - q[6], q[3:6] - q[7]), np.maximum(q[:3] + q[6], q[3:6] + q[7])
        elif t == 'b': m = np.linalg.norm(q[3:6]); a, b = q[:3] - m, q[:3] + m
        elif t == 't': a, b = q[:3] - [q[3] + q[4], q[4], q[3] + q[4]], q[:3] + [q[3] + q[4], q[4], q[3] + q[4]]
        lo, hi = np.minimum(lo, a), np.maximum(hi, b)
    return lo, hi
def bygg_nat(kod, l, cell):
    lo, hi = ram(l); pad = cell * 2.2 + .06; lo = lo - pad; N = np.ceil((hi + pad - lo) / cell / 4).astype(int) * 4
    F = rutfalt(*kod, lo, cell, *N); V, I = ytnat(F, lo, cell)
    for _ in range(3):
        G = grad_n(*kod, V, cell * .3); d = np.clip(falt_n(*kod, V), -cell, cell); V = V - G * (d * .9)[:, None]
    # lösa smulor bort
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n = len(V); A = coo_matrix((np.ones(len(I) * 2), (np.r_[I[:, 0], I[:, 1]], np.r_[I[:, 1], I[:, 2]])), shape=(n, n)); _, lab = connected_components(A, directed=False); ant = np.bincount(lab); bra = ant[lab] > min(60, n * .01)
    ny = -np.ones(n, int); ny[bra] = np.arange(bra.sum()); I = I[bra[I[:, 0]]]; V = V[bra]; I = ny[I]
    return V, I.astype(np.int32), grad_n(*kod, V, cell * .35)
