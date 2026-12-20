"""Extend a flyer's plain backdrop upward to a new aspect (e.g. 9:16 story) - code only.
usage: python3 extend_top.py in.png out.png [aspect_h_over_w=16/9]
Per column the top band's trend is extrapolated upward with a slope that eases to flat, then the
image's own fine grain is added back so the new area matches the photo."""
import sys
import numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
asp = float(sys.argv[3]) if len(sys.argv) > 3 else 16 / 9
a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W, _ = a.shape; K = W / 1752
E = int(round(W * asp)) - H
band = int(260 * K)                                   # clean backdrop rows used for the trend
top = a[:band]
sm = cv2.GaussianBlur(top, (0, 0), sigmaX=40 * K, sigmaY=12 * K)
yy = np.arange(band, dtype=np.float32)
# per-column linear fit (rows 10..band-10) of the smoothed band
sel = slice(int(10 * K), band - int(10 * K)); ys = yy[sel]
ym = ys.mean(); den = ((ys - ym) ** 2).sum()
slope = ((ys - ym)[:, None, None] * (sm[sel] - sm[sel].mean(0))).sum(0) / den    # per column/channel, per row
v0 = sm[sel].mean(0) - slope * ym                                                # value at y=0
tau = 420 * K
d = np.arange(E, 0, -1, dtype=np.float32)[:, None, None]                         # distance above row 0
ext = v0[None] - slope[None] * tau * (1 - np.exp(-d / tau))
ext = cv2.GaussianBlur(ext, (0, 0), sigmaX=30 * K, sigmaY=2)
# grain: the photo's own high-pass statistics from the band
hp = top - cv2.GaussianBlur(top, (0, 0), 2.0)
sd = hp.reshape(-1, 3).std(0)
rng = np.random.default_rng(7)
n = rng.normal(0, 1, (E, W, 1)).astype(np.float32)
n = n - cv2.GaussianBlur(n, (0, 0), 2.0)[..., None]
n = n / (n.std() + 1e-6) * sd
out = np.concatenate([ext + n, a], 0)
Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(dst)
print('extended', (W, H), '->', out.shape[1::-1], 'added', E, 'px on top')
