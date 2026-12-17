"""Tilt the bottom temple's cast shadow so it converges toward its temple
(like the top temple's shadow does), keeping its left end anchored.
Usage: tilt_shadow.py in.png out.png   (base 1752 wide; resolution independent)
The shadow is separated as a multiplicative layer over a reconstructed
backdrop, shifted per column, and recombined; film grain is preserved."""
import sys, numpy as np, cv2
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
H, W = im.shape[:2]; K = W/1752
L = cv2.GaussianBlur(im.mean(2), (0, 0), 3*K)
# --- locate band B centre per column, around a rough guide line
guide = lambda x: 1703*K + (x - 900*K)*(-0.375)
xs, cs = [], []
for x in range(int(560*K), W-int(10*K), max(1, int(10*K))):
    g = int(guide(x)); a, b = g-int(90*K), g+int(90*K)
    col = L[a:b, x]
    if col.min() < 50: continue                     # skip anything that touches the frame
    cs.append(a + int(np.argmin(col))); xs.append(x)
p = np.polyfit(xs, cs, 1)
res = np.abs(np.polyval(p, xs) - cs)
keep = res < 12*K; p = np.polyfit(np.array(xs)[keep], np.array(cs)[keep], 1)
print('band B centre', p, 'resid', np.abs(np.polyval(p, xs)-cs)[keep].max())
# --- target: anchored at XA, gap to temple shrinks like the top temple's (x0.851 over 800px)
XA = 640*K
tbx, tby = [], []
for x in range(int(800*K), int(1720*K), max(1, int(20*K))):
    d = np.where(L[int(900*K):int(1800*K), x] < 50)[0]
    runs = np.split(d, np.where(np.diff(d) > 1)[0]+1); tbx.append(x); tby.append(max(runs, key=len)[-1]+900*K)
pt_b = np.polyfit(tbx, tby, 1)
tb = lambda x: np.polyval(pt_b, x)                  # bottom temple's lower edge (measured)
g900 = np.polyval(p, 900*K) - tb(900*K)
x2 = 1700*K; y2 = tb(x2) + g900*0.851
slope_t = (y2 - np.polyval(p, XA))/(x2 - XA)
cur = lambda x: np.polyval(p, x)
tgt = lambda x: np.polyval(p, XA) + (x - XA)*slope_t
print('slope', p[0], '->', slope_t, ' right-edge shift', tgt(W) - cur(W))
HW = 105*K                                           # half band (shadow + penumbra)
xx = np.arange(W, dtype=np.float32)
c0, c1 = cur(xx), tgt(xx)
dy = np.where(xx > XA, c1 - c0, 0).astype(np.float32)
top = np.minimum(c0, c1) - HW; bot = np.maximum(c0, c1) + HW
yy = np.arange(H, dtype=np.float32)[:, None]
# --- backdrop without the band: per column linear between means just outside the union band
low = cv2.GaussianBlur(im, (0, 0), 2*K)
back = low.copy()
for x in range(int(XA), W):
    a, b = int(top[x]), int(bot[x])
    if a < 6 or b > H-6: continue
    va = low[a-int(6*K):a, x].mean(0); vb = low[b:b+int(6*K), x].mean(0)
    t = np.linspace(0, 1, b-a)[:, None]
    back[a:b, x] = va*(1-t) + vb*t
back = cv2.GaussianBlur(back, (0, 0), 4*K)*(1) 
inb = ((yy >= top[None]) & (yy < bot[None]) & (xx[None] > XA))
back = np.where(inb[..., None], back, low)
S = np.clip(low/np.maximum(back, 1), 0, 1.03)       # shadow layer (multiplicative)
# taper the layer to exactly 1 near the old band's own edges so no seam travels with it
d_old = np.minimum(yy - (c0[None]-HW), (c0[None]+HW) - yy)
tap = np.clip((d_old - 6*K)/(22*K), 0, 1)
S = 1 + (S - 1)*tap[..., None]
S = np.where(inb[..., None], S, 1.0).astype(np.float32)
mapx = np.broadcast_to(xx[None], (H, W)).astype(np.float32)
mapy = (yy - dy[None]).astype(np.float32)
S2 = cv2.remap(S, mapx, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
grain = im - cv2.GaussianBlur(im, (0, 0), 1.0*K)   # fine film grain only
new = cv2.GaussianBlur(back*S2, (0, 0), 1.0*K) + grain
w = inb.astype(np.float32)
w = (cv2.GaussianBlur(w, (0, 0), 3*K)*inb*np.clip((xx[None]-XA)/(40*K), 0, 1))[..., None]
out = im*(1-w) + new*w
Image.fromarray(np.clip(out+0.5, 0, 255).astype(np.uint8)).save(dst)
