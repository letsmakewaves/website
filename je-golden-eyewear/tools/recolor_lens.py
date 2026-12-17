"""Recolour the translucent lens of a cutout (alpha ~0.84 inside the lens) to a light blue tint,
keeping the lens' own shading/reflections, and make it a bit more see-through.
usage: recolor_lens.py in.png out.png"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
im = Image.open(sys.argv[1]).convert('RGBA'); a = np.asarray(im).astype(float)
al = a[..., 3]
lens = (al > 195) & (al < 230)
lens = nd.binary_opening(lens, iterations=2)
lab, n = nd.label(lens); sz = nd.sum(lens, lab, range(1, n + 1))
lens = np.isin(lab, [i + 1 for i, s in enumerate(sz) if s > 0.002 * lens.size])
w = nd.gaussian_filter(lens.astype(float), 2)            # soft transition at the rim
rgb = a[..., :3]
L = rgb @ np.array([0.299, 0.587, 0.114])
med = np.median(L[lens])
sig = max(im.width, im.height) / 400                      # ~20 px on the 4x cutout, ~6 px on 1x
Ls = nd.gaussian_filter(np.where(lens, L, med), sig)
shade = np.clip(Ls / med, 0.8, 1.25)                       # smooth version of the lens' own light falloff (no blotches)
# per-lens glass cues: darker under the top rim, soft highlight in the upper-left third
grad = np.ones_like(L); spec = np.zeros_like(L)
for i in range(1, lab.max() + 1):
    m = (lab == i) & lens
    if m.sum() == 0: continue
    ys, xs = np.where(m); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    yy, xx = np.mgrid[0:L.shape[0], 0:L.shape[1]]
    t = np.clip((yy - y0) / max(y1 - y0, 1), 0, 1)
    grad = np.where(m, 0.86 + 0.20 * t, grad)
    cx, cy = x0 + 0.35 * (x1 - x0), y0 + 0.30 * (y1 - y0)
    rx, ry = 0.28 * (x1 - x0), 0.16 * (y1 - y0)
    spec = np.maximum(spec, np.where(m, np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)), 0))
BLUE = np.array([150, 196, 222.])                          # light blue tint
new = BLUE * (shade * grad)[..., None] + 70 * spec[..., None]
new = np.clip(new, 0, 255)
a[..., :3] = rgb * (1 - w[..., None]) + new * w[..., None]
a[..., 3] = al * (1 - w) + (150 + 60 * spec) * w           # ~0.6 opacity (more where the highlight sits)
Image.fromarray(a.astype(np.uint8), 'RGBA').save(sys.argv[2])
print('lens px', int(lens.sum()), 'median lum', round(med, 1))
