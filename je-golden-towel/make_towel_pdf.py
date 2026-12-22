"""Print / embroidery-ready PDF for the JE GOLDEN 1st anniversary towel.
Main mark: JE GOLDEN wordmark (Prida65) + 1ST ANNIVERSARY (Cinzel) with side bars and a four-point star,
laid out like towel-reference.jpg. Side tag: the JG monogram (traced from jg-monogram-source.jpg).
All type is converted to outlines; one colour (black) for the embroidery, black on silver-grey for the tag.
Writes JE-GOLDEN-towel-embroidery.pdf and JE-GOLDEN-towel-embroidery-artwork.svg."""
import os, math
import numpy as np
from PIL import Image, ImageFilter
import potrace
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import CMYKColor, CMYKColorSep
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLTTF

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
pdfmetrics.registerFont(RLTTF('Lab', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(RLTTF('LabB', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
PRIDA = f'{ROOT}/je-golden-door/font/Prida65.otf'
CINZEL = f'{ROOT}/je-golden-door/font/Cinzel.ttf'
CINZEL_W = 900          # Cinzel Black (heaviest): very bold for the embroidered monogram

INK = CMYKColorSep(0, 0, 0, 1, spotName='THREAD BLACK')
TAGC = CMYKColorSep(0, 0, 0, 0.22, spotName='TAG SILVER GREY')
GUIDE = CMYKColor(0, 0.8, 0.9, 0)
GREY = CMYKColor(0, 0, 0, 0.55)

# ---------------- sizes (mm) ----------------
ART_W = 200.0           # overall width of the main mark, bar end to bar end (bath / hand towel end panel)
MIN_LINE = 1.2          # embroidery: narrowest satin column
TAG_W, TAG_H = 25.0, 25.0   # woven tag, folded face
TAG_FOLD = 5.0          # sewing allowance each end of the unfolded loop

# ---------------- type to outlines ----------------
class Pen(BasePen):
    """collects subpaths as lists of ('M'|'L'|'C', pts) in mm"""
    def __init__(self, gs, out, x0, y0, s):
        super().__init__(gs); self.o, self.x0, self.y0, self.s = out, x0, y0, s
    def T(self, p): return (self.x0 + p[0] * self.s, self.y0 + p[1] * self.s)
    def _moveTo(self, p): self.o.append(('M', [self.T(p)]))
    def _lineTo(self, p): self.o.append(('L', [self.T(p)]))
    def _curveToOne(self, a, b, c): self.o.append(('C', [self.T(a), self.T(b), self.T(c)]))
    def _closePath(self): self.o.append(('Z', []))

_f = {}
def font(path, w=None):
    k = (path, w)
    if k not in _f:
        f = TTFont(path)
        if 'fvar' in f: f = instancer.instantiateVariableFont(f, {'wght': w or 400})
        _f[k] = f
    return _f[k]

def layout(path, parts, w=None):
    """parts: [(text, scale, rise_frac_of_cap, track_em)]; returns items and ink bbox in font units"""
    f = font(path, w); cmap = f.getBestCmap(); gs = f.getGlyphSet(); upm = f['head'].unitsPerEm
    cap = f['OS/2'].sCapHeight
    x, items = 0.0, []
    for text, sc, rise, track in parts:
        for ch in text:
            if ch == ' ':
                x += f['hmtx'][cmap[32]][0] * sc + track * upm; continue
            g = cmap[ord(ch)]; items.append((g, x, rise * cap, sc)); x += f['hmtx'][g][0] * sc + track * upm
    b = [1e9, 1e9, -1e9, -1e9]
    for g, ox, oy, sc in items:
        bp = BoundsPen(gs); gs[g].draw(bp)
        if bp.bounds:
            a, c_, d, e = bp.bounds
            b = [min(b[0], ox + a * sc), min(b[1], oy + c_ * sc), max(b[2], ox + d * sc), max(b[3], oy + e * sc)]
    return gs, items, b

def text_paths(path, parts, cx, cy, ink_w, w=None):
    """outline paths for the text with its ink box centred at (cx, cy) mm, ink width ink_w mm"""
    gs, items, (x0, y0, x1, y1) = layout(path, parts, w)
    s = ink_w / (x1 - x0); ox, oy = cx - (x0 + x1) / 2 * s, cy - (y0 + y1) / 2 * s
    out = []
    for g, gx, gy, sc in items:
        gs[g].draw(Pen(gs, out, ox + gx * s, oy + gy * s, s * sc))
    return out, (x1 - x0) * s, (y1 - y0) * s, s

# ---------------- shapes ----------------
def rect(x, y, w, h):
    return [('M', [(x, y)]), ('L', [(x + w, y)]), ('L', [(x + w, y + h)]), ('L', [(x, y + h)]), ('Z', [])]

def star(cx, cy, h, w_ratio=0.78, k=0.16):
    """four-point star with concave sides (like the reference): h = tip-to-tip height.
    Each side is a curve whose control points sit close to the centre, which pinches the waist."""
    ry, rx = h / 2, h / 2 * w_ratio
    tips = [(cx, cy + ry), (cx + rx, cy), (cx, cy - ry), (cx - rx, cy)]
    out = [('M', [tips[0]])]
    for i in range(4):
        a, b = tips[i], tips[(i + 1) % 4]
        c1 = (cx + (a[0] - cx) * k + (b[0] - cx) * k * 0.6, cy + (a[1] - cy) * k + (b[1] - cy) * k * 0.6)
        c2 = (cx + (b[0] - cx) * k + (a[0] - cx) * k * 0.6, cy + (b[1] - cy) * k + (a[1] - cy) * k * 0.6)
        out.append(('C', [c1, c2, b]))
    out.append(('Z', []))
    return out

# ---------------- JG monogram: trace the supplied mark ----------------
def jg_paths():
    im = Image.open(os.path.join(HERE, 'jg-monogram-source.jpg')).convert('L')
    a = np.asarray(im)[:950]                         # drop the grey/black bar of the screenshot at the bottom
    big = Image.fromarray(a).resize((a.shape[1] * 4, a.shape[0] * 4), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3))
    bw = np.asarray(big) < 128
    ys, xs = np.where(bw)
    bw = bw[ys.min() - 4:ys.max() + 5, xs.min() - 4:xs.max() + 5]
    curves = potrace.Bitmap(~bw).trace(   # potracer: False = ink
        turdsize=200, alphamax=1.0, opticurve=True, opttolerance=0.2)
    H_, W_ = bw.shape
    subs = []
    for c in curves:
        P = lambda q: (float(q.x), float(q.y))
        sp = [('M', [P(c.start_point)])]
        for seg in c.segments:
            if seg.is_corner: sp += [('L', [P(seg.c)]), ('L', [P(seg.end_point)])]
            else: sp.append(('C', [P(seg.c1), P(seg.c2), P(seg.end_point)]))
        sp.append(('Z', []))
        subs += sp
    return subs, W_, H_

def place(subs, W_, H_, cx, cy, h):
    """fit traced px paths (y down) to height h mm centred at (cx, cy)"""
    s = h / H_
    T = lambda p: (cx + (p[0] - W_ / 2) * s, cy - (p[1] - H_ / 2) * s)
    return [(op, [T(p) for p in pts]) for op, pts in subs], W_ * s

# ---------------- build the main mark (centred on 0,0, mm, y up) ----------------
def main_mark(art_w=ART_W):
    # proportions measured from towel-reference.jpg: bars span 1.44 x wordmark width,
    # 1ST ANNIVERSARY = 0.86 x wordmark width, star 0.075 x wordmark width
    WM = art_w / 1.44
    wm, ww, wh, _ = text_paths(PRIDA, [('JE GOLDEN', 1, 0, 0.06)], 0, 0, WM)
    gap1 = 0.075 * WM
    an_parts = [('1', 1, 0, 0.10), ('ST', 0.58, 0.42, 0.10), (' ', 1, 0, 0.30), ('ANNIVERSARY', 1, 0, 0.30)]
    an_w = 0.86 * WM
    _, _, (ax0, ay0, ax1, ay1) = layout(CINZEL, an_parts, CINZEL_W)
    an_h = (ay1 - ay0) * an_w / (ax1 - ax0)
    acy = -wh / 2 - gap1 - an_h / 2
    an, aw, ah, an_s = text_paths(CINZEL, an_parts, 0, acy, an_w, CINZEL_W)
    cap_mm = font(CINZEL, CINZEL_W)['OS/2'].sCapHeight * an_s
    base_y = acy - an_h / 2                         # baseline of the line (ink bottom)
    bar_y = base_y + cap_mm / 2                    # bars sit on the middle of the capitals
    gap_b = 0.035 * WM
    bar_len = art_w / 2 - (aw / 2 + gap_b)
    bars = rect(aw / 2 + gap_b, bar_y - MIN_LINE / 2, bar_len, MIN_LINE) + rect(-art_w / 2, bar_y - MIN_LINE / 2, bar_len, MIN_LINE)
    st_h = 0.075 * WM
    sy = base_y - 0.06 * WM - st_h / 2
    stp = star(0, sy, st_h)
    top, bot = wh / 2, sy - st_h / 2
    dims = dict(wordmark_w=ww, wordmark_h=wh, ann_w=aw, ann_cap=cap_mm, star=st_h, bar=bar_len, total_h=top - bot)
    # recentre vertically
    dy = -(top + bot) / 2
    sh = lambda P: [(op, [(x, y + dy) for x, y in pts]) for op, pts in P]
    dims['live'] = dict(dy=dy, acy=acy, WM=WM, an_w=an_w, an_parts=an_parts, shapes=sh(bars) + sh(stp))   # for the live-text PDF
    return sh(wm) + sh(an) + sh(bars) + sh(stp), dims

def cutout(subs):
    """move paths so their bounds start at (0, 0); return paths, width, height (mm)"""
    xs = [x for _, pts in subs for x, _ in pts]; ys = [y for _, pts in subs for _, y in pts]
    x0, y0 = min(xs), min(ys)
    return [(op, [(x - x0, y - y0) for x, y in pts]) for op, pts in subs], max(xs) - x0, max(ys) - y0

def draw(c, subs, X, Y, color, overprint=True, evenodd=False):
    p = c.beginPath()
    for op, pts in subs:
        pts = [((X + x) * mm, (Y + y) * mm) for x, y in pts]
        if op == 'M': p.moveTo(*pts[0])
        elif op == 'L': p.lineTo(*pts[0])
        elif op == 'C': p.curveTo(*pts[0], *pts[1], *pts[2])
        else: p.close()
    c.saveState(); c.setFillOverprint(overprint); c.setFillColor(color); c.drawPath(p, stroke=0, fill=1, fillMode=0 if evenodd else 1); c.restoreState()

def svg_d(subs, X, Y, H):
    out = []
    for op, pts in subs:
        pts = [f'{X + x:.3f} {H - (Y + y):.3f}' for x, y in pts]
        out.append(op + ' ' + ' '.join(pts) if op != 'Z' else 'Z')
    return ' '.join(out)

def lab(c, x, y, t, s=8, b=False, col=GREY, a='l'):
    c.setFillColor(col); c.setFont('LabB' if b else 'Lab', s)
    {'l': c.drawString, 'c': c.drawCentredString, 'r': c.drawRightString}[a](x * mm, y * mm, t)

def dim_h(c, x0, x1, y, t):
    c.setStrokeColor(GUIDE); c.setLineWidth(0.25)
    c.line(x0 * mm, y * mm, x1 * mm, y * mm)
    for x in (x0, x1): c.line(x * mm, (y - 1.5) * mm, x * mm, (y + 1.5) * mm)
    lab(c, (x0 + x1) / 2, y + 1.6, t, 7.5, True, GUIDE, 'c')

def dim_v(c, x, y0, y1, t, side=1):
    c.setStrokeColor(GUIDE); c.setLineWidth(0.25)
    c.line(x * mm, y0 * mm, x * mm, y1 * mm)
    for y in (y0, y1): c.line((x - 1.5) * mm, y * mm, (x + 1.5) * mm, y * mm)
    lab(c, x + 2 * side, (y0 + y1) / 2 - 1, t, 7.5, True, GUIDE, 'l' if side > 0 else 'r')

def centre_marks(c, cx, cy, w, h):
    c.setStrokeColor(GUIDE); c.setLineWidth(0.25)
    for x in (cx - w / 2 - 6, cx + w / 2 + 6):
        c.line((x - 3) * mm, cy * mm, (x + 3) * mm, cy * mm)
    for y in (cy - h / 2 - 6, cy + h / 2 + 6):
        c.line(cx * mm, (y - 3) * mm, cx * mm, (y + 3) * mm)

PW, PH = 297.0, 210.0            # A4 landscape

def header(c, title, sub):
    lab(c, 12, PH - 14, title, 13, True, CMYKColor(0, 0, 0, 0.9))
    lab(c, 12, PH - 20, sub, 8)
    lab(c, PW - 12, 8, 'JE GOLDEN · 1st Anniversary towel · 27.12.2026', 7, False, GREY, 'r')

if __name__ == '__main__':
    # print files: artwork only, page = the artwork itself (no notes, marks or labels)
    mark, D = main_mark()
    jg, jw0, jh0 = jg_paths()
    jg_face, _ = place(jg, jw0, jh0, 0, 0, 14.0)
    jg_face, JW, JH = cutout(jg_face)
    AW, AH = ART_W, D['total_h']
    c = canvas.Canvas(os.path.join(HERE, 'JE-GOLDEN-towel-embroidery.pdf'), pagesize=(AW * mm, AH * mm), initialFontName='Lab')
    c.setTitle('JE GOLDEN 1st Anniversary towel - embroidery')
    draw(c, mark, AW / 2, AH / 2, INK)
    c.showPage()
    c.setPageSize((JW * mm, JH * mm))                  # JG cut out: just the mark, no label background
    draw(c, jg_face, 0, 0, INK, evenodd=True)
    c.showPage(); c.save()

    open(os.path.join(HERE, 'JE-GOLDEN-towel-embroidery-artwork.svg'), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{AW:.2f}mm" height="{AH:.2f}mm" viewBox="0 0 {AW:.3f} {AH:.3f}">\n'
        f'<path fill="#000000" d="{svg_d(mark, AW / 2, AH / 2, AH)}"/>\n</svg>\n')
    open(os.path.join(HERE, 'JE-GOLDEN-towel-JG-tag.svg'), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{JW:.2f}mm" height="{JH:.2f}mm" viewBox="0 0 {JW:.3f} {JH:.3f}">\n'
        f'<path fill="#000000" fill-rule="evenodd" d="{svg_d(jg_face, 0, 0, JH)}"/>\n</svg>\n')
    print(f'{AW:.1f} x {AH:.1f} mm')
