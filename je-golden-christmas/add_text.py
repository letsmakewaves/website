"""JE GOLDEN wordmark (real Prida65) engraved in the concrete above the glasses + Christmas message printed on the card.
Output is 2x the photo so the small text is crisp. usage: add_text.py in.png out.png [headline option 1-8]"""
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
PRIDA = HERE + '/../je-golden-door/font/Prida65.otf'; ITAL = HERE + '/fonts/CormorantGaramond-Italic.ttf'
K, SS = 2, 4                                     # output scale, text supersampling
src = full = Image.open(sys.argv[1]).convert('RGB'); PAD = (full.height-1152)//2     # taller formats: same layout, centred
if PAD: src = full.crop((0, PAD, full.width, PAD+1152))
W, H = src.width*K, src.height*K
im = np.asarray(src.resize((W, H), Image.LANCZOS)).astype(np.float32)
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)

# ---------- lens: the AI wrote 'JE GOLBEN' inside the left arm. Clean the arm, then put back the real print
# (je-golden-temple-print-mask.png is lifted from the client's own photo of the frame, so it is the true lettering)
def fix_lens(im):
    x0, x1, xm, yc, sl = 280.5, 326.0, 303.6, 306.7, .0215       # old word, its centre, slope of the arm (photo px)
    out = im.copy(); xs = np.arange(int(x0*K), int(x1*K)); prof = {}
    yr = np.arange(int(299.5*K), int(314.5*K)); px = im
    def col(xa, xb):                                             # arm shading along its slope, beside the word
        c = np.arange(int(xa*K), int(xb*K)); r = []
        for d in range(-24, 28):
            r.append(np.mean([cv2.getRectSubPix(px, (1, 1), (float(x), yc*K+d+(x-xm*K)*sl))[0, 0] for x in c], 0))
        return np.array(r, np.float32)
    L, R = col(271, 279), col(325.6, 327.2)
    for x in xs:
        t = (x-xs[0])/(len(xs)-1); p = L*(1-t)+R*t; o = (x-xm*K)*sl
        e = min(1, (x-xs[0]+1)/3, (xs[-1]-x+1)/3)
        for y in yr:
            d = y-yc*K-o+24; w = np.clip(min((y-yr[0])/3, (yr[-1]-y)/3), 0, 1)*e
            if 0 <= d < len(p)-1: i = int(d); v = p[i]*(1-(d-i))+p[i+1]*(d-i); out[y, x] = im[y, x]*(1-w)+v*w
    m = np.asarray(Image.open(HERE + '/je-golden-temple-print-mask.png')).astype(np.float32)/255
    k = 43.4*K/(m.shape[1]-4); cy, cx = (m.shape[0]-1)/2, (m.shape[1]-1)/2
    m = cv2.copyMakeBorder(m, 6, 6, 6, 6, cv2.BORDER_CONSTANT); cy += 6; cx += 6
    M = np.float32([[k, 0, xm*K-k*cx], [k*sl, k, yc*K-k*cy-k*sl*cx]])
    w = np.clip(cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_AREA if k < .5 else cv2.INTER_LINEAR)*1.05, 0, 1)[..., None]
    return out*(1-w) + np.float32([122, 74, 50])*w               # same tint the lens gives the old print
im = fix_lens(im)

def fix_small_print(im):
    """rest of the arm print, from the client's own frame photos: '| 1ST ANNIVERSARY' (left, partly behind the
    crossing arm as on the real frame) and 'ED EDITION | UV PROTECTION CE' (right). coordinates are output px (K=2)."""
    gy, gx = np.mgrid[0:H, 0:W].astype(np.float32); rng = np.random.default_rng(4)
    step = lambda a, b, x: np.clip((x-a)/(b-a), 0, 1)
    load = lambda n: np.asarray(Image.open(f'{HERE}/{n}')).astype(np.float32)/255
    def clean(im, x0, x1, top, bot, w):                       # shade between the bare arm just above and below the print
        soft = cv2.GaussianBlur(im, (0, 0), 1.2); out = im.copy(); X = np.arange(x0-30, x1+30)
        def row(f):
            r = np.array([soft[int(round(f(min(max(x, x0+7), x1)))), min(max(x, x0+7), x1)] for x in X])
            return cv2.GaussianBlur(r[None].astype(np.float32), (0, 0), 9)[0][30:-30]
        T, B = row(top), row(bot)
        for i, x in enumerate(range(x0, x1)):
            t0, b0 = top(x), bot(x); ys = np.arange(int(t0), int(b0)+1); t = np.clip((ys-t0)/(b0-t0), 0, 1)[:, None]
            v = T[i]*(1-t)+B[i]*t + rng.normal(0, .8, (len(ys), 1)); e = (w[ys, x]*np.minimum(1, np.minimum(ys-t0+1, b0-ys+1)/2).clip(0, 1))[:, None]
            out[ys, x] = im[ys, x]*(1-e) + v*e
        return out
    def put(im, m, k, sx, sy, X, Y, shear, col, w):
        m = cv2.copyMakeBorder(m, 5, 5, 5, 5, cv2.BORDER_CONSTANT); sx += 5; sy += 5
        n = 4                                                 # supersampled so the thin strokes stay clean
        M = np.float32([[k*n, 0, (X-k*sx-600)*n], [k*n*shear, k*n, (Y-k*sy-k*shear*sx-590)*n]])
        big = cv2.warpAffine(m, M, (620*n, 50*n), flags=cv2.INTER_CUBIC).clip(0, 1); a = np.zeros((H, W), np.float32)
        a[590:640, 600:1220] = cv2.resize(big, (620, 50), interpolation=cv2.INTER_AREA)
        a = (a*w)[..., None]; return im*(1-a) + np.float32(col)*a
    # right lens
    w = step(938, 940, gx)*(1-step(1172, 1176, gx))
    im = clean(im, 938, 1176, lambda x: 606.5-(x-941)*.022, lambda x: 624.0+(x-941)*.007, w)
    im = put(im, load('je-golden-temple-print-right-mask.png'), .718, 0, 16.0, 943.5, 616.0, -.002, (116, 69, 47), step(939, 942, gx))
    # left lens: only above the arm that crosses in front
    edge = np.interp(gx[0], [640, 650, 660, 670, 680, 688, 694, 705, 800], [634, 630.5, 626.5, 622.5, 618.8, 616, 612.5, 609.5, 606])
    w = np.clip((edge[None]-gy)/2, 0, 1)*step(651, 653, gx)*(1-step(698, 706, gx))
    ref = im[600:640, 542:556].mean(1); out = im.copy()       # bare arm left of the print, followed along the arm's slope
    ref2 = im[600:640, 651:653].mean(1)
    for x in range(651, 707):
        d = np.arange(600, 636); o = (x-652)*.0215; src = np.clip(d-o-600, 0, 38); i = src.astype(int); f = (src-i)[:, None]
        v = ref2[i]*(1-f)+ref2[i+1]*f; e = (w[d, x]*step(603.5+o, 606+o, d))[:, None]; out[d, x] = im[d, x]*(1-e)+v*e
    im = out
    return put(im, load('je-golden-temple-print-left-mask.png')**1.4, .417, 213-222, 31.6, 650, 614.3, .0055, (118, 71, 48), w*(1-step(689, 691, gx)))
im = np.clip(fix_small_print(im), 0, 255).astype(np.float32)
CX = 433.5                                       # centre of the glasses (and of the bow knot)

def line(text, font, size, cx, base, track=0., wght=None, width=None):
    """one centred line -> coverage mask at output size. units = photo px. optical centring on the ink."""
    q = K*SS
    def mk(sz):
        f = ImageFont.truetype(font, sz*q)
        if wght: f.set_variation_by_axes([wght])
        return f
    def xs(f, sz):
        if not track: return [(0, text)]
        return [(f.getlength(text[:i+1]) - f.getlength(text[i]) + i*track*sz*q, ch) for i, ch in enumerate(text)]
    def ink(f, sz):
        b = [(x+f.getbbox(c, anchor='ls')[0], x+f.getbbox(c, anchor='ls')[2]) for x, c in xs(f, sz) if c.strip()]
        return min(a for a, _ in b), max(b_ for _, b_ in b)
    f = mk(size)
    if width: a, b = ink(f, size); size *= width*q/(b-a); f = mk(size)
    a, b = ink(f, size); x0 = cx*q - (a+b)/2
    top, bot = int((base-size*1.7)*K), int((base+size*1.1)*K)
    m = Image.new('L', (W*SS, (bot-top)*SS), 0); d = ImageDraw.Draw(m)
    for x, c in xs(f, size): d.text((x0+x, base*q-top*SS), c, font=f, fill=255, anchor='ls')
    full = np.zeros((H, W), np.float32)
    full[top:bot] = np.asarray(m.resize((W, bot-top), Image.BOX), np.float32)/255
    ys, xx = np.where(full > .5); print(f'{text!r}: size {size:.1f}  x {xx.min()/K:.1f}-{xx.max()/K:.1f}  y {ys.min()/K:.1f}-{ys.max()/K:.1f}')
    return full

# ---------- wordmark, engraved: light comes from the top left (same as the glasses' shadow)
m = G(line('JE GOLDEN', PRIDA, 50, CX, 186, track=.06, width=300), .6)
def shift(a, dx, dy): return cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H))
inner = m*np.clip(1 - G(shift(m, 3.6, 4.2), 1.6), 0, 1)         # shadow cast into the groove by its top-left wall
lit = np.clip(G(shift(m, 1.6, 1.9), .8) - m, 0, 1)              # bottom-right lip catching light
ao = np.clip(G(m, 3.5) - m, 0, 1)                               # slight dirt/softening round the edge
rough = im/np.maximum(G(im, 14), 1)                             # concrete grain, a little stronger in the groove
g = im*(1 - m[..., None]*(1 - .60*rough**.5))
g *= 1 - .62*inner[..., None]; g *= 1 - .10*ao[..., None]
g += lit[..., None]*np.float32([66, 65, 62])*np.clip(rough, .7, 1.3)
im = g

# ---------- card message, printed: ink multiplies the paper so the paper texture shows through
INK = np.float32([44, 40, 40])/255
def ink(mask, col, a=.96):
    global im
    k = (G(mask, .45)*a)[..., None]; im = im*(1-k) + im*(col+.02)*k
CARD = 432
# headline options: font, body font, body size, body weight
OPT = {1: ('PinyonScript-Regular', ITAL, 21, 600), 2: ('ImperialScript-Regular', ITAL, 21, 600),
       3: ('Italianno-Regular', ITAL, 21, 600), 4: ('WindSong-Medium', ITAL, 21, 600),
       5: ('HerrVonMuellerhoff-Regular', ITAL, 21, 600), 6: ('MonsieurLaDoulaise-Regular', ITAL, 21, 600),
       7: ('BodoniModa-Italic', HERE + '/fonts/BodoniModa-Italic.ttf', 16.5, None),
       8: ('InstrumentSerif-Italic', HERE + '/fonts/InstrumentSerif-Italic.ttf', 20.5, None)}
name, body, bs, bw = OPT[int(sys.argv[3]) if len(sys.argv) > 3 else 4]
hf = f'{HERE}/fonts/{name}.ttf'
# fit the headline's ink inside a box on the card (max 370 wide, 74 tall, serifs smaller), centred at y=538
b = ImageFont.truetype(hf, 1000).getbbox('Merry Christmas', anchor='ls')
serif = int(sys.argv[3]) > 6 if len(sys.argv) > 3 else False
size = 1000*min((345 if serif else 370)/(b[2]-b[0]), 74/(b[3]-b[1]))
ink(line('Merry Christmas', hf, size, CARD, 538 - (b[1]+b[3])/2*size/1000), INK)
ink(line('Thank you for seeing the world with us.', body, bs, CARD, 598, wght=bw, track=.01), INK)
ink(line('— JE GOLDEN', PRIDA, 14.5, CARD, 632, track=.10), INK)
res = np.clip(im+.5, 0, 255).astype(np.uint8)
if PAD:
    big = np.asarray(full.resize((full.width*K, full.height*K), Image.LANCZOS)).copy(); m = 8*K
    big[PAD*K+m:PAD*K+H-m] = res[m:H-m]; res = big
Image.fromarray(res).save(sys.argv[2])
