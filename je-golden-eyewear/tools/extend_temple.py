"""Continue the top temple straight to the right edge (no bend/taper-up).
Usage: extend_temple.py in.png out.png   (resolution independent, base 1752 wide)
Fits the temple's top/bottom edges over the straight part, then rebuilds every
column right of X0 by sampling the same temple 'D' px further left, mapped so the
edges follow the extrapolated straight lines."""
import sys, numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W = im.shape[:2]; K = W/1752
L = im.mean(2)
xs, ts, bs = [], [], []
for x in range(int(1150*K), int(1545*K), max(1, int(5*K))):
    col = L[int(400*K):int(1000*K), x]
    bg = np.median(col[:int(40*K)])
    d = col < 0.45*bg                       # temple pixels (highlight lines ignored below)
    top = int(np.argmax(d))
    # bottom: end of the longest dark run (the front face)
    dd = np.where(col < 50)[0]
    runs = np.split(dd, np.where(np.diff(dd) > 1)[0]+1); last = max(runs, key=len)[-1]
    xs.append(x); ts.append(top+400*K); bs.append(last+400*K)
pt = np.polyfit(xs, ts, 1); pb = np.polyfit(xs, bs, 1)
X0, X1, D = int(1500*K), int(1570*K), int(220*K)   # blend start/end, sampling offset
MT, MB = 75*K, 60*K                                    # margins above/below temple
FE = 25*K                                              # feather at margin edge
yy, xx = np.mgrid[0:H, X0:W].astype(np.float32)
t = np.polyval(pt, xx); b = np.polyval(pb, xx)
v = (yy - t)/(b - t)
xsrc = xx - D
ts_, bs_ = np.polyval(pt, xsrc), np.polyval(pb, xsrc)
ysrc = ts_ + v*(bs_ - ts_)
patch = cv2.remap(im, xsrc.astype(np.float32), ysrc.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
# 1) erase the old curved end: fit the smooth backdrop above the temple with a
#    2-D polynomial (clean pixels only) and use it wherever the old temple was darker
reg = (yy > t-260*K) & (yy < t-6*K)
Lr = L[:, X0:]
clean = reg & (cv2.erode((Lr > 90).astype(np.uint8), np.ones((int(15*K)|1,)*2, np.uint8)) > 0)
xn, yn = (xx-X0)/(W-X0), yy/H
def terms(x, y): return np.stack([np.ones_like(x), x, y, x*x, x*y, y*y, x**3, x*x*y, x*y*y, y**3], -1)
A = terms(xn[clean], yn[clean])
fit = np.zeros_like(im[:, X0:])
T = terms(xn, yn)
for c in range(3):
    coef, *_ = np.linalg.lstsq(A, im[:, X0:, c][clean], rcond=None)
    fit[..., c] = T @ coef
strip = (yy > t-70*K) & (yy < t+3*K)
dL = fit.mean(2) - Lr
a_ = np.clip((dL-3)/8, 0, 1)*strip
a_ = cv2.GaussianBlur(cv2.dilate(a_.astype(np.float32), np.ones((int(5*K)|1,)*2, np.uint8)), (0, 0), 1.5*K)
a_ *= np.clip((xx - X0)/(X1 - X0), 0, 1)
base = im.copy()
base[:, X0:] = im[:, X0:]*(1-a_[..., None]) + fit*a_[..., None]
# 2) paint the straight temple band (tight, 2px feather) ramped in from X0..X1
dist = np.minimum(yy - (t-2*K), (b+2*K) - yy)
wy = np.clip(dist/(2*K)+0.5, 0, 1)
wx = np.clip((xx - X0)/(X1 - X0), 0, 1)
w = (wy*wx)[..., None]
out = base.copy()
out[:, X0:] = base[:, X0:]*(1-w) + patch*w
Image.fromarray(np.clip(out+0.5, 0, 255).astype(np.uint8)).save(dst)
print('lines', pt, pb)
