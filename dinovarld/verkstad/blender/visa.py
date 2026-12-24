# python visa.py råbild [utbild] [bredd]  – framkallar en provbild
import sys, os, importlib, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import foto
from PIL import Image
f = sys.argv[1]; ut = sys.argv[2] if len(sys.argv) > 2 else f'ut/{f}.png'; os.makedirs('ut', exist_ok=True)
P = foto.las(f'ra/{f}.exr'); print({k: (v.shape, float(np.nanmin(v)), float(np.nanmax(v))) for k, v in P.items()} if '-v' in sys.argv else P['Combined'].shape)
src = open('v_' + f.split('-')[1 if f.startswith('prov-') else 0] + '.py').read(); g = {}
for r in src.split('\n'):
    if r.startswith('FOTO'): exec(r, g)
s = foto.framkalla(P, **g.get('FOTO', {})); foto.spara(s, ut); print('medel', s.mean((0, 1)).round(3))
