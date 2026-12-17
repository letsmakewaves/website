"""Cut out the rear (inner-temple) view: flood-fill the light backdrop + soft shadows from the border,
fill holes, make the lens translucent and patch its white reflection with lens colour.
usage: cutout_inner.py levelled.png out.png [K]"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
SRC, OUTP = sys.argv[1], sys.argv[2]; K = int(sys.argv[3]) if len(sys.argv) > 3 else 1
I = np.asarray(Image.open(SRC).convert('RGB')).astype(float)
H, W, _ = I.shape
lum = I.mean(2); sat = I.max(2) - I.min(2)
light = ((lum > 200) & (sat < 16)) | ((lum > 228) & (sat < 40))   # backdrop is slightly warm near the bottom
lab, n = nd.label(light)
border = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]]); border = border[border > 0]
bg = np.isin(lab, border)
obj = nd.binary_fill_holes(~bg)
obj = nd.binary_opening(obj, iterations=2 * K)
# leftover soft-shadow patches at the bottom edge and under the temple tip (light, neutral, outside the metal)
yy, xx = np.mgrid[0:H, 0:W]
zone = ((yy > H - 120 * K) & (xx < W * 0.35)) | ((xx > W * 0.8) & (yy > 600 * K) & (yy < 800 * K))
obj &= ~(zone & (((lum > 185) & (sat < 16)) | ((lum > 228) & (sat < 40))))
# soft shadow attached to the rim at the bottom edge (left of the rim, same grey as the metal, so removed by position)
obj &= ~((xx >= 480 * K) & (xx < 607 * K) & (yy > 1690 * K) & (lum > 165) & (sat < 16))
obj[yy > H - 6 * K] &= ~((xx[yy > H - 6 * K] < 640 * K) & (lum[yy > H - 6 * K] > 150))   # specks on the bottom border
obj = nd.binary_opening(obj, iterations=2 * K)
# lens: greenish mid-dark pixels, big component, closed + holes filled (takes in the white reflection)
g = (lum > 50) & (lum < 170) & (I[..., 1] >= I[..., 0] - 6) & (I[..., 1] > I[..., 2]) & obj
g = nd.binary_opening(g, iterations=2 * K)
gl, gn = nd.label(g); gs = nd.sum(g, gl, range(1, gn + 1))
lens = np.isin(gl, [i + 1 for i, s in enumerate(gs) if s > 20000 * K * K])
lens = nd.binary_fill_holes(nd.binary_closing(lens, iterations=12 * K)) & obj
lens_in = nd.binary_erosion(lens, iterations=3 * K)
# patch bright reflection inside the lens with the lens' own smoothed colour
ref = lens_in & (lum > 150)
good = lens_in & ~ref
col = np.median(I[good], axis=0)
w = nd.gaussian_filter(ref.astype(float), 3 * K)[..., None]
C = I * (1 - w) + col * w
# alpha
dist = nd.distance_transform_edt(obj)
a = obj.astype(float)
band = obj & (dist <= 3 * K)                       # edge band: alpha from how far the pixel is from the white backdrop
a[band] = np.clip((255 - lum[band]) / 70.0, 0, 1)
a[lens_in] = np.minimum(a[lens_in], 0.84)
# edge band takes the colour of the nearest solid pixel just inside (no colour fringes from the warm backdrop)
core = obj & (dist > 3 * K)
_, (iy, ix) = nd.distance_transform_edt(~core, return_indices=True)
C[band] = C[iy[band], ix[band]]
out = Image.fromarray(np.dstack([C, a * 255]).astype(np.uint8), 'RGBA')
out.save(OUTP); print('saved', OUTP, out.size, 'lens px', int(lens.sum()), 'reflection px', int(ref.sum()))
