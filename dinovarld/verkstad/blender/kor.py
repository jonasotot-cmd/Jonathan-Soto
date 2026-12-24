# python kor.py värld vy bredd prov [utnamn] [ljus]  – bygger världen och ritar en vy. "ljus" ritar också ljuset runt scenen.
import sys, os, time, importlib, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from vyer import VY
import bib
varld, vy, bredd, prov = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); ut = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] != 'ljus' else f'{varld}-{vy}'
t = time.time(); s = bib.ny(prov); mod = importlib.import_module('v_' + varld); v = {**VY.get(vy, {}), **getattr(mod, 'VY', {}).get(vy, {})}; bib.fro(sum(map(ord, varld)))
bib.kamera(v['p'], v['m'], v['hx'], v['hy'], bredd, **getattr(mod, 'KAM', {}).get(vy.split('-')[0], getattr(mod, 'KAM', {}).get('alla', {})))
bib.DATA.clear(); bib.MARK = None; mod.bygg(vy.split('-')[0], vy.endswith('h')); print(f'byggd {time.time() - t:.0f} s', flush=True)
for m in ('data', 'ra'): os.makedirs(m, exist_ok=True)
nx, ny = (193, 1 + 2 * round(96 * v['hy'] / v['hx'])) if v['hx'] > v['hy'] else (113, 1 + 2 * round(56 * v['hy'] / v['hx']))
if bib.MARK: np.save(f'data/{ut}-mark.npy', bib.markdjup(bib.MARK, nx, ny))
json.dump(dict(p=v['p'], m=v['m'], hx=v['hx'], hy=v['hy'], nx=nx, ny=ny, **bib.DATA), open(f'data/{ut}.json', 'w')); bib.rendera(os.path.join(bib.HAR, 'ra', ut + '.exr'))
if 'ljus' in sys.argv: bib.rundljus(os.path.join(bib.HAR, 'ra', ut + '-ljus.exr'))
print('KLAR', ut, f'{time.time() - t:.0f} s', flush=True)
