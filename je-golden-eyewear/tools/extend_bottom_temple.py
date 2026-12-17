"""Straighten the end of the bottom temple and run it out of the frame.
Usage: extend_bottom_temple.py in.png out.png  (resolution independent, base 1752 wide)
Edges are fitted over the straight stretch (x 900-1250); every column right of X0
is rebuilt from the temple's mean cross-section (taken just left of X0, in
edge-normalised coordinates) so it carries on straight with its natural taper.
The old downward bend outside the new band is replaced by a fitted backdrop."""
import sys, numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W = im.shape[:2]; K = W/1752
L = im.mean(2)
xs, ts, bs = [], [], []
for x in range(int(925*K), int(1100*K), max(1, int(5*K))):
    y0 = int(1000*K); col = L[y0:int(1800*K), x]
    d = np.where(col < 50)[0]
    runs = np.split(d, np.where(np.diff(d) > 1)[0]+1); r = max(runs, key=len)
    top = r[0]
    while top > 0 and col[top-1] < 80: top -= 1     # climb over the top surface
    xs.append(x); ts.append(top+y0); bs.append(r[-1]+y0)
pt = np.polyfit(xs, ts, 1); pb = np.polyfit(xs, bs, 1)
X0 = int(1050*K)
# keep (nearly) the same width: top edge parallel to the bottom edge plus the
# slight perspective taper the top temple shows (~0.02)
print('fit', pt, pb, 'resid', np.abs(np.polyval(pt, xs)-ts).max(), np.abs(np.polyval(pb, xs)-bs).max())
# the top edge leaves the measured edge with no kink: its slope eases (smoothstep,
# over R px) from the measured slope to the target slope, then stays straight
R = 260*K
s_tgt = pb[0] + 0.02
gx = np.arange(W, dtype=np.float64)
u_ = np.clip((gx - X0)/R, 0, 1); ss = u_*u_*(3 - 2*u_)
slope = pt[0] + (s_tgt - pt[0])*ss
tg = np.polyval(pt, X0) + np.concatenate([[0], np.cumsum((slope[1:] + slope[:-1])/2)]) - \
     np.sum((slope[1:X0+1] + slope[:X0])/2)
tg = np.where(gx <= X0, np.polyval(pt, gx), tg)
def tfun(x): return np.interp(x, gx, tg)
X1, WIN = int(1080*K), int(90*K)
M = 40*K                                   # sampled margin outside the edges
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
t = tfun(xx).astype(np.float32); b = np.polyval(pb, xx)
v = (yy - t)/(b - t)
# mean cross-section over [X0-WIN, X0] as a function of v
NV = int(600*K); vg = np.linspace(-0.6, 1.6, NV)
prof = np.zeros((NV, 3), np.float32)
cols = range(X0-WIN, X0)
for x in cols:
    tx, bx = tfun(x), np.polyval(pb, x)
    ysmp = (tx + vg*(bx-tx)).astype(np.float32)
    prof += cv2.remap(im, np.full((NV, 1), x, np.float32), ysmp[:, None], cv2.INTER_LINEAR)[:, 0]
prof /= len(cols)
patch = np.stack([np.interp(v, vg, prof[:, c]) for c in range(3)], -1)
# backdrop fit around the bent end (clean pixels only)
roi = (xx > X0-100*K) & (yy > t-160*K) & (yy < b+260*K)
clean = roi & (cv2.erode((L > 95).astype(np.uint8), np.ones((int(15*K)|1,)*2, np.uint8)) > 0) \
        & ((yy < t-6*K) | (yy > b+6*K))
xn, yn = xx/W, yy/H
def terms(x, y): return np.stack([np.ones_like(x), x, y, x*x, x*y, y*y, x**3, x*x*y, x*y*y, y**3], -1)
A = terms(xn[clean], yn[clean])
fit = np.zeros_like(im)
sel = roi
T = terms(xn[sel], yn[sel])
for c in range(3):
    coef, *_ = np.linalg.lstsq(A, im[..., c][clean], rcond=None)
    fit[..., c][sel] = T @ coef
wx = np.clip((xx - X0)/(X1 - X0), 0, 1)
# old temple = the dark connected blob that holds the temple core, right of X0
dk = ((L < 85) & roi).astype(np.uint8)
dk = cv2.morphologyEx(dk, cv2.MORPH_CLOSE, np.ones((int(7*K)|1,)*2, np.uint8))
n, lab = cv2.connectedComponents(dk)
core = (np.abs(v-0.5) < 0.3) & (xx > X0) & (xx < X0+60*K) & (dk > 0)
ids = np.unique(lab[core]); ids = ids[ids > 0]
old = np.isin(lab, ids) & ((yy < t-1*K) | (yy > b+1*K))
# also the old edge's light rim just outside the new band
old &= roi
hole = cv2.dilate(old.astype(np.uint8), np.ones((int(41*K)|1,)*2, np.uint8)).astype(np.float32)
hole = cv2.GaussianBlur(hole, (0, 0), 10*K)*roi*np.clip((xx - X0 - 40*K)/(60*K), 0, 1)
hole *= np.clip(np.minimum(yy-(t-2*K), (b+2*K)-yy)*-1/(3*K)+1, 0, 1)  # never inside the new band
# make the fill meet its surroundings exactly: diffuse the residual (image - fit)
# from around the hole into it
hm = ((hole > 0.01) | ((yy > t-8*K) & (yy < b+8*K) & (xx > X0))).astype(np.uint8)   # never sample the temple
res = np.where(roi[..., None], im - fit, 0).astype(np.float32)
sc = 4; hs, ws = H//sc, W//sc
r_s = cv2.resize(res, (ws, hs), interpolation=cv2.INTER_AREA)
m_s = cv2.dilate(cv2.resize(hm, (ws, hs), interpolation=cv2.INTER_NEAREST), np.ones((3, 3), np.uint8))
r_f = np.stack([cv2.inpaint(np.clip(r_s[..., c]*4+128, 0, 255).astype(np.uint8), m_s, 10, cv2.INPAINT_TELEA)
                for c in range(3)], -1).astype(np.float32)
r_f = (r_f-128)/4
r_f = cv2.GaussianBlur(cv2.resize(r_f, (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 4*K)
fill = fit + r_f
base = im*(1-hole[..., None]) + fill*hole[..., None]
dist = np.minimum(yy - (t-2*K), (b+2*K) - yy)
f = np.clip(dist/(14*K), 0, 1)                      # 0 at the edges, 1 inside
wx_in = np.clip((xx - X0)/(160*K), 0, 1)
w = (np.clip(dist/(2*K)+0.5, 0, 1)*(wx*(1-f) + wx_in*f))[..., None]
out = base*(1-w) + patch*w
Image.fromarray(np.clip(out+0.5, 0, 255).astype(np.uint8)).save(dst)
