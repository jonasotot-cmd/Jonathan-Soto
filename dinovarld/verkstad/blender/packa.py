# python packa.py namn [kvalitet] [bredd]  – råbild → färdig bild + data för appen (djup, vind, vatten, skuggans mörker, omgivningsljus)
import sys, os, json, base64, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import foto
from scipy.ndimage import median_filter, gaussian_filter, map_coordinates
from PIL import Image
if sys.argv[1].startswith(('oar-', 'bana-')): import subprocess; os.makedirs('fardig', exist_ok=True); sys.exit(subprocess.run([sys.executable, '-I', 'packa_o.py', sys.argv[1], f'fardig/{sys.argv[1]}.webp', '84']).returncode)
namn = sys.argv[1]; kval = int(sys.argv[2]) if len(sys.argv) > 2 else 82; ut = os.environ.get('UT', 'fardig'); os.makedirs(ut, exist_ok=True); varld = os.environ.get('VARLD', namn.split('-')[0])
def FOTO():
    g = {}
    for r in open(f'v_{varld}.py').read().split('\n'):
        if r.startswith('FOTO'): exec(r, g)
    vy = namn.split('-')[1] if '-' in namn else ''; f = dict(g['FOTO']); f.update(g.get('FOTO_' + vy, {})); return f
def oppning(P):  # dagsljus genom hålet i grottans vägg: himmel, kullar och ett sken på stenen runt om
    from scipy.ndimage import label
    m = ~(np.nan_to_num(P['Depth'], nan=1e9, posinf=1e9) < 900); lab, n = label(m); C = P['Combined'].copy(); h, w = m.shape; k = w / 2400
    for i in range(1, n + 1):
        y, x = np.nonzero(lab == i)
        if len(y) < w * h * 1e-4: continue
        gammal = np.median(C[y, x], 0); Y, X = np.mgrid[0:h, 0:w].astype(np.float32); t = np.clip((Y - y.min()) / max(1, y.max() - y.min()), 0, 1)[..., None]; u = (X - x.min()) / max(1, y.max() - y.min())
        ny = foto.lin('#8fd0ff') * .62 * (1 - t) + foto.lin('#ffe6ae') * .95 * t; kulle = lambda bas, a, f, p: np.clip((t[..., 0] - (bas - a * np.sin(u * f + p))) * (y.max() - y.min()) / (3 * k), 0, 1)[..., None]
        for bas, a, f, p, c, s_ in ((.7, .07, 2.6, .4, '#b9dc9c', .62), (.86, .06, 3.7, 2., '#8cc76a', .55)): q = kulle(bas, a, f, p); ny = ny * (1 - q) + foto.lin(c) * s_ * q
        v = np.clip(gaussian_filter((lab == i).astype(np.float32), .75 * k), 0, 1); C = C + v[..., None] * (ny - gammal); P['Mist'] = P['Mist'] * (1 - v)
        C = C + (gaussian_filter(v, w * .010) * .30 + gaussian_filter(v, w * .035) * .34)[..., None] * foto.lin('#ffdca8') * (1 - v)[..., None]
    P['Combined'] = np.maximum(C, 0); return P
J = json.load(open(f'data/{namn}.json')); P = foto.las(f'ra/{namn}.exr'); P = oppning(P) if varld == 'grotta' and 'Depth' in P else P; F = FOTO(); s = foto.framkalla(P, **F); b = int(sys.argv[3]) if len(sys.argv) > 3 else s.shape[1]
im = Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype(np.uint8)); im = im if b == s.shape[1] else im.resize((b, round(b * s.shape[0] / s.shape[1])), Image.LANCZOS); im.save(f'{ut}/{namn}.webp', quality=kval, method=6)
h, w = s.shape[:2]; nx, ny = J['nx'], J['ny']; yy, xx = np.meshgrid(np.linspace(0, h - 1, ny), np.linspace(0, w - 1, nx), indexing='ij'); prov = lambda a: map_coordinates(a, [yy, xx], order=1, mode='nearest')
D = np.minimum(np.nan_to_num(P['Depth'], nan=1e4, posinf=1e4), 240.); k = max(3, int(w / 900 * 3) | 1); D = prov(median_filter(D, k)) if k <= 9 else prov(median_filter(D[::2, ::2], 5).repeat(2, 0).repeat(2, 1)[:h, :w])
fil = f'data/{namn}-mark.npy'
if os.path.exists(fil):  # det som bara är gräs och blommor räknas som mark, så att fötterna syns
    g = np.load(fil); c = np.array(J['p'], float); f = np.array(J['m'], float) - c; f /= np.linalg.norm(f); r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); up = np.cross(r, f); u, v = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(1, -1, ny)); d = f + r * (u * J['hx'])[..., None] + up * (v * J['hy'])[..., None]; y1 = c[1] + D * d[..., 1]; y0 = c[1] + g * d[..., 1]; m = (g > 0) & (y1 - y0 < J.get('gras', .55)); D = np.where(m, g, D)
q = np.round(np.clip(2.5 / D, 0, 1) * 65535).astype('<u2'); C = P['Combined'] @ np.array([.2126, .7152, .0722], np.float32); so = P.get('Combined_sol'); sk = 1 - np.clip((so @ np.array([.2126, .7152, .0722], np.float32)) / np.maximum(C, 1e-4), 0, .92) if so is not None else C * 0 + .6
sm = lambda a, r: prov(gaussian_filter(np.nan_to_num(a), r * w / 1000)); by = lambda a: np.round(np.clip(a, 0, 1) * 255).astype(np.uint8); T = np.stack([by(sm(P['vind'], 2.5)), by(sm(P['vatten'], 2)), by(sm(sk, 6))], -1)
J['d'] = base64.b64encode(q.tobytes()).decode(); J['t'] = base64.b64encode(T.tobytes()).decode(); J['ex'] = F.get('ex', 1.); f = f'ra/{namn}-ljus.exr'
if os.path.exists(f):
    L = foto.las(f)['Combined'] * F.get('ex', 1.) * np.asarray(F.get('varme', (1, 1, 1))); M = np.load('riktning.npy'); H, B = 32, 64; y, x = np.mgrid[0:H, 0:B]; el = (.5 - (y + .5) / H) * np.pi; az = ((x + .5) / B - .5) * 2 * np.pi; t = np.stack([np.cos(el) * np.cos(az), np.sin(el), np.cos(el) * np.sin(az)], -1); b3 = np.stack([t[..., 0], -t[..., 2], t[..., 1]], -1); i = np.argmax(np.einsum('hwc,yxc->yxhw', M, b3).reshape(H, B, -1), -1)
    G = np.stack([gaussian_filter(L[..., k], 1.2, mode=('nearest', 'wrap')) for k in range(3)], -1); E = np.minimum(G.reshape(-1, 3)[i], 40.); e = np.ceil(np.log2(np.maximum(E.max(-1), 1e-6))); R = np.concatenate([np.round(E / 2. ** e[..., None] * 255), (e + 128)[..., None]], -1).astype(np.uint8); J['env'] = base64.b64encode(R[::-1].tobytes()).decode(); print('ljus medel', E.mean((0, 1)).round(2), 'max', E.max().round(1))
json.dump(J, open(f'{ut}/{namn}.json', 'w'), separators=(',', ':')); print(namn, im.size, f'bild {os.path.getsize(f"{ut}/{namn}.webp") // 1024} kB', f'data {os.path.getsize(f"{ut}/{namn}.json") // 1024} kB', 'ljushet', s.mean((0, 1)).round(2), 'skugga', T[..., 2].mean().round() / 255)
