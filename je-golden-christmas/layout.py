"""Re-lay the evenly lit flat lay: taller canvas and/or no corner decorations. Centre group is never touched.
usage: layout.py in.png out.png PAD(rows added top and bottom, photo px) DECO(1|0)"""
import sys
import numpy as np, cv2
im = cv2.imread(sys.argv[1]).astype(np.float32); P, DECO = int(sys.argv[3]), int(sys.argv[4])
H, W = im.shape[:2]; HH = H+2*P; rng = np.random.default_rng(21)
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
E = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))
dil = lambda m, r: cv2.dilate(m.astype(np.uint8), E(r)) > 0
def ss(a, b, x): q = np.clip((x-a)/(b-a), 0, 1); return q*q*(3-2*q)
yy, xx = np.mgrid[0:H, 0:W]; u8 = im.astype(np.uint8); hsv = cv2.cvtColor(u8, cv2.COLOR_BGR2HSV)
# --- what is what
mid = np.zeros((H, W), bool); mid[478:732, 134:731] = True; mid[255:425, 205:700] = True; mid[720:955, 195:668] = True
c = cv2.morphologyEx(((hsv[..., 1] > 75) | (u8.max(2) < 75)).astype(np.uint8), cv2.MORPH_CLOSE, E(3))
corner = ((yy < 275) & ((xx < 330) | (xx > 630))) | ((yy > 835) & ((xx < 200) | (xx > 585)))
n, l, st, _ = cv2.connectedComponentsWithStats((c & corner & ~mid).astype(np.uint8))
deco = np.isin(l, [k for k in range(1, n) if st[k, 4] > 250])
obj = dil(deco, 3) | mid
# --- light / grain
f = (~obj).astype(np.float32); nc = lambda x, s: G(x*f[..., None], s)/(G(f, s)[..., None]+1e-5)
fill = np.where(f[..., None] > 0, im, nc(im, 40)).clip(0, 255).astype(np.uint8)
low = nc(np.stack([cv2.medianBlur(fill[..., k], 15) for k in range(3)], -1).astype(np.float32), 6)
tex = im/np.maximum(low, 1); T = np.float32([157, 164, 164])
dist = lambda m: cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)
def noise(s):
    a = G(rng.standard_normal((HH, W)).astype(np.float32), s); return a/a.std()
wob = 7*noise(9)+3*noise(3)
def place(a, off, fillv):                                  # original rows -> canvas rows
    o = np.full((HH,)+a.shape[1:], fillv, a.dtype); s0, s1 = max(0, -off), min(H, HH-off); o[s0+off:s1+off] = a[s0:s1]; return o
# --- which original pixels stay, and where
REACH = 74                                                 # decoration + its whole soft shadow
Y, X = np.mgrid[0:HH, 0:W]
ddC = place(dist(deco), P, 0.); eY = np.minimum(Y-P, P+H-1-Y) if P else np.full((HH, W), 1e3)
keepC = (ddC > REACH+wob) & (eY > 16+wob)
keepC |= place(dil(mid, 10), P, False)
qT = q = np.ones((HH, W, 3), np.float32); L = np.broadcast_to(T, (HH, W, 3)).copy(); q[keepC] = place(tex, P, 1.)[keepC]
wC = place(np.ones((H, W), np.float32), P, 0.)*ss(REACH-4, REACH+34, ddC)*(ss(8, 46, eY) if P else 1)
wC = np.maximum(wC, place(G(dil(mid, 24).astype(np.float32), 5), P, 0.)); L = L*(1-wC[..., None]) + place(low, P, 0.)*wC[..., None]
done = keepC.copy()
if DECO:
    for top in (True, False):
        m = deco & ((yy < H/2) if top else (yy >= H/2)); off = 0 if top else 2*P
        d = place(dist(m), off, 1e3); far = place((yy < 330) if top else (yy > 760), off, False)
        k = (d < 58+wob) & far; q[k] = place(tex, off, 1.)[k]; done |= k
        w = (1-ss(28, 66, d))*far; L = L*(1-w[..., None]) + place(low, off, 0.)*w[..., None]
# --- the rest: quilt from real concrete of the same photo, joined along least-visible seams
need = ~done; ok = ~dil(mid, 16) & (dist(deco) > 50)
B, O = 54, 20; bad = cv2.integral((~ok).astype(np.uint8))
cand = np.array([(y, x) for y in range(0, H-B, 4) for x in range(0, W-B, 4) if bad[y+B, x+B]-bad[y, x+B]-bad[y+B, x]+bad[y, x] == 0])
# big cracks/flecks are recognisable: a donor block holding one may be used once at most, and rarely
g1 = tex.mean(2); ev = cv2.morphologyEx(((g1 < .74) | (np.ptp(tex, 2) > .16)).astype(np.uint8), cv2.MORPH_CLOSE, E(2)); n, l, st, _ = cv2.connectedComponentsWithStats(ev)
big = np.isin(l, [k for k in range(1, n) if st[k, 4] > 22]).astype(np.float32); bigI = cv2.integral(big)
# never copy the large cracks or bright chips at all
odd = np.isin(l, [k for k in range(1, n) if st[k, 4] > 55]) | (cv2.morphologyEx((g1 > 1.32).astype(np.uint8), cv2.MORPH_CLOSE, E(3)) > 0) & (G((g1 > 1.32).astype(np.float32), 2) > .12)
ok &= ~dil(odd, 3); bad = cv2.integral((~ok).astype(np.uint8))
cand = np.array([(y, x) for y in range(0, H-B, 3) for x in range(0, W-B, 3) if bad[y+B, x+B]-bad[y, x+B]-bad[y+B, x]+bad[y, x] == 0])
# roughness of the grain, so new concrete is as rough/smooth as what is around it (no patches)
hp = np.clip(g1-G(g1, 4), -.2, .2); kp = (~obj & (dist(deco) > 40)).astype(np.float32)
Rg = np.sqrt(G(hp*hp*kp, 11)/(G(kp, 11)+1e-3)); tgt = place(Rg, P, 0.)*keepC; kk = keepC.astype(np.float32)
tgt = (G(tgt, 75)+1e-3*float(np.median(Rg[ok])))/(G(kk, 75)+1e-3); RI = cv2.integral(Rg); R2 = cv2.integral(Rg*Rg)
box = lambda I, a, b: (I[a+B, b+B]-I[a, b+B]-I[a+B, b]+I[a, b])/B**2
used = np.zeros((H, W), np.float32); print('fill %.1f%%' % (100*need.mean()), 'donors', len(cand))
def cut(err):
    c = err.copy()
    for r in range(1, len(c)): p = np.pad(c[r-1], 1, constant_values=1e9); c[r] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
    j = int(c[-1].argmin()); m = np.zeros_like(err)
    for r in range(len(c)-1, -1, -1):
        m[r, j:] = 1
        if r: lo = max(j-1, 0); j = lo+int(c[r-1, lo:j+2].argmin())
    return m
todo = need.copy()
for y in range(0, HH, B-O):
    for x in range(0, W, B-O):
        y0, x0 = min(y, HH-B), min(x, W-B); w = (slice(y0, y0+B), slice(x0, x0+B))
        if not todo[w].any(): continue
        dn = done[w]; best = None; tg = float(tgt[w].mean())
        for a, b in cand[rng.integers(len(cand), size=420)]:
            mr = box(RI, a, b); rough = (mr-tg)**2 + max(box(R2, a, b)-mr*mr, 0)
            if best is not None and 45*rough > best[0]: continue
            t = tex[a:a+B, b:b+B]; e = (((t-q[w])**2).mean(2)*dn).sum()/(dn.sum()+1) + .02*used[a:a+B, b:b+B].mean() + (bigI[a+B, b+B]-bigI[a, b+B]-bigI[a+B, b]+bigI[a, b] > 6)*(.006 + 1.*(used[a:a+B, b:b+B]*big[a:a+B, b:b+B]).max()) + 1e-6*abs(a-(y0-P)) + 45*rough
            if best is None or e < best[0]: best = (e, a, b)
        _, a, b = best; used[a:a+B, b:b+B] += 1; t = tex[a:a+B, b:b+B]; er = ((t-q[w])**2).sum(2); m = np.ones((B, B), np.float32)
        for side, v in (('l', dn[:, :O]), ('t', dn[:O]), ('r', dn[:, -O:]), ('b', dn[-O:])):
            if v.mean() < .5: continue
            if side == 'l': m[:, :O] *= cut(er[:, :O])
            if side == 't': m[:O] *= cut(er[:O].T).T
            if side == 'r': m[:, -O:] *= cut(er[:, -O:][:, ::-1])[:, ::-1]
            if side == 'b': m[-O:] *= cut(er[-O:][::-1].T).T[::-1]
        m = np.where(dn, m*need[w], 1).astype(np.float32); m = np.where(dn, G(m, .9)*need[w], 1)[..., None]
        q[w] = q[w]*(1-m) + t*m; done[w] = True; todo[w] = False
out = q*L
# the centre group is copied back bit for bit
z = place(G(dil(mid, 9).astype(np.float32), 2), P, 0.)[..., None]; out = out*(1-z) + place(im, P, 0.)*z
if DECO:                                                    # decorations: original pixels too
    for top in (True, False):
        m = deco & ((yy < H/2) if top else (yy >= H/2)); off = 0 if top else 2*P
        z = place(G(dil(m, 9).astype(np.float32), 2), off, 0.)[..., None]; out = out*(1-z) + place(im, off, 0.)*z
cv2.imwrite(sys.argv[2], np.clip(out+.5, 0, 255).astype(np.uint8))
