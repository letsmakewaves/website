"""Typeset the JE GOLDEN anniversary flyer on the relit eyewear image (all text in code).
JE GOLDEN = official wordmark font Prida65 (as on the door decal / plate); 1ST ANNIVERSARY = Cinzel.
Temple prints are placed on measured centre lines of each temple face and checked to stay inside them.
usage: typeset.py relit.png out.png"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
HERE = '/home/user/website'
PRIDA = f'{HERE}/je-golden-door/font/Prida65.otf'
CINZEL = '/root/.fonts/Cinzel.ttf'
INTER = '/usr/share/fonts/opentype/inter/Inter-{}.otf'
import os
IVORY = (242, 236, 228)
# header/footer ink: ivory on a dark backdrop, charcoal on a light one (TEXT=dark)
INK = (40, 36, 34) if os.environ.get('TEXT') == 'dark' else IVORY

im = Image.open(sys.argv[1]).convert('RGB'); W, H = im.size
K = W / 1752                                               # layout is in 1752-px units; scales to any size (e.g. 4K)
def u(v): return int(round(v * K))                         # layout units -> pixels
_g = os.environ.get('GEOM')                                # optional: measure temple geometry on another render of the same shot
_gi = Image.open(_g).convert('RGB').resize((W, H), Image.LANCZOS) if _g else im
L = np.asarray(_gi).astype(float) @ [0.299, 0.587, 0.114]

def text_layer(text, font, track=0.0, fill=(255, 255, 255, 255)):
    """single line with letter-spacing (track in em); returns RGBA tightly cropped"""
    size = font.size; pad = size
    w = int(sum(font.getlength(c) for c in text) + track * size * (len(text) - 1) + 2 * pad)
    lay = Image.new('RGBA', (w, int(size * 2.2)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x = pad
    for c in text:
        d.text((x, size * 0.4), c, font=font, fill=fill); x += font.getlength(c) + track * size
    return lay.crop(lay.getbbox())

def fit_width(path, text, target, track, idx=0):
    f = ImageFont.truetype(path, 200, index=idx); w = text_layer(text, f, track).width
    return ImageFont.truetype(path, int(200 * target / w), index=idx)

def place_center(base, lay, cx, cy):
    base.alpha_composite(lay, (int(round(cx - lay.width / 2)), int(round(cy - lay.height / 2))))

canvas = im.convert('RGBA')
PART = os.environ.get('PART', 'all')       # all | temples (temple prints only) | hf (header + footer only)
HEAD_Y, FOOT_Y = float(os.environ.get('HEAD_Y', 245)), float(os.environ.get('FOOT_Y', 1985))   # layout units
if PART != 'temples':
    # ---------- header ----------
    HEAD_K = float(os.environ.get('HEAD_K', 1.0))        # header scale (story: larger in the open space)
    je = text_layer('JE GOLDEN', fit_width(PRIDA, 'JE GOLDEN', W * 0.52 * HEAD_K, 0.06), 0.06, INK + (255,))
    place_center(canvas, je, W / 2, u(HEAD_Y))
    cz = ImageFont.truetype(CINZEL, u(38 * HEAD_K)); cz.set_variation_by_axes([400])
    ann = text_layer('1ST  ANNIVERSARY', cz, 0.42, INK + (235,))
    place_center(canvas, ann, W / 2, u(HEAD_Y) + je.height / 2 + u(75 * HEAD_K))
    d = ImageDraw.Draw(canvas); y = u(HEAD_Y) + je.height / 2 + u(75 * HEAD_K); g = u(40 * HEAD_K); ln = u(120 * HEAD_K)
    d.line([(W / 2 - ann.width / 2 - g - ln, y), (W / 2 - ann.width / 2 - g, y)], fill=INK + (200,), width=u(2))
    d.line([(W / 2 + ann.width / 2 + g, y), (W / 2 + ann.width / 2 + g + ln, y)], fill=INK + (200,), width=u(2))

if PART != 'hf':
    # ---------- temple prints (measured) ----------
    def temple_line(x0, x1, y0, y1, deg=1):
        """per column: longest dark (acetate) run -> top/bottom edges; fit straight lines"""
        xs, tops, bots = [], [], []
        for x in range(x0, x1, 10):
            col = L[y0:y1, x] < 45; lab, n = nd.label(col)
            if n == 0: continue
            k = np.argmax(nd.sum(col, lab, range(1, n + 1))) + 1; r = np.where(lab == k)[0]
            xs.append(x); tops.append(r[0] + y0); bots.append(r[-1] + y0)
        xs, tops, bots = map(np.array, (xs, tops, bots))
        pt, pb = np.polyfit(xs, tops, deg), np.polyfit(xs, bots, deg)
        return pt, pb

    LEAN = -0.045      # measured: the temple's end joint (= the face's vertical) leans ~2.6 deg, x per y

    def temple_print(lay, x_center, pt, pb, v0=0.30, v1=0.70, SS=3, x_left=None, dry=False):
        """Perspective print: map the flat text onto the temple face as seen by the camera.
        The face is the quad between the fitted top/bottom edge lines (which converge with distance);
        the text's verticals follow the face's own vertical (the measured end-joint lean), its baseline
        follows the edges, and a homography gives the foreshortening along the temple."""
        import cv2
        band_t = lambda x: np.polyval(pt, x) * (1 - v0) + np.polyval(pb, x) * v0
        band_b = lambda x: np.polyval(pt, x) * (1 - v1) + np.polyval(pb, x) * v1
        def side(x):                              # one vertical side of the text quad starting at top x
            yt = band_t(x); xb = x
            for _ in range(3): yb = band_b(xb); xb = x + LEAN * (yb - yt)
            return (x, yt), (xb, yb)
        asp = lay.width / lay.height; slope = (pt[-2] + pb[-2]) / 2 if len(pt) == 2 else np.polyval(np.polyder(pt), x_center or 900)
        hw = 50.0                                 # solve half-width so the text keeps its proportions
        for _ in range(30):
            if x_left is not None: x_center = x_left + hw   # anchored at the near (hinge) end
            hl = (band_b(x_center - hw) - band_t(x_center - hw)); hr = (band_b(x_center + hw) - band_t(x_center + hw))
            hw = asp * (hl + hr) / 2 / 2 / np.sqrt(1 + slope ** 2)
        (tl, bl), (tr, br) = side(x_center - hw), side(x_center + hw)
        if dry: return tr[0]
        quad = np.float32([tl, tr, br, bl])
        x0, y0 = np.floor(quad.min(0)).astype(int) - 4; x1, y1 = np.ceil(quad.max(0)).astype(int) + 4
        src = np.float32([[0, 0], [lay.width, 0], [lay.width, lay.height], [0, lay.height]])
        M = cv2.getPerspectiveTransform(src, ((quad - [x0, y0]) * SS).astype(np.float32))
        big = cv2.warpPerspective(np.asarray(lay), M, ((x1 - x0) * SS, (y1 - y0) * SS), flags=cv2.INTER_CUBIC,
                                  borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        r = Image.fromarray(big, 'RGBA').resize((x1 - x0, y1 - y0), Image.LANCZOS)
        # containment: every printed pixel on the dark temple face, 8 px inside its edges
        face = np.zeros((H, W), bool)
        for x in range(W):
            t, b = np.polyval(pt, x), np.polyval(pb, x)
            face[max(0, int(t + u(8))):max(0, int(b - u(8))), x] = True
        m = np.zeros((H, W), bool); m[y0:y1, x0:x1] = np.asarray(r)[..., 3] > 20
        outside = (m & ~face).sum() / max(m.sum(), 1)
        canvas.alpha_composite(r, (int(x0), int(y0)))
        hl, hr = bl[1] - tl[1], br[1] - tr[1]
        return dict(x=(round(tl[0]), round(tr[0])), cap_h=(round(hl, 1), round(hr, 1)), outside=round(outside, 4))

    # top temple (outer face): JE GOLDEN wordmark after the crystals
    pt, pb = temple_line(u(1150), u(1560), u(450), u(1100))
    face_h = np.polyval(pb, 1360) - np.polyval(pt, 1360)
    wm = text_layer('JE GOLDEN', ImageFont.truetype(PRIDA, 300), 0.04, (238, 234, 228, 240))
    print('top temple', temple_print(wm, u(1395), pt, pb, 0.33, 0.67), 'face h', round(face_h))

    def face_line(x0, x1, y0, y1, deg=2):
        """front face only: from just below the glossy top bevel (darkest band) down to the temple's bottom edge"""
        Lm = nd.median_filter(L, max(5, u(5))); xs, tops, bots = [], [], []
        for x in range(x0, x1, 10):
            col = Lm[y0:y1, x]; dark = col < 70; lab, n = nd.label(dark)
            if n == 0: continue
            k = np.argmax(nd.sum(dark, lab, range(1, n + 1))) + 1; r = np.where(lab == k)[0]
            bev = np.where(col[r[0]:r[-1] + 1] < 22)[0]
            if len(bev) == 0: continue
            xs.append(x); tops.append(r[0] + bev.max() + y0 + u(3)); bots.append(r[-1] + y0)
        return np.polyfit(xs, tops, deg), np.polyfit(xs, bots, deg)

    # bottom temple (inner face): event details  DATE | VENUE (full address, FOG Originals' site) | TIME
    pt2, pb2 = face_line(u(400), u(1700), u(900), u(1720))              # the flat front face, measured below the bevel            # flat face runs from the hinge (x~370) to the bend
    fh = np.polyval(pb2, 900) - np.polyval(pt2, 900)
    fd = ImageFont.truetype(INTER.format('Medium'), 118)      # date: the largest line
    fv = ImageFont.truetype(INTER.format('Medium'), 70)
    date = text_layer('SUN. 27 DEC 2026', fd, 0.05)
    # venue on ONE line: name bold, address regular, same size (cap tops aligned)
    fvn = int(os.environ.get('VEN_PT', 100))
    v1 = text_layer('FOG ORIGINALS', ImageFont.truetype(INTER.format('Bold'), fvn), 0.015)
    # the address sits further along the receding temple, so perspective shrinks it: set it slightly larger
    # so it READS the same size as FOG ORIGINALS (ratio = local face heights at the two words, measured below)
    ADDR_K = float(os.environ.get('ADDR_K', 1.05))
    v2 = text_layer('15A ADMIRALTY WAY, LEKKI PHASE 1', ImageFont.truetype(INTER.format('Regular'), int(fvn*ADDR_K)), 0.015)
    time = text_layer('3PM', ImageFont.truetype(INTER.format('SemiBold'), 130), 0.05)
    sp = int(fvn * 0.40)
    stack = Image.new('RGBA', (v1.width + sp + v2.width, max(v1.height, v2.height)), (0, 0, 0, 0))
    stack.alpha_composite(v1, (0, (stack.height - v1.height)//2)); stack.alpha_composite(v2, (v1.width + sp, (stack.height - v2.height)//2))
    bar = Image.new('RGBA', (8, 400), (255, 255, 255, 200))
    def tint(l): return Image.fromarray((np.asarray(l).astype(float) * [0.94, 0.93, 0.91, 0.95]).astype(np.uint8), 'RGBA')
    date, stack, time, bar = map(tint, (date, stack, time, bar))
    # Each item gets its OWN perspective warp on its own stretch of the face (the face curves and narrows,
    # so one warp for the whole line bends the near end). Sizes/offsets are fractions of the local face height.
    C = 0.5                                                   # common centre line of the front face
    VH = float(os.environ.get('VEN_H', 0.26))
    ITEMS = [(date, 0.25, 0.0), ('bar', 0.60, 0.0), (stack, VH*stack.height/v1.height, 0.0), ('bar', 0.60, 0.0), (time, 0.30, 0.0)]
    BOTTOM = os.environ.get('BOTTOM', 'details')          # details | motion (ONE YEAR IN MOTION. on the temple)
    if BOTTOM == 'motion':
        mo = tint(text_layer('ONE YEAR IN MOTION.', ImageFont.truetype(INTER.format('SemiBold'), 130), 0.45))
        ITEMS = [(mo, float(os.environ.get('MO_H', 0.30)), 0.0)]
    if BOTTOM == 'none': ITEMS = []
    #          layer, height fraction, vertical offset (negative = up: venue sits a little higher, off the bottom edge)
    X_LEFT, X_RIGHT = u(int(os.environ.get('X_LEFT', 435))), u(int(os.environ.get('X_RIGHT', 1665)))
    SC = 1.0
    def lay_out(gap_frac, draw):
        x = X_LEFT
        for it, hf, off in ITEMS:
            if it is stack: hf = hf*SC          # only the long venue line gives way
            l = bar if it == 'bar' else it
            v0, v1_ = C + off - hf / 2, C + off + hf / 2
            if draw:
                r = temple_print(l, None, pt2, pb2, v0, v1_, x_left=x); x_end = r['x'][1]
                if it != 'bar': print('  item', r)
            else:
                x_end = temple_print(l, None, pt2, pb2, v0, v1_, x_left=x, dry=True)
            fh_here = np.polyval(pb2, x_end) - np.polyval(pt2, x_end)
            x = x_end + gap_frac * fh_here
        return x_end
    if BOTTOM == 'motion':                                    # one line, centred along the face
        xe = lay_out(0, False); X_LEFT = int(X_LEFT + (X_RIGHT - xe) / 2)
        lay_out(0, True)
    MIN_GAP = 0.22                                            # gap at least ~20% of the face height
    slo, shi = 0.3, 1.0
    if BOTTOM != 'details': pass
    elif lay_out(MIN_GAP, False) > X_RIGHT:                     # too long: shrink all text equally until it fits
        for _ in range(25):
            SC = (slo + shi)/2
            slo, shi = (SC, shi) if lay_out(MIN_GAP, False) <= X_RIGHT else (slo, SC)
        SC = slo
    print('text scale', round(SC, 3))
    lo, hi = 0.02, 1.5
    if BOTTOM != 'details': ITEMS = []
    for _ in range(25 if ITEMS else 0):                       # equal (face-relative) gaps, line ends before the bend
        g = (lo + hi) / 2
        lo, hi = (g, hi) if lay_out(g, False) < X_RIGHT else (lo, g)
    if ITEMS: print('gap frac', round(lo, 3)); lay_out(lo, True)

if PART != 'temples':
    # ---------- footer ----------
    fl = ImageFont.truetype(INTER.format('SemiBold'), u(40))
    oy = text_layer('ONE YEAR IN MOTION.', fl, 0.5, INK + (240,))
    # bottom-left is filled by the lower frame: centre the footer block on the clear backdrop to its right
    FX = W - u(110) - oy.width / 2
    if os.environ.get('OY_UNDER'):                        # story: ONE YEAR IN MOTION. centred under the header
        place_center(canvas, oy, W / 2, y + u(float(os.environ.get('OY_GAP', 150))))
    else:
        place_center(canvas, oy, FX, u(FOOT_Y))
    fs = ImageFont.truetype(INTER.format('Regular'), u(26))
    place_center(canvas, text_layer('MUSIC  •  FASHION  •  FOOD  •  DRINKS', fs, 0.32, INK + (215,)), FX, u(FOOT_Y + 135))
    place_center(canvas, text_layer('EVERYONE IS WELCOME!', fs, 0.32, INK + (215,)), FX, u(FOOT_Y + 185))
canvas.convert('RGB').save(sys.argv[2])
if PART != 'temples': print('ONE YEAR width', oy.width)
