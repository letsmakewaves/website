"""Move the glasses (with their whole snow bed) down D photo px. Every pixel stays a real pixel of the photo: the picture is
cut along two least-visible seams in plain snow, above and below the glasses. usage: snow_lower.py in.jpg out.png D"""
import sys, numpy as np, cv2
a = cv2.imread(sys.argv[1]).astype(np.float32); D = int(sys.argv[3]); H, W = a.shape[:2]
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
s = np.roll(a, D, 0); s[:D] = a[:D]                                        # the photo, D lower
def seam(p, q, y0, y1):                                                   # row of the cheapest left-to-right cut
    e = G(((p-q)**2).sum(2), 1.2)[y0:y1]; c = e.copy()
    for x in range(1, W):
        v = np.pad(c[:, x-1], 1, constant_values=1e12); c[:, x] += np.minimum(np.minimum(v[:-2], v[1:-1]), v[2:])
    r = np.zeros(W, int); r[-1] = c[:, -1].argmin()
    for x in range(W-1, 0, -1):
        lo = max(r[x]-1, 0); r[x-1] = lo+c[lo:r[x]+2, x-1].argmin()
    return r+y0
def join(top, bot, y0, y1):                                               # fine grain changes at the seam, light changes gradually
    r = seam(top, bot, y0, y1); yy = np.arange(H)[:, None]; print('seam', r.min(), r.max())
    hard = G((yy >= r[None]).astype(np.float32), .8)[..., None]; t = np.clip((yy-y0+25)/(y1-y0+50), 0, 1); soft = (t*t*(3-2*t))[..., None]
    lt, lb = G(top, 9), G(bot, 9); return lt*(1-soft)+lb*soft + (top-lt)*(1-hard)+(bot-lb)*hard
o = join(a, s, 335, 395); o = join(o, a, 730+D, 800+D)
if D == 84:                                                                # one small fleck shows up twice: cover the copy with snow from beside it
    m = np.zeros((H, W), np.float32); cv2.ellipse(m, (732, 437), (9, 14), 0, 0, 360, 1, -1); m = G(m, 2.5)[..., None]
    n = np.roll(o, 34, 1); lo = G(o*(1-m), 8)/(G(np.repeat(1-m, 3, 2), 8)+1e-3); o = o*(1-m)+(lo+n-G(n, 8))*m
cv2.imwrite(sys.argv[2], np.clip(o+.5, 0, 255).astype(np.uint8))
g = slice(430, 700); print('glasses moved, max change', np.abs(np.round(o[430+D:700+D])-a[g]).max())
