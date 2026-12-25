"""Extend the 3:4 snow photo to 9:16 with real snow from the same photo (mirrored left-right, joined along the least-visible cut).
usage: snow_story_base.py in.jpg out.png    864x1152 -> 864x1536, the photo itself starts at row TOP and is not touched outside the joins"""
import sys, numpy as np, cv2
TOP, BOT, OV = 170, 214, 60
a = cv2.imread(sys.argv[1]).astype(np.float32); H, W = a.shape[:2]; N = H+TOP+BOT
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s, borderType=cv2.BORDER_REFLECT)
full = cv2.copyMakeBorder(a, TOP, BOT, 0, 0, cv2.BORDER_REFLECT); low = G(full, 38)             # light and colour carry on smoothly
def patch(src0, dst0, n, ref):                                                               # n rows of snow detail from src0, at dst0
    p = a[src0:src0+n, ::-1]; d = p-G(a, 38)[src0:src0+n, ::-1]
    r = a[ref]-G(a, 38)[ref]; f1, f2 = d-G(d, 2), r-G(r, 2); k = f2.std()/f1.std(); k2 = G(r, 2).std()/G(d, 2).std()
    print('grain', round(float(k), 2), 'soft', round(float(k2), 2)); k2 = np.clip(k2, .7, 1.3); k = np.clip(k, .7, 1.4)
    return low[dst0:dst0+n]+f1*k+G(d, 2)*k2
def seam(p, q):
    c = G(((p-q)**2).sum(2), 1.2).copy()
    for x in range(1, W):
        v = np.pad(c[:, x-1], 1, constant_values=1e12); c[:, x] += np.minimum(np.minimum(v[:-2], v[1:-1]), v[2:])
    r = np.zeros(W, int); r[-1] = c[:, -1].argmin()
    for x in range(W-1, 0, -1):
        lo = max(r[x]-1, 0); r[x-1] = lo+c[lo:r[x]+2, x-1].argmin()
    return r
def join(t, b):                                                                              # OV rows: t above the cut, b below it
    r = seam(t, b); yy = np.arange(OV)[:, None]; h = G((yy >= r[None]).astype(np.float32), .8)[..., None]
    s = np.clip(yy/(OV-1), 0, 1); s = (s*s*(3-2*s))[..., None]; lt, lb = G(t, 9), G(b, 9)
    e = np.clip(np.minimum(yy, OV-1-yy)/6, 0, 1)[..., None]; o = lt*(1-s)+lb*s+(t-lt)*(1-h)+(b-lb)*h
    return np.where(yy[..., None] < OV/2, t, b)*(1-e)+o*e
o = full.copy()
t = patch(110, 0, TOP+OV, slice(0, 90)); o[:TOP] = t[:TOP]; o[TOP:TOP+OV] = join(t[TOP:], a[:OV])
b = patch(800, TOP+H-OV, BOT+OV, slice(1070, 1152)); o[TOP+H:] = b[OV:]; o[TOP+H-OV:TOP+H] = join(a[-OV:], b[:OV])
for x, y, rx, ry, dx in ((713, 130, 15, 15, 48), (747, 55, 8, 8, 30), (174, 162, 13, 13, 40), (368, 155, 9, 11, 34)):     # flecks that would show up twice
    m = np.zeros((N, W), np.float32); cv2.ellipse(m, (x, y), (rx, ry), 0, 0, 360, 1, -1); m = G(m, 2.5)[..., None]
    n = np.roll(o, dx, 1); l_ = G(o*(1-m), 10)/(G(np.repeat(1-m, 3, 2), 10)+1e-3); o = o*(1-m)+(l_+n-G(n, 10))*m
cv2.imwrite(sys.argv[2], np.clip(o+.5, 0, 255).astype(np.uint8))
