"""Recolour the translucent lens of a cutout (alpha ~0.84 inside the lens) to a light blue tint,
keeping the lens' own shading/reflections, and make it a bit more see-through.
usage: recolor_lens.py in.png out.png [lens_mask.png]  (mask from lens_mask_trace.py: exact clean outline)"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
im = Image.open(sys.argv[1]).convert('RGBA'); a = np.asarray(im).astype(float)
al = a[..., 3]
lens = (al > 195) & (al < 230)
lens = nd.binary_opening(lens, iterations=2)
lab, n = nd.label(lens); sz = nd.sum(lens, lab, range(1, n + 1))
lens = np.isin(lab, [i + 1 for i, s in enumerate(sz) if s > 0.002 * lens.size])
# clean, smooth lens outline: close the ragged notches where the rim bevel was mis-classified,
# then round the boundary (blur + threshold) so the blue meets the rim in one clean curve
r = max(3, int(max(im.width, im.height) / 250))
L0 = a[..., :3] @ np.array([0.299, 0.587, 0.114])
# lens glass the cutout marked as frame (alpha 255) next to the rim: mid-grey, close to the lens core
near = nd.distance_transform_edt(~lens) < 6 * r
cand = (al > 100) & (L0 > 70) & (L0 < 128) & near
lab2, _ = nd.label(cand | lens)
lens = np.isin(lab2, np.unique(lab2[lens]))
lens = nd.binary_opening(lens, iterations=max(2, r // 2))   # drop thin grey slivers of the rim bevel
lens = nd.binary_fill_holes(nd.binary_closing(lens, structure=np.ones((3, 3)), iterations=r))
lens = nd.gaussian_filter(lens.astype(float), r * 1.5) > 0.5
lens &= al > 120                                           # never spill outside the frame
w = nd.gaussian_filter(lens.astype(float), max(1.2, r / 6))  # thin feather at the rim
if len(sys.argv) > 3:                                      # traced clean outline overrides the automatic one
    w = np.asarray(Image.open(sys.argv[3]).convert('L')).astype(float) / 255
    lens = w > 0.5
    lab = lens.astype(int)
rgb = a[..., :3]
L = rgb @ np.array([0.299, 0.587, 0.114])
med = np.median(L[lens])
sig = max(im.width, im.height) / 120                      # broad light falloff only (no cloudy blotches)
Ls = nd.gaussian_filter(np.where(lens, L, med), sig)
shade = np.clip(Ls / med, 0.9, 1.12)                       # gentle version of the lens' own light falloff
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
# leftover green-grey lens pixels just outside the outline (on the rim bevel) -> neutral metal grey
gtint = rgb[..., 1] - (rgb[..., 0] + rgb[..., 2]) / 2
near = (nd.distance_transform_edt(w < 0.5) < max(im.width, im.height) / 120) & (w < 0.5) & (al > 100)
k = np.clip((gtint - 1) / 4, 0, 1) * near
a[..., :3] = a[..., :3] * (1 - k[..., None]) + (L[..., None] * np.array([1.0, 0.985, 0.975])) * k[..., None]
a[..., 3] = al * (1 - w) + (150 + 60 * spec) * w           # ~0.6 opacity (more where the highlight sits)
Image.fromarray(a.astype(np.uint8), 'RGBA').save(sys.argv[2])
print('lens px', int(lens.sum()), 'median lum', round(med, 1))
