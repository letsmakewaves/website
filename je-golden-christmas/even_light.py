"""Even, bounced light over the whole flat lay: one brightness/colour for the concrete, softer object shadows.
Objects get the same smooth gain as the concrete under them; the white card keeps its white. usage: even_light.py in.png out.png"""
import sys
import numpy as np, cv2
im = cv2.imread(sys.argv[1]).astype(np.float32); H, W = im.shape[:2]
u8 = im.astype(np.uint8); hsv = cv2.cvtColor(u8, cv2.COLOR_BGR2HSV); yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
E = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*r+1, 2*r+1))
def ss(a, b, x): q = np.clip((x-a)/(b-a), 0, 1); return q*q*(3-2*q)
c = cv2.morphologyEx(((hsv[..., 1] > 75) | (u8.max(2) < 62)).astype(np.uint8), cv2.MORPH_CLOSE, E(2))
n, l, st, _ = cv2.connectedComponentsWithStats(c); obj = np.isin(l, [i for i in range(1, n) if st[i, 4] > 350])
card = np.zeros((H, W), bool); card[478:732, 134:731] = True
gl = np.zeros((H, W), np.uint8)
for p in ((317, 317), (551, 317)): cv2.ellipse(gl, p, (104, 58), 0, 0, 360, 1, -1)
cv2.rectangle(gl, (213, 286), (653, 324), 1, -1); cv2.line(gl, (300, 345), (243, 382), 1, 20); cv2.line(gl, (570, 345), (622, 377), 1, 20)
obj |= card | (gl > 0)
f = (cv2.dilate(obj.astype(np.uint8), E(3)) == 0).astype(np.float32)
def nc(x, m, s):
    d = G(m, s); return G(x*m[..., None], s)/(d[..., None]+1e-5), d
med = np.stack([cv2.medianBlur(np.where(f > 0, u8[..., k], nc(im, f, 40)[0][..., k]).clip(0, 255).astype(np.uint8), 15) for k in range(3)], -1).astype(np.float32)
low, _ = nc(med, f, 7)
# room light: smooth field through the open concrete (away from objects and their shadows)
dist = cv2.distanceTransform((~obj).astype(np.uint8), cv2.DIST_L2, 5)
u, v = xx/W-.5, yy/H-.5
A = np.stack([u**i*v**j for i in range(4) for j in range(4) if i+j <= 3], -1).astype(np.float64)
w = (f > 0) & (dist > 22); i = np.where(w.ravel())[0][::9]
def fit(sel): return np.stack([A @ np.linalg.lstsq(A.reshape(-1, A.shape[-1])[sel], med[..., k].ravel()[sel], rcond=None)[0] for k in range(3)], -1).astype(np.float32)
F = fit(i)
for _ in range(4):                                  # drop pixels darker than the field: those are shadows
    r = (med/F).mean(2).ravel()[i]; F = fit(i[(r > .95) & (r < 1.12)])
T = np.float32([157, 164, 164])                     # target concrete colour (B, G, R) = the light around the glasses
gain = np.clip(T/F, .9, 1.42)
# leftover slow unevenness on open concrete
rest = np.clip(low*gain/T, .5, 1.3).mean(2); o = w & (rest > .93)
om = o.astype(np.float32); d = G(om, 38); rs = G(rest.astype(np.float32)*om, 38)/(d+1e-5)
t = np.clip(d*4, 0, 1); gain = gain/(1 + (np.clip(rs, .93, 1.07)-1)*t)[..., None]
out = im*gain
# bounce: lift the shadows on the concrete, keep a soft contact shadow
sh = np.clip(low.mean(2)*gain.mean(2)/T.mean(), .25, 1.0)
lift = np.clip(sh**-.38, 1, 1.45); mk = f*ss(0, 5, dist)
lift = 1 + (G(lift.astype(np.float32), 2)-1)*G(mk, 1.2)
out *= lift[..., None]
# card: paper stays the same white, only its greys follow the light
b = card*ss(150, 215, im.mean(2))*(hsv[..., 1] < 70); b = G(b.astype(np.float32), .7)[..., None]*card[..., None]
out = out*(1-b) + im*b
# tiny red/brown crumbs just outside the ribbon -> plain concrete of the same shade as around them
red = (((hsv[..., 0] < 9) | (hsv[..., 0] > 168)) & (hsv[..., 1] > 120) & (yy > 630) & (yy < 955) & (xx > 195) & (xx < 670)).astype(np.uint8)
n, l, st, _ = cv2.connectedComponentsWithStats(red); bow = cv2.morphologyEx((l == 1+st[1:, 4].argmax()).astype(np.uint8), cv2.MORPH_CLOSE, E(4))
cs, _ = cv2.findContours(bow, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); bow = cv2.drawContours(np.zeros_like(bow), cs, -1, 1, -1)
bow = cv2.morphologyEx(bow, cv2.MORPH_OPEN, E(4))      # thin crumbs hanging on the outline are not ribbon
ring = (cv2.dilate(bow, E(20)) > 0) & (cv2.dilate(bow, E(2)) == 0) & ~card
crumb = cv2.dilate((ring & (out[..., 2]-out[..., 0] > 20)).astype(np.uint8), E(1)).astype(bool) & ring
cl = (ring & ~crumb).astype(np.float32); around, _ = nc(out, cl, 5)
grain = np.clip(im.mean(2)/np.maximum(G(im.mean(2), 3), 1), .9, 1.1)
cm = G(crumb.astype(np.float32), .8)[..., None]*ring[..., None]; out = out*(1-cm) + around*grain[..., None]*cm
print('crumb px', int(crumb.sum()))
hi = out > 235; out[hi] = 235 + 20*np.tanh((out[hi]-235)/20)*(im[hi] < 250) + (out[hi]-235).clip(0, 20)*(im[hi] >= 250)
cv2.imwrite(sys.argv[2], np.clip(out+.5, 0, 255).astype(np.uint8))
print('gain', gain.mean(2)[::230, ::170].round(2).tolist())
