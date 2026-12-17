"""Smooth a cutout's outer silhouette: anti-aliased edge from a blurred, re-thresholded silhouette,
pulled in slightly (no halo), with edge colours taken from a few px inside the object.
Inner alpha (e.g. translucent lenses) is left untouched.
usage: smooth_edge.py in.png out.png [sigma=2.5] [choke_px=1.5]"""
import sys, numpy as np
from PIL import Image
from scipy import ndimage as nd
sig = float(sys.argv[3]) if len(sys.argv) > 3 else 2.5
choke = float(sys.argv[4]) if len(sys.argv) > 4 else 1.5
a = np.asarray(Image.open(sys.argv[1]).convert('RGBA')).astype(float); al = a[..., 3] / 255
sil = nd.binary_fill_holes(al > 0.35)
lab, n = nd.label(sil); sil = np.isin(lab, [i + 1 for i, s in enumerate(nd.sum(sil, lab, range(1, n + 1))) if s > 500])
# signed distance to the silhouette edge -> smooth it -> ramp; this gives a clean curve instead of pixel steps
d = nd.distance_transform_edt(sil) - nd.distance_transform_edt(~sil)
d = nd.gaussian_filter(d, sig)
ramp = np.clip(d - choke + 0.5, 0, 1)                      # 1 px anti-aliased ramp, pulled in by `choke`
band = np.abs(d) < sig * 2 + choke + 2
new_al = np.where(band, np.minimum(ramp, np.where(sil, np.maximum(al, ramp), 0) if False else ramp), al)
new_al = np.where(band & (al > 0.5) & (d > choke + 2), al, new_al)   # keep deep translucent parts as they were
# edge colours: nearest pixel at least 3 px inside the object
inner = nd.distance_transform_edt(sil) >= 3
_, (iy, ix) = nd.distance_transform_edt(~inner, return_indices=True)
rgb = np.where(band[..., None], a[iy, ix, :3], a[..., :3])
out = np.dstack([rgb, new_al * 255]).clip(0, 255).astype(np.uint8)
Image.fromarray(out, 'RGBA').save(sys.argv[2])
