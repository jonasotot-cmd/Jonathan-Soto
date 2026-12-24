# Från Blenders råbild till färdig bakgrund: dis, ljusglöd, färgton, tonkurva. Sparar bild, mask och djup.
import numpy as np, OpenEXR, sys, os, json, base64
from scipy.ndimage import gaussian_filter, zoom, minimum_filter, median_filter
from PIL import Image
def las(f):
    with OpenEXR.File(f, separate_channels=True) as x: c = {k: np.asarray(v.pixels, np.float32) for k, v in x.channels().items()}
    r = {}
    for k, v in c.items():
        q = k.split('.'); n = q[-2] if len(q) > 1 else 'Combined'; r.setdefault(n, {})[q[-1]] = v
    return {n: np.stack([d[k] for k in 'RGB'], -1) if 'R' in d else next(iter(d.values())) for n, d in r.items()}
def neutral(c):  # samma tonkurva som appen
    x = c.min(-1, keepdims=True); c = c - np.where(x < .08, x - 6.25 * x * x, .04); p = c.max(-1, keepdims=True); s = .76; d = 1 - s; n = np.where(p < s, p, 1 - d * d / (p + d - s)); k = c * n / np.maximum(p, 1e-6); g = 1 - 1 / (.15 * (p - n) + 1); return np.where(p < s, c, k + (n - k) * g)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def lin(c): v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return np.array([x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v], np.float32)
def framkalla(P, ex=1., dis=None, glod=.12, glodg=1., kontrast=.12, matt=1.08, varme=(1, 1, 1), lyft=0., vinj=.1, skarpa=.35):
    """dis = (färg, styrka, kurva): luftens dis längre bort."""
    c = P['Combined'].copy()
    if dis and 'Mist' in P: m = np.clip(P['Mist'], 0, 1) ** dis[2] * dis[1]; c = c * (1 - m[..., None]) + lin(dis[0]) * m[..., None] / ex
    c = c * ex * np.asarray(varme, np.float32); h, b = c.shape[:2]
    if glod: q = np.maximum(c - glodg, 0); q = np.minimum(q, 6); g = sum(w * np.stack([gaussian_filter(q[..., i], s * b / 1000) for i in range(3)], -1) for s, w in ((3, .5), (10, .3), (34, .2))); c = c + g * glod * 4
    l = c @ np.array([.2126, .7152, .0722], np.float32); c = np.maximum(l[..., None] + (c - l[..., None]) * matt, 0)
    if vinj: y, x = np.mgrid[0:h, 0:b]; r = np.hypot((x / b - .5) * 1.1, (y / h - .5) * 1.); c = c * (1 - vinj * np.clip((r - .35) / .4, 0, 1)[..., None] ** 2)
    c = neutral(c); s = srgb(c)
    if kontrast: s = s + kontrast * (s * s * (3 - 2 * s) - s)
    if skarpa: s = s + skarpa * (s - np.stack([gaussian_filter(s[..., i], max(.7, s.shape[1] / 2400)) for i in range(3)], -1))
    return np.clip(s + lyft * (1 - s), 0, 1)
def spara(s, ut, q=84): Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype(np.uint8)).save(ut, **({'quality': q, 'method': 6} if ut.endswith('webp') else {}))
