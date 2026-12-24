"""Move the card + bow (with their shadows) up by D px on the concrete flat lay; everything else stays put.
usage: move_card.py in.png out.png D"""
import sys
import numpy as np, cv2
im = cv2.imread(sys.argv[1]).astype(np.float32); D = int(sys.argv[3]); H, W = im.shape[:2]
u8 = im.astype(np.uint8); hsv = cv2.cvtColor(u8, cv2.COLOR_BGR2HSV)
yy, xx = np.mgrid[0:H, 0:W]
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
E = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))
def ss(a, b, x): q = np.clip((x-a)/(b-a), 0, 1); return q*q*(3-2*q)
# --- masks
red = ((hsv[..., 0] < 9) | (hsv[..., 0] > 168)) & (hsv[..., 1] > 120) & (yy > 710) & (yy < 1035) & (xx > 195) & (xx < 670)
n, l, st, _ = cv2.connectedComponentsWithStats(red.astype(np.uint8)); red = l == 1 + st[1:, 4].argmax()
bow = cv2.morphologyEx(red.astype(np.uint8), cv2.MORPH_CLOSE, E(4))
obj = bow.copy(); obj[559:810, 136:728] = 1
deco = (((hsv[..., 1] > 75) | (u8.max(2) < 70)) & (((xx < 185) & (yy > 840)) | ((xx > 690) & (yy > 860)) | ((xx > 590) & (yy > 1030))) & (cv2.dilate(bow, E(6)) == 0)).astype(np.uint8)
n, l, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(deco, E(3)))
deco = np.isin(l, [i for i in range(1, n) if st[i, 4] > 900])
free = (cv2.dilate(obj, E(4)) == 0) & ~deco
glasses = (yy > 235) & (yy < 435) & (xx > 195) & (xx < 700); free &= ~glasses
# --- lighting: smooth lit concrete vs. what is there -> shadow ratio of card/bow
resid = (cv2.dilate(bow, E(34)) > 0) & (yy > 812) & ~deco & ((im[..., 2]-im[..., 0] > 14) | (u8.max(2) < 78))   # dark/red rim left around the bow
hole = ((cv2.dilate(obj, E(9)) > 0) | (cv2.dilate(resid.astype(np.uint8), E(5)) > 0)) & ~deco
f0 = (~hole & ~deco).astype(np.float32)   # fill objects with concrete colour first, so no red/green bleeds in
fill = G(im*f0[..., None], 12)/(G(f0, 12)[..., None]+1e-6); fill = np.where((G(f0, 12) > .02)[..., None], fill, G(im*f0[..., None], 60)/(G(f0, 60)[..., None]+1e-6))
filled = np.clip(np.where((f0 > 0)[..., None], im, fill), 0, 255).astype(np.uint8)
med = np.stack([cv2.medianBlur(filled[..., c], 15) for c in range(3)], -1).astype(np.float32)
f = (free & ~hole).astype(np.float32); cf = G(f, 5)
near = G(med*f[..., None], 5)/(cf[..., None]+1e-6); far = G(med*f[..., None], 30)/(G(f, 30)[..., None]+1e-6)
t = np.clip(cf*2.5, 0, 1)[..., None]; low = near*t + far*(1-t)
do = cv2.distanceTransform((obj == 0).astype(np.uint8), cv2.DIST_L2, 5)
dd = cv2.distanceTransform((~deco).astype(np.uint8), cv2.DIST_L2, 5)
fit = free & (do > 60) & (dd > 40) & (yy > 440) & (yy < 1140)
u, v = xx/W-.5, yy/H-.7
A = np.stack([np.ones_like(u), u, v, u*u, u*v, v*v], -1).astype(np.float64)
i = np.where(fit.ravel())[0][::7]
lit = np.stack([(A @ np.linalg.lstsq(A.reshape(-1, 6)[i], low[..., c].ravel()[i], rcond=None)[0]) for c in range(3)], -1).astype(np.float32)
fall = (1 - ss(30, 75, do))                      # only the light change close to the card/bow is its shadow
# the shadow is measured on its own (brightness only, dark pixels included) so it stays soft and neutral
gray = im.mean(2); fs = ((cv2.dilate(obj, E(5)) == 0) & ~deco & ~glasses).astype(np.float32)
gf = G(gray*fs, 6)/(G(fs, 6)+1e-6); gf = np.where(fs > 0, gray, gf).astype(np.uint8)
gm = cv2.medianBlur(gf, 11).astype(np.float32)
def ncs(s): return G(gm*fs, s)/(G(fs, s)+1e-6)
ts = np.clip(G(fs, 4)*2.5, 0, 1); sl = ncs(4)*ts + ncs(14)*(1-ts)
S = 1 + (np.clip(sl/lit.mean(2), .2, 1.0) - 1)*fall
S = np.repeat(G(S.astype(np.float32), 1.5)[..., None], 3, 2)
# --- clean plate: texture (im/low) kept where concrete is visible, quilted elsewhere
tex = im/np.maximum(low, 1)
need = ((cv2.dilate(obj, E(10)) > 0) | hole) & ~deco
ok = free & (cv2.dilate(deco.astype(np.uint8), E(6)) == 0) & (cv2.dilate((obj > 0).astype(np.uint8) | hole.astype(np.uint8), E(6)) == 0) & (yy > 440)
B, O = 44, 16; rng = np.random.default_rng(5)
bad = cv2.integral((~ok).astype(np.uint8))
cand = [(y, x) for y in range(440, H-B, 3) for x in range(0, W-B, 3) if bad[y+B, x+B]-bad[y, x+B]-bad[y+B, x]+bad[y, x] == 0]
print('donor blocks', len(cand))
def cut(err):                                    # min-cost vertical seam through an overlap
    c = err.copy()
    for r in range(1, len(c)):
        p = np.pad(c[r-1], 1, constant_values=1e9); c[r] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
    j = int(c[-1].argmin()); m = np.zeros_like(err)
    for r in range(len(c)-1, -1, -1):
        m[r, j:] = 1
        if r: lo = max(j-1, 0); j = lo + int(c[r-1, lo:j+2].argmin())
    return m
q = np.where(need[..., None], 1, tex); done = ~need
ys, xs = np.where(need)
for y in range(ys.min()-O, ys.max(), B-O):
    for x in range(xs.min()-O, xs.max(), B-O):
        y0, x0 = min(y, H-B), min(x, W-B); w = (slice(y0, y0+B), slice(x0, x0+B))
        if not need[w].any(): continue
        dn = done[w][..., None]; pick = [cand[k] for k in rng.integers(len(cand), size=260)]
        # texture character changes across the photo: prefer donors at a similar place
        e = [(((tex[a:a+B, b:b+B]-q[w])**2*dn).sum()/(dn.sum()+1) + 2.5e-6*(abs(a-y0)+.5*abs(b-x0)), a, b) for a, b in pick]
        _, a, b = min(e); new = tex[a:a+B, b:b+B]
        m = np.ones((B, B), np.float32); er = ((new-q[w])**2).sum(2); dw = done[w]
        if dw[:, :O].mean() > .5: m[:, :O] *= cut(er[:, :O])
        if dw[:O].mean() > .5: m[:O] *= cut(er[:O].T).T
        m = np.where(dw, np.where(need[w], m, 0), 1)
        m = cv2.GaussianBlur(m, (0, 0), .8); m = np.where(dw, m, 1)[..., None].astype(np.float32)
        q[w] = q[w]*(1-m) + new*m; done[w] = True
edge = G(need.astype(np.float32), 1.5)[..., None]; q = q*edge + tex*(1-edge)
base = low/np.maximum(S, .2)                     # existing light with the shadow taken out
base = np.where((need | (do < 75))[..., None], base*0 + lit, base)
bl = ss(20, 90, do)[..., None]; base = lit*(1-bl) + low*bl
plate = q*base
# --- put card + bow back, D px higher
sh = lambda a, fill: np.concatenate([a[D:], np.full_like(a[:D], fill)], 0)
out = plate*sh(S, 1.0)
a = G(cv2.dilate(obj, E(3)).astype(np.float32), 1.3); a2 = sh(a, 0)[..., None]
out = out*(1-a2) + sh(im, 0)*a2
# everything out of reach of the edit is copied from the input, untouched
R = np.maximum(1-ss(70, 95, do), sh(1-ss(70, 95, do), 0)); R *= ss(2, 10, dd); R *= ss(425, 445, yy)
out = im*(1-R[..., None]) + out*R[..., None]
cv2.imwrite(sys.argv[2], np.clip(out+.5, 0, 255).astype(np.uint8))
