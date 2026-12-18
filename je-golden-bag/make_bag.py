"""JE GOLDEN 1st anniversary shopping bag: blue mockup -> glossy silver bag with the lockup printed in code.
usage: python3 make_bag.py mockup.png out.png      (any size of the 1200x900 mockup; layout scales with K)
Steps: measure the front face (fitted edge lines -> 4 corners), remove the mockup text, recolour the bag
to silver keeping its shading, add gloss in the face's own perspective, print the artwork via homography."""
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

SRC, OUT = sys.argv[1], sys.argv[2]
HERE = '/home/user/website'
PRIDA = f'{HERE}/je-golden-door/font/Prida65.otf'
CINZEL = '/root/.fonts/Cinzel.ttf'
INTER = '/usr/share/fonts/opentype/inter/Inter-{}.otf'
STYLE = os.environ.get('STYLE', 'silver')                       # silver: full lockup in black ink; black: white wordmark only
INK = tuple(int(v) for v in os.environ.get('INK', '22,22,24' if STYLE == 'silver' else '240,238,234').split(','))

a = cv2.imread(SRC)
H, W = a.shape[:2]; K = W / 1200
hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV)
Y = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32)
blue_raw = ((hsv[..., 1] > 90) & (hsv[..., 0] > 100) & (hsv[..., 0] < 135)).astype(np.uint8)
ks = int(15 * K) | 1
bag = nd.binary_fill_holes(cv2.morphologyEx(blue_raw, cv2.MORPH_CLOSE, np.ones((ks, ks), np.uint8)))

# ---------- 1. front face corners from fitted edge lines ----------
def sub(arr, thr):
    i = int(np.argmax(arr > thr))
    return np.nan if i == 0 else i - 1 + (thr - arr[i - 1]) / (arr[i] - arr[i - 1] + 1e-9)
xs = np.arange(int(480 * K), int(840 * K), max(1, int(5 * K))); top = []
for x in xs:
    if 590 * K < x < 730 * K: top.append(np.nan); continue          # rope holes
    col = Y[:, x]; y0 = int(200 * K); d = y0 + int(np.argmax(col[y0:int(420 * K)] < 40))
    top.append(d + sub(col[d:int(420 * K)], 55))
top = np.array(top); ok = ~np.isnan(top); pt = np.polyfit(xs[ok], top[ok], 1)
ys = np.arange(int(400 * K), int(700 * K), max(1, int(5 * K))); left = []
for y in ys:
    x0 = int(380 * K); d = x0 + int(np.argmax(Y[y, x0:int(560 * K)] < 45)); left.append(d + sub(Y[y, d:int(560 * K)], 66))
pl = np.polyfit(ys, left, 1)
ys2 = np.arange(int(260 * K), int(570 * K), max(1, int(5 * K)))
pr = np.polyfit(ys2, [int(820 * K) + np.argmax(bag[y, int(820 * K):int(920 * K)] < 0.5) - 0.5 for y in ys2], 1)
xs3 = np.arange(int(500 * K), int(860 * K), max(1, int(5 * K)))
pb = np.polyfit(xs3, [int(560 * K) + np.argmax(bag[int(560 * K):int(760 * K), x] < 0.5) - 0.5 for x in xs3], 1)
def X(ph, pv):
    x = (pv[0] * ph[1] + pv[1]) / (1 - pv[0] * ph[0]); return [x, np.polyval(ph, x)]
C = np.float32([X(pt, pl), X(pt, pr), X(pb, pr), X(pb, pl)])        # TL TR BR BL
print('front face corners @1200:', (C / K).round(1).tolist())

front = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(front, C.astype(np.int32), 1)
# face coordinates (u, v) in [0,1] for every pixel
Hm = cv2.getPerspectiveTransform(np.float32([[0, 0], [1, 0], [1, 1], [0, 1]]), C)
gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
uv = cv2.perspectiveTransform(np.stack([gx, gy], -1).reshape(-1, 1, 2), np.linalg.inv(Hm)).reshape(H, W, 2)
U, V = uv[..., 0], uv[..., 1]

# ---------- 2. remove the mockup text (low-saturation marks on the face, not the rope) ----------
inner = cv2.erode(front, np.ones((int(6 * K) | 1,) * 2, np.uint8))
lowsat = ((hsv[..., 1] < 160) & (inner > 0)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(lowsat)
txt = np.zeros((H, W), np.uint8); rope_m = np.zeros((H, W), np.uint8)
for i in range(1, n):
    comp = lab == i
    if V[comp].min() > 0.40:                         # rope + its holes sit high on the face; the text is lower
        txt[comp] = 1
    elif st[i, 4] > 200 * K * K:
        rope_m[comp] = 1
txt = cv2.dilate(txt, np.ones((int(5 * K) | 1,) * 2, np.uint8))
clean = cv2.inpaint(a, txt, 5 * K, cv2.INPAINT_TELEA)
Yc = cv2.cvtColor(clean, cv2.COLOR_BGR2GRAY).astype(np.float32)
Ys = cv2.bilateralFilter(Yc, int(9 * K) | 1, 12, 4 * K)          # glossy: lose the paper grain, keep the folds

# ---------- 3. silver ----------
frontf = cv2.GaussianBlur(front.astype(np.float32), (0, 0), 0.7 * K)
# front face: smooth shading + perspective-correct environment reflections
# the face is one smooth gradient: fit it (cubic in u,v) so no trace of the old text survives;
# keep only darker residuals (the rope's shadow) away from where the text was
def basis(u, v): return np.stack([u**i * v**j for i in range(4) for j in range(4 - i)], -1)
fitm = (inner > 0) & (cv2.dilate(txt, np.ones((int(9 * K) | 1,) * 2, np.uint8)) == 0) & (hsv[..., 1] > 150)
co, *_ = np.linalg.lstsq(basis(U[fitm], V[fitm]), Ys[fitm], rcond=None)
fitF = basis(U, V) @ co
txs = cv2.GaussianBlur(cv2.dilate(txt, np.ones((int(9 * K) | 1,) * 2, np.uint8)).astype(np.float32), (0, 0), 3 * K)
YF = fitF + np.minimum(Ys - fitF, 0) * (1 - txs)
tf = np.clip((YF - 72) / 45, 0, 1)
d = 0.80 * U - 0.60 * V
sheen = 72 * np.exp(-((d - 0.18) / 0.085) ** 2) + 36 * np.exp(-((d + 0.32) / 0.07) ** 2)
dark = -58 * np.exp(-((d - 0.46) / 0.13) ** 2) - 22 * np.exp(-((d + 0.06) / 0.06) ** 2)
edge = 45 * np.exp(-np.clip(V, 0, None) / 0.004) * (V > -0.002)  # bright lip of the top fold
gF = 150 + 62 * tf + 18 * (1 - V) + sheen + dark + edge
# other faces (gusset, inside, flaps): keep their relative shading, metallic contrast
gO = 46 + 2.25 * (Ys - 16)
gO += 30 * np.exp(-((Ys - 55) / 10) ** 2)                         # sheen on the lit panels
gO += 38 * np.exp(-((gx / K - 0.55 * (gy / K) - 168) / 14) ** 2) * (gy > 330 * K)   # soft reflection streak down the gusset
g = gF * frontf + gO * (1 - frontf)
tint = np.float32([1.02, 0.995, 0.975])                           # BGR: a cool, slightly blue silver
if STYLE == 'black':
    # glossy black: deep base, the same reflections much softer, folds still readable
    sheen *= 0.42; dark *= 0.25; edge *= 0.9
    gF = 20 + 16 * tf + 6 * (1 - V) + sheen + dark + edge
    gO = 9 + 0.55 * (Ys - 16) + 12 * np.exp(-((Ys - 55) / 10) ** 2)
    gO += 13 * np.exp(-((gx / K - 0.55 * (gy / K) - 168) / 14) ** 2) * (gy > 330 * K)
    g = gF * frontf + gO * (1 - frontf)
    tint = np.float32([1.0, 1.0, 1.0])
silver = np.clip(g[..., None] * tint, 0, 255)

# blend: how "bag" each pixel is (anti-aliased edges, rope stays)
sat = hsv[..., 1].astype(np.float32)
hue_ok = ((hsv[..., 0] > 95) & (hsv[..., 0] < 140)).astype(np.float32)
alpha = np.clip((sat - 30) / 80, 0, 1) * hue_ok
alpha = np.maximum(alpha, txt * front)                            # inpainted text pixels are bag
alpha = np.where(bag | (cv2.dilate(bag.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0), alpha, 0)
alpha = alpha[..., None]
out = clean.astype(np.float32) * (1 - alpha) + silver * alpha

# floor: remove the blue bounce light around the bag (keep brightness, take the backdrop's colour)
lab_ = cv2.cvtColor(np.clip(out, 0, 255).astype(np.uint8), cv2.COLOR_BGR2LAB).astype(np.float32)
far = np.ones((H, W), bool); far[int(150 * K):int(800 * K), int(300 * K):int(950 * K)] = False
ref = lab_[far][:, 1:].mean(0)
near = cv2.GaussianBlur((cv2.dilate(bag.astype(np.uint8), np.ones((int(200 * K) | 1,) * 2, np.uint8))).astype(np.float32), (0, 0), 30 * K)
w = (near * (1 - alpha[..., 0]))[..., None]
lab_[..., 1:] = lab_[..., 1:] * (1 - w) + ref * w
# rope: keep it white/neutral (it picked up blue from the bag)
rope = ((front > 0) | bag) & (hsv[..., 1] < 90) & (Y > 120)
rope = cv2.dilate(rope.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
lab_[rope, 1:] = lab_[rope, 1:] * 0.15 + ref * 0.85
out = cv2.cvtColor(np.clip(lab_, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)

# ---------- 4. artwork on the face (flat canvas -> homography) ----------
CW, CH = 2400, 1800                                               # 4:3 face
art = Image.new('RGBA', (CW, CH), (0, 0, 0, 0))
def text_layer(text, font, track=0.0):
    size = font.size; pad = size
    w = int(sum(font.getlength(c) for c in text) + track * size * (len(text) - 1) + 2 * pad)
    lay = Image.new('RGBA', (w, int(size * 2.2)), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay); x = pad
    for c in text:
        dr.text((x, size * 0.4), c, font=font, fill=(255, 255, 255, 255)); x += font.getlength(c) + track * size
    return lay.crop(lay.getbbox())
def fit(path, text, target, track):
    f = ImageFont.truetype(path, 200); w = text_layer(text, f, track).width
    return ImageFont.truetype(path, int(200 * target / w))
def put(lay, cx, cy):
    art.alpha_composite(lay, (int(round(cx - lay.width / 2)), int(round(cy - lay.height / 2))))
je = text_layer('JE GOLDEN', fit(PRIDA, 'JE GOLDEN', CW * 0.56, 0.06), 0.06)
# the rope rests on the wordmark: its lowest point overlaps the letter tops (OVER = fraction of cap height)
ROPE_V = float(V[rope_m > 0].max()); OVER = float(os.environ.get('OVER', 0.30))
cap = je.height
JY = ROPE_V * CH - OVER * cap + cap / 2
print('rope bottom v %.3f, wordmark v %.3f-%.3f' % (ROPE_V, (JY - cap / 2) / CH, (JY + cap / 2) / CH))
if STYLE == 'black':
    JY = CH * float(os.environ.get('JV', 0.5))                   # centred on the face
put(je, CW / 2, JY)
if STYLE == 'silver':
    cz = ImageFont.truetype(CINZEL, int(CW * 0.026)); cz.set_variation_by_axes([400])
    ann = text_layer('1ST  ANNIVERSARY', cz, 0.42)
    AY = JY + je.height / 2 + CW * 0.045
    put(ann, CW / 2, AY)
    dr = ImageDraw.Draw(art); gp, ln, lw = CW * 0.027, CW * 0.08, max(2, int(CW * 0.0016))
    dr.line([(CW / 2 - ann.width / 2 - gp - ln, AY), (CW / 2 - ann.width / 2 - gp, AY)], fill=(255, 255, 255, 255), width=lw)
    dr.line([(CW / 2 + ann.width / 2 + gp, AY), (CW / 2 + ann.width / 2 + gp + ln, AY)], fill=(255, 255, 255, 255), width=lw)
    oy = text_layer('ONE YEAR IN MOTION.', ImageFont.truetype(INTER.format('SemiBold'), int(CW * 0.024)), 0.5)
    OYV = float(os.environ.get('OYV', 0.765))                         # centre of the ONE YEAR line on the face
    put(oy, CW / 2, CH * OYV)
    print('one year line v %.3f' % OYV)
A = np.asarray(art)[..., 3].astype(np.float32) / 255
SS = 2                                                            # supersample the warp, then area-downsample
Hs = cv2.getPerspectiveTransform(np.float32([[0, 0], [CW, 0], [CW, CH], [0, CH]]), C * SS)
Aw = cv2.warpPerspective(A, Hs, (W * SS, H * SS), flags=cv2.INTER_LINEAR)
Aw = cv2.resize(Aw, (W, H), interpolation=cv2.INTER_AREA)[..., None] * frontf[..., None]
# the rope hangs in front of the print
ropeA = cv2.GaussianBlur(cv2.dilate(rope_m, np.ones((3, 3), np.uint8)).astype(np.float32), (0, 0), 0.6 * K)
Aw = Aw * (1 - ropeA[..., None])
ink = np.float32(INK[::-1])
# printed ink under the gloss laminate: the bright reflections still pass over the print, softened
gloss = np.clip(sheen + edge, 0, None)[..., None] * (0.30 if STYLE == 'silver' else 0.15)
out = out * (1 - Aw) + (ink + gloss) * Aw
# backdrop: the mockup's JPEG banding (sharpened by the upscale) shows as faint shapes; smooth it away
# from the bag, keep a fine grain so it does not band again
keep = cv2.dilate((bag | (Aw[..., 0] > 0)).astype(np.uint8), np.ones((int(24 * K) | 1,) * 2, np.uint8)).astype(np.float32)
wbg = (1 - cv2.GaussianBlur(keep, (0, 0), 10 * K))[..., None]
smooth = cv2.GaussianBlur(out, (0, 0), 18 * K) + np.random.default_rng(1).normal(0, 0.9, (H, W, 1)).astype(np.float32)
out = out * (1 - wbg) + smooth * wbg
cv2.imwrite(OUT, np.clip(out + 0.5, 0, 255).astype(np.uint8))
print('saved', OUT, (W, H), 'art in face:', float(((Aw[..., 0] > 0.02) & (front == 0)).sum()), 'px outside')
