# python packa_o.py råbild ut.webp [kvalitet] [bredd]  – bild med genomskinlig bakgrund (kartans öar, moln, träd vid banan)
import sys, os, json, math, numpy as np, OpenEXR
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import foto
from PIL import Image
f, ut = sys.argv[1], sys.argv[2]; kval = int(sys.argv[3]) if len(sys.argv) > 3 else 84; b = int(sys.argv[4]) if len(sys.argv) > 4 else 0
with OpenEXR.File(f'ra/{f}.exr', separate_channels=True) as x: ch = {k: np.asarray(v.pixels, np.float32) for k, v in x.channels().items()}
P = foto.las(f'ra/{f}.exr'); A = np.clip(ch[next(k for k in ch if k.endswith('Combined.A'))], 0, 1); g = {}
V = f.replace('prov-', '').split('-'); V = next(i for i in ('is', 'stad', 'rymd') if V[1].startswith(i)) if V[0] == 'bana' else V[0]
for r in open('v_' + V + '.py').read().split('\n'):
    if r.startswith('FOTO'): exec(r, g)
P['Combined'] = P['Combined'] / np.maximum(A, 1e-3)[..., None] * (A > .002)[..., None]; F = {**g['FOTO'], 'vinj': 0., 'skarpa': 0., **({'dis': None, 'glod': 0.} if 'bana' in f else {})}; s = foto.framkalla(P, **F)
# färgen sprids ut under kanten så att den inte blir mörk när bilden görs mindre
from scipy.ndimage import distance_transform_edt, gaussian_filter
fast = A > .6; i = distance_transform_edt(~fast, return_distances=False, return_indices=True); u = s[i[0], i[1]]; k = np.clip(A / .6, 0, 1)[..., None]; s = np.where(A[..., None] > .6, s, s * k * k + u * (1 - k * k)); s = np.clip(s + .3 * (s - np.stack([gaussian_filter(s[..., j], .8) for j in range(3)], -1)) * (A > .9)[..., None], 0, 1)
# BANAN: rutorna som rullar tonas ihop i skarven, och sakerna vid sidan packas i en enda bild
import re, json
m = re.search(r'bana-(is|stad|rymd)(vag|sida|ting)-l$', f)
if m and ut.endswith('.webp'):
    J = f'fardig/bana-{m[1]}.json'; Q = json.load(open(J)) if os.path.exists(J) else {}; H, B = s.shape[:2]
    if m[2] != 'ting':
        Lz, ov = dict(vag=(10.8, 1.6), sida=(17.6, 2.4))[m[2]]; n = round(H * Lz / (Lz + ov)); o = H - n; t = np.linspace(0, 1, o)[:, None, None]; t = t * t * (3 - 2 * t); r = s[:n].copy(); r[:o] = s[n:] * (1 - t) + s[:o] * t; im = Image.fromarray(np.round(np.clip(r, 0, 1) * 255).astype(np.uint8)); im = im.resize((B, B), Image.LANCZOS); im.save(ut, quality=80, method=6); print(ut, im.size, os.path.getsize(ut) // 1024, 'kB'); sys.exit()
    ppm = B / 27.2; k = math.cos(math.radians(9)); D_ = json.load(open(f'data/{f}.json')); ytop = lambda y: H / 2 - (y - 5.9) * k * ppm; al = np.round(A * 255).astype(np.uint8); al[al < 6] = 0; R = []
    for q in D_['ting']:
        x0, x1 = [int(np.clip(B / 2 + (q['x'] + e * q['b']) * ppm, 0, B)) for e in (-1, 1)]; y1 = int(min(H, ytop(q['y'] - .75))); y0 = int(max(0, ytop(q['y'] + (6.75 if q['y'] < 1 else 5.8)))); c = al[y0:y1, x0:x1]; yy, xx = np.nonzero(c); a, b_, d, e = xx.min(), xx.max() + 1, yy.min(), yy.max() + 1; R.append(dict(n=q['n'], x=x0 + a, y=y0 + d, w=int(b_ - a), h=int(e - d), ax=(B / 2 + q['x'] * ppm - x0 - a) / (b_ - a), ay=(y0 + e - ytop(q['y'])) / (e - d)))
    full = np.dstack([np.round(s * 255), al]).astype(np.uint8); W = 2048; X = Y = hr = 0; ut_ = Image.new('RGBA', (W, 2048)); G = 6
    for r in sorted(R, key=lambda r: -r['h']):
        if X + r['w'] + G > W: X = 0; Y += hr + G; hr = 0
        ut_.paste(Image.fromarray(full[r['y']:r['y'] + r['h'], r['x']:r['x'] + r['w']], 'RGBA'), (X, Y)); r['X'], r['Y'] = X, Y; X += r['w'] + G; hr = max(hr, r['h'])
    HH = Y + hr; ut_ = ut_.crop((0, 0, W, HH)); ut_.save(ut, quality=84, method=6, exact=True, alpha_quality=88); Q['ting'] = {r['n']: [round(v, 5) for v in (r['X'] / W, 1 - (r['Y'] + r['h']) / HH, r['w'] / W, r['h'] / HH, r['w'] / ppm, r['h'] / ppm / k, r['ax'], r['ay'])] for r in R}; json.dump(Q, open(J, 'w'), separators=(',', ':')); print(ut, ut_.size, os.path.getsize(ut) // 1024, 'kB', list(Q['ting'])); sys.exit()
im = Image.fromarray(np.dstack([np.round(s * 255), np.round(A * 255)]).astype(np.uint8), 'RGBA')
if b: im = im.resize((b, round(b * im.height / im.width)), Image.LANCZOS)
if ut.endswith('.png'): t = Image.new('RGBA', im.size, '#a8d4f4'); t.alpha_composite(im); t.convert('RGB').save(ut)
else: im.save(ut, quality=kval, method=6, exact=True, alpha_quality=88); print(ut, im.size, os.path.getsize(ut) // 1024, 'kB', 'syns', [int(q) for q in im.getchannel('A').getbbox()])
