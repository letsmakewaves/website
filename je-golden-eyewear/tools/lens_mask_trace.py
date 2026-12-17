"""Clean lens mask for the rear-view cutout: trace the lens' left edge (dark gasket) and right edge
(start of the silver rim) row by row, smooth both curves, close the top, and draw an anti-aliased mask.
usage: lens_mask_trace.py cutout.png mask_out.png"""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
from scipy.signal import savgol_filter
im = Image.open(sys.argv[1]).convert('RGBA'); a = np.asarray(im).astype(float)
al = a[..., 3]; Ls = nd.median_filter(a[..., :3] @ [0.299, 0.587, 0.114], 5)
# rough lens (alpha ~0.84) -> ellipse used only to seed each row inside the lens
core = (al > 195) & (al < 230); core = nd.binary_opening(core, iterations=3)
lab, n = nd.label(core); core = lab == (np.argmax(nd.sum(core, lab, range(1, n + 1))) + 1)
c = max(cv2.findContours(core.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=len)[:, 0, :]
pts = c[c[:, 1] < im.height - 20].astype(np.float32)
for _ in range(4):                                         # trimmed ellipse fit
    (cx, cy), (w, h), ang = cv2.fitEllipse(pts); t = np.deg2rad(ang)
    x, y = pts[:, 0] - cx, pts[:, 1] - cy
    r = np.hypot((x * np.cos(t) + y * np.sin(t)) / (w / 2), (-x * np.sin(t) + y * np.cos(t)) / (h / 2))
    pts = pts[np.abs(r - 1) < np.percentile(np.abs(r - 1), 80)]
seed = np.zeros(al.shape, np.uint8); cv2.ellipse(seed, ((cx, cy), (w, h), ang), 1, -1)
ys, xl, xr = [], [], []
for yv in range(im.height):
    xs = np.where(seed[yv])[0]
    if len(xs) < 4: continue
    i = j = int(xs.mean())
    while i > 0 and Ls[yv, i] > 60 and al[yv, i] > 100: i -= 1          # left: dark gasket
    while j < im.width - 1 and Ls[yv, j] < 128 and al[yv, j] > 200: j += 1  # right: silver rim
    lx = np.where(core[yv])[0]                               # cutout's own lens pixels (alpha ~0.84):
    if len(lx) and 0 < lx.max() + 1 - j < 60: j = lx.max() + 1  # reach past bright reflections near the rim
    ys.append(yv); xl.append(i + 1); xr.append(j - 1)
ys = np.array(ys, float)
xr = np.array(xr, float)
def robust_poly(y, x, deg, it=6):                          # the rim's inner edge is one smooth curve:
    keep = np.ones(len(y), bool)                           # fit it with a trimmed polynomial, no wobble
    for _ in range(it):
        p = np.polyfit(y[keep], x[keep], deg); res = x - np.polyval(p, y)
        keep = np.abs(res - np.median(res[keep])) < 2.5 * np.median(np.abs(res[keep] - np.median(res[keep]))) + 2
    return np.polyval(p, y)
xr = robust_poly(ys, xr, 4)
xl = robust_poly(ys, np.array(xl, float), 4)            # gasket edge: same treatment
# close the top: extend both edges upward (quadratic in y) until they meet
k = 60; pl = np.polyfit(ys[:k], xl[:k], 2); pr = np.polyfit(ys[:k], xr[:k], 2)
top = []
for yv in np.arange(ys[0] - 1, ys[0] - 120, -1):
    l, r = np.polyval(pl, yv), np.polyval(pr, yv)
    lx = np.where(core[int(yv)])[0]
    if r - l < 2 or len(lx) == 0: break                       # never above the cutout's own lens
    l, r = max(l, lx.min() - 3), min(r, lx.max() + 3)
    if r - l < 2: break
    top.append((yv, l, r))
top = top[::-1]
Y = np.concatenate([[t[0] for t in top], ys]); XL = np.concatenate([[t[1] for t in top], xl])
XR = np.concatenate([[t[2] for t in top], xr])
S = 4                                                       # supersampled polygon = anti-aliased edge
big = Image.new('L', (im.width * S, im.height * S), 0)
poly = [(x * S, y * S) for x, y in zip(XL, Y)] + [(x * S, y * S) for x, y in zip(XR[::-1], Y[::-1])]
ImageDraw.Draw(big).polygon(poly, fill=255)
big.resize(im.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8)).save(sys.argv[2])
print('rows', int(Y[0]), int(Y[-1]))
