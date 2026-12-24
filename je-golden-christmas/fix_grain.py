"""Break up the straight edges where two different concrete grains meet (old napkin outline, old bow position).
Light is left alone (only smoothed across the edge); the grain on both sides is interleaved in irregular
patches copied from real concrete on the other side. Objects are not touched. usage: fix_grain.py in.png out.png"""
import sys
import numpy as np, cv2
im = cv2.imread(sys.argv[1]).astype(np.float32); H, W = im.shape[:2]
u8 = im.astype(np.uint8); hsv = cv2.cvtColor(u8, cv2.COLOR_BGR2HSV)
yy, xx = np.mgrid[0:H, 0:W]; rng = np.random.default_rng(11)
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
E = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))
soft = lambda t, k=.17: 1 + k*np.tanh((t-1)/k)
dil = lambda m, r: cv2.dilate(m.astype(np.uint8), E(r)) > 0
def ss(a, b, x): q = np.clip((x-a)/(b-a), 0, 1); return q*q*(3-2*q)
# ---- objects
c = cv2.morphologyEx(((hsv[..., 1] > 75) | (u8.max(2) < 62)).astype(np.uint8), cv2.MORPH_CLOSE, E(2))
n, l, st, _ = cv2.connectedComponentsWithStats(c); obj = np.isin(l, [i for i in range(1, n) if st[i, 4] > 350])
obj[478:732, 134:731] = True
gl = np.zeros((H, W), np.uint8)
for p in ((317, 317), (551, 317)): cv2.ellipse(gl, p, (104, 58), 0, 0, 360, 1, -1)
cv2.rectangle(gl, (213, 286), (653, 324), 1, -1); cv2.line(gl, (300, 345), (243, 382), 1, 20); cv2.line(gl, (570, 345), (622, 377), 1, 20)
obj |= gl > 0
good = ~dil(obj, 4)
gsh = dil(gl, 30) & (yy > 285) & (yy < 425)                 # glasses' own shadow: never used as a source
# ---- light / grain split
f = (~dil(obj, 2)).astype(np.float32)[..., None]
nc = lambda x, s: G(x*f, s)/(G(f, s)[..., None]+1e-4)
base = nc(im, 40); fill = np.where(f > 0, im, base).clip(0, 255).astype(np.uint8)
med = np.stack([cv2.medianBlur(fill[..., k], 13) for k in range(3)], -1).astype(np.float32)
low = nc(med, 5); tex = im/np.maximum(low, 1)
calm = soft(tex)                             # copied grain carries no big specks, so nothing repeats
src_ok = ~dil(obj, 7) & ~gsh & (low.mean(2) > 95)
def noise(s1, s2=3.5, w=.35):
    a = G(rng.standard_normal((H, W)).astype(np.float32), s1); b = G(rng.standard_normal((H, W)).astype(np.float32), s2)
    a = a/a.std() + w*b/b.std(); r = np.sort(a.ravel()); return (np.searchsorted(r, a.ravel())/a.size).reshape(H, W).astype(np.float32)
def pull(want, zone, offs):
    """grain for the pixels in `want`, taken from inside `zone` by random shifts (patchwise)"""
    global tex, calm
    best = np.full((H, W), -1, np.float32); out = calm.copy(); z = src_ok & zone
    for dx, dy in offs:
        M = np.float32([[1, 0, -dx], [0, 1, -dy]])
        ok = cv2.warpAffine(z.astype(np.uint8), M, (W, H), flags=cv2.INTER_NEAREST) > 0
        sc = np.where(ok, noise(9), -1); t = cv2.warpAffine(calm, M, (W, H), flags=cv2.INTER_NEAREST)
        m = sc > best; best[m] = sc[m]; out[m] = t[m]
    return out, want & (best >= 0) & good
def put(new, m):
    global tex
    a = (G(m.astype(np.float32), 1.3)*good)[..., None]; tex = tex*(1-a) + new*a
R = lambda a, b, k: [(int(rng.integers(*a)), int(rng.integers(*b))) for _ in range(k)]
def edge(d, along, strip=9, wd=80):
    """d = signed distance to the edge (negative side / positive side), along = weight along the edge"""
    n_ = noise(10); wob = 14*(noise(22)-.5)
    p = ss(-wd, wd, d+wob); pos = n_ < p
    act = along > noise(16)
    return (act & (d < strip) & pos & (p > .02)), (act & (d > -strip) & ~pos & (p < .98))
# around the bow tails: too smooth where the bow used to be -> real grain from just below it
AMP = float(sys.argv[3]) if len(sys.argv) > 3 else .75
q = ss(735, 775, yy)*(1-ss(930, 1010, yy))*ss(150, 260, xx)*(1-ss(600, 700, xx))
keep = calm; calm = 1 + (soft(tex, .30)-1)*AMP
nw, m = pull(q*1.04 > noise(13), (yy > 950) & (yy < 1130) & (xx > 215) & (xx < 590), R((-200, 200), (60, 330), 44))
put(nw, m)
calm = soft(tex)
# right edge of the old napkin (x~728), left edge (x~137), top edge (y~102)
for d, along, zp, zn, op, on in (
    (xx-728., ss(120, 190, yy)*(1-ss(482, 500, yy)), xx > 738, (xx < 716) & (xx > 560), R((12, 150), (-70, 70), 26), R((-150, -12), (-70, 70), 26)),
    (137.-xx, ss(215, 270, yy)*(1-ss(482, 500, yy)), (xx < 127), (xx > 149) & (xx < 330), R((-120, -12), (-70, 70), 26), R((12, 150), (-70, 70), 26)),
    (102.-yy, ss(180, 230, xx)*(1-ss(620, 690, xx)), yy < 92, (yy > 114) & (yy < 240), R((-80, 80), (-95, -12), 26), R((-80, 80), (12, 120), 26)),
    # old card position: its left and right ends just under the card
    (134.-xx, ss(722, 738, yy)*(1-ss(800, 850, yy)), (xx < 126) & (yy > 560) & (yy < 815), (xx > 150) & (xx < 330) & (yy > 740), R((-130, -10), (-130, 40), 30), R((12, 170), (-40, 90), 30)),
    (xx-730., ss(722, 738, yy)*(1-ss(800, 850, yy)), (xx > 740) & (yy > 560) & (yy < 850), (xx < 718) & (xx > 590) & (yy > 740), R((10, 130), (-130, 40), 30), R((-150, -12), (-40, 90), 30))):
    d = d.astype(np.float32); a, b = edge(d, along)
    na, ma = pull(a, zp, op); nb, mb = pull(b, zn, on)
    put(na, ma); put(nb, mb); calm = soft(tex)
    s = G((np.abs(d) < 26).astype(np.float32), 9)*along*good      # light: smooth away the thin dark/bright rim
    sm = nc(low, 16); low = low*(1-s[..., None]) + sm*s[..., None]
Image = np.clip(tex*low+.5, 0, 255)
k = good[..., None]; cv2.imwrite(sys.argv[2], np.where(k, Image, im).astype(np.uint8))
