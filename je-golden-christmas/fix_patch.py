"""Remove the napkin 'ghost' (light block + leftover napkin shadow) from the concrete background.
Only the lighting is evened out: each concrete pixel is multiplied by a smooth gain, so its own grain stays.
Glasses, their shadow, card, bow and decorations are not touched. usage: fix_patch.py in.jpg out.png"""
import sys
import numpy as np, cv2
im = cv2.imread(sys.argv[1]).astype(np.float32); H, W = im.shape[:2]
u8 = im.astype(np.uint8); hsv = cv2.cvtColor(u8, cv2.COLOR_BGR2HSV); g = cv2.cvtColor(u8, cv2.COLOR_BGR2GRAY)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def big(m, a):                                   # keep only large blobs (drops flecks)
    n, l, s, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    return np.isin(l, [i for i in range(1, n) if s[i, 4] > a])
def dil(m, r): return cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))) > 0
blob = cv2.morphologyEx(((hsv[..., 1] > 75) | (g < 55)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)) > 0
obj = big(blob, 600)
corner = obj & ((yy < 270) & ((xx < 215) | (xx > 640)) | (yy > 840) & ((xx < 240) | (xx > 595)))
glass = np.zeros((H, W), np.uint8)               # frame, lenses, tips (geometry read off the photo)
for c, a in (((317, 317), (102, 56)), ((551, 317), (102, 56))): cv2.ellipse(glass, c, a, 0, 0, 360, 1, -1)
cv2.rectangle(glass, (214, 288), (652, 322), 1, -1)
cv2.line(glass, (300, 345), (243, 382), 1, 18); cv2.line(glass, (570, 345), (622, 377), 1, 18)
glass = glass > 0
shadow = dil(glass, 8) | (dil(glass, 34) & (yy > 300) & (yy < 430))   # its soft contact shadow, kept as is
card = np.zeros((H, W), bool); card[553:, 128:740] = True
concrete = ~(dil(corner, 5) | shadow | card)

med = np.stack([cv2.medianBlur(u8[..., c], 21) for c in range(3)], -1).astype(np.float32)
def nc(x, m, s):
    k = (0, 0); m = m.astype(np.float32)
    return cv2.GaussianBlur(x*m[..., None], k, s) / (cv2.GaussianBlur(m, k, s)[..., None] + 1e-6), cv2.GaussianBlur(m, k, s)
fine, cf = nc(med, concrete, 9); wide, _ = nc(med, concrete, 45)
t = np.clip(cf*2, 0, 1)[..., None]; low = fine*t + wide*(1-t)

dist = cv2.distanceTransform((~corner).astype(np.uint8), cv2.DIST_L2, 5)
patch = (xx > 135) & (xx < 755) & (yy > 105) & (yy < 555)
fit = concrete & ~patch & (dist > 45) & (yy < 640)
u, v = xx/W-.5, yy/H-.25
A = np.stack([np.ones_like(u), u, v, u*u, u*v, v*v], -1)
i = np.where(fit.ravel())[0][::11]
tgt = np.stack([(A @ np.linalg.lstsq(A.reshape(-1, 6)[i], low[..., c].ravel()[i], rcond=None)[0]) for c in range(3)], -1)

def ss(a, b, x): q = np.clip((x-a)/(b-a), 0, 1); return q*q*(3-2*q)
R = ss(60, 150, xx) * (1-ss(765, 850, xx)) * ss(40, 130, yy) * ss(6, 60, dist)
R *= (~card).astype(np.float32) * (1 - ss(556, 640, yy))
gain = np.clip(tgt/np.maximum(low, 1), .7, 1.4)
gain = cv2.GaussianBlur(gain, (0, 0), 4)
keep = cv2.GaussianBlur(dil(glass, 1).astype(np.float32), (0, 0), 1.2)
R = R * (1-keep)
out = im*(1 + (gain-1)*R[..., None])
# left side, level with the card top: smooth concrete met rough concrete in a straight line; make it irregular
rng = np.random.default_rng(3)
n = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 11); n /= n.std()
D = 104; rough = np.roll(out, -D, 0)             # real rough concrete from just below
rm = np.roll(med, -D, 0); rl = cv2.GaussianBlur(rm, (0, 0), 14); ol = cv2.GaussianBlur(cv2.medianBlur(np.clip(out, 0, 255).astype(np.uint8), 21).astype(np.float32), (0, 0), 14)
rough = np.where((np.abs(rough-rm).max(2) > 34)[..., None], rm + (out-cv2.GaussianBlur(out, (0, 0), 6)), rough)   # drop specks, so none repeat
rough = rough*np.clip(ol/np.maximum(rl, 1), .85, 1.15)
m = ss(-14, 14, yy - (528 + 14*n + 30*ss(70, 135, xx))) * (1 - ss(-10, 10, yy - (590 + 9*n))) * (1 - ss(112, 131, xx + 5*n)) * (xx < 131)
out = out*(1-m[..., None]) + rough*m[..., None]
cv2.imwrite(sys.argv[2], np.clip(out+.5, 0, 255).astype(np.uint8))
