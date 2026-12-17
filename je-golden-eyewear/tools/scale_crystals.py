"""Shrink the three crystals on the top temple about their own centres.

usage: python3 scale_crystals.py in.png out.png [target_px_at_1x]
The crystals are found from pixels, erased by filling along the temple axis,
then pasted back scaled so their height across the temple matches target
(default 48 px at 1752 wide, about the cap height of the JE GOLDEN wordmark).
"""
import sys
import numpy as np, cv2
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
TGT = float(sys.argv[3]) if len(sys.argv) > 3 else 48.0
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W, _ = im.shape
K = W / 1752
L = im @ np.float32([0.299, 0.587, 0.114])

# 1. find crystals: bright blobs of crystal size in the temple box
y0, y1, x0, x1 = int(820*K), int(1010*K), int(800*K), int(1160*K)
sub = (L[y0:y1, x0:x1] > 120).astype(np.uint8)
n, lab, st, cen = cv2.connectedComponentsWithStats(sub)
blobs = [i for i in range(1, n)
         if 1500*K*K < st[i, 4] < 4000*K*K and 35*K < st[i, 3] < 110*K and st[i, 2] < 80*K]
assert len(blobs) == 3, [st[i] for i in range(1, n)]
cents = np.array([cen[i] + [x0, y0] for i in blobs])
slope = np.polyfit(cents[:, 0], cents[:, 1], 1)[0]
d = np.array([1, slope]) / np.hypot(1, slope)        # along the temple
nrm = np.array([-d[1], d[0]])                         # across the temple

full = np.zeros((H, W), np.uint8)
masks = []
for i in blobs:
    m = np.zeros((H, W), np.uint8)
    pts = np.argwhere(lab == i)[:, ::-1] + [x0, y0]
    cv2.fillConvexPoly(m, cv2.convexHull(pts.astype(np.int32)), 1)
    masks.append(m)
    full |= m

# hole = crystal + its dark setting ring
ring = int(round(13*K))   # crystal + the dark setting halo (reaches ~11 px)
hole = cv2.dilate(full, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*ring+1,)*2))

# 2. erase: fill each hole pixel by interpolating along the temple axis
out = im.copy()
ys, xs = np.nonzero(hole)
maxs = int(140*K)
for y, x in zip(ys, xs):
    vals, wts = [], []
    for sgn in (-1, 1):
        for t in range(1, maxs):
            px, py = int(round(x + sgn*t*d[0])), int(round(y + sgn*t*d[1]))
            if not hole[py, px]:
                # average a few pixels beyond the edge, skipping its halo
                acc = []
                for e in range(2, 6):
                    qx, qy = int(round(px + sgn*e*d[0])), int(round(py + sgn*e*d[1]))
                    if not hole[qy, qx]:
                        acc.append(im[qy, qx])
                vals.append(np.mean(acc, 0) if acc else im[py, px]); wts.append(1.0 / t)
                break
    out[y, x] = np.average(vals, axis=0, weights=wts)
# soften the fill a touch across the axis to remove line streaks
bl = cv2.GaussianBlur(out, (0, 0), 1.2*K)
hm = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 1.0*K)[..., None]
out = out*(1-hm) + bl*hm
out = im*(1-hm) + out*hm

# 3. paste each crystal back, scaled about its centre
scales = []
for m, c in zip(masks, cents):
    pts = np.argwhere(m)[:, ::-1]
    across = (pts - c) @ nrm
    h_across = across.max() - across.min() + 1
    s = TGT*K / h_across
    scales.append((h_across / K, s))
    rm = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*int(round(4*K))+1,)*2)).astype(np.float32)
    alpha = cv2.GaussianBlur(rm, (0, 0), 0.8*K)
    M = np.float32([[s, 0, c[0]*(1-s)], [0, s, c[1]*(1-s)]])
    warp = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
    wa = cv2.warpAffine(alpha, M, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    out = out*(1-wa) + warp*wa

Image.fromarray(np.clip(out + 0.5, 0, 255).astype(np.uint8)).save(dst)
print('slope %.3f' % slope, 'crystals (height across px@1x, scale):',
      [(round(h, 1), round(s, 3)) for h, s in scales])
