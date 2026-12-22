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
    mark, D = main_mark()
    jg, jw0, jh0 = jg_paths()
    out_pdf = os.path.join(HERE, 'JE-GOLDEN-towel-embroidery.pdf')
    c = canvas.Canvas(out_pdf, pagesize=(PW * mm, PH * mm), initialFontName='Lab')
    c.setTitle('JE GOLDEN 1st Anniversary towel - embroidery artwork'); c.setAuthor('JE GOLDEN')

    # ---- page 1: main mark at actual size ----
    header(c, 'TOWEL EMBROIDERY — MAIN MARK (ACTUAL SIZE 100%)',
           f'{ART_W:.0f} × {D["total_h"]:.0f} mm · 1 colour: black thread · all text converted to outlines · do not scale below 140 mm wide')
    cx, cy = PW / 2, PH / 2 + 4
    draw(c, mark, cx, cy, INK)
    centre_marks(c, cx, cy, ART_W, D['total_h'])
    dim_h(c, cx - ART_W / 2, cx + ART_W / 2, cy - D['total_h'] / 2 - 14, f'{ART_W:.0f} mm overall (bar end to bar end)')
    dim_v(c, cx + ART_W / 2 + 14, cy - D['total_h'] / 2, cy + D['total_h'] / 2, f'{D["total_h"]:.0f} mm')
    c.showPage()

    # ---- page 2: placement on the towel ----
    header(c, 'PLACEMENT', 'centred left–right on the end panel, above the woven border · tag sewn into the side hem')
    s = 0.18                                     # towel drawn at 18 % (bath towel 700 × 1400 mm; end panel shown)
    TW, TH = 700, 700                            # show the bottom half of the towel
    tx, ty = (PW - TW * s) / 2, 30
    c.setStrokeColor(GREY); c.setLineWidth(0.6); c.setFillColor(CMYKColor(0, 0, 0, 0.03))
    c.rect(tx * mm, ty * mm, TW * s * mm, TH * s * mm, stroke=1, fill=1)
    border_h = 60                                # woven dobby border
    c.setFillColor(CMYKColor(0, 0, 0, 0.08)); c.rect(tx * mm, (ty + 25 * s) * mm, TW * s * mm, border_h * s * mm, stroke=0, fill=1)
    lab(c, tx + TW * s + 3, ty + (25 + border_h / 2) * s - 1, 'woven border', 7)
    above = 60                                   # gap from border top to bottom of the mark
    mcy = ty + (25 + border_h + above + D['total_h'] / 2) * s
    small = [(op, [(x * s, y * s) for x, y in pts]) for op, pts in mark]
    draw(c, small, PW / 2, mcy, INK)
    dim_v(c, tx - 4, ty + (25 + border_h) * s, mcy - D['total_h'] / 2 * s, f'{above} mm', -1)
    lab(c, PW / 2, ty + TH * s + 3, f'bath towel 700 mm wide · mark {ART_W:.0f} mm wide, centred', 7.5, False, GREY, 'c')
    # tag on the side hem
    tgx, tgy = tx + TW * s, ty + (25 + border_h + 40) * s
    c.setFillColor(TAGC); c.rect((tgx - TAG_W * s * 0.5) * mm, tgy * mm, TAG_W * s * mm, TAG_H * s * mm, stroke=0, fill=1)
    lab(c, tgx + 4, tgy, 'JG tag in the side hem', 7)
    lab(c, 12, 22, 'Hand towel (500 × 1000 mm): scale the mark to 160 mm wide, 45 mm above the border. Face towel: 140 mm minimum.', 7.5)
    c.showPage()

    # ---- page 3: JG tag ----
    header(c, 'JG TAG — ACTUAL SIZE', f'woven label {TAG_W:.0f} × {TAG_H:.0f} mm face · loop label folded in half · black on silver-grey')
    # flat (unfolded) strip and the folded face
    L = TAG_H * 2 + TAG_FOLD * 2
    fx, fy = 70, PH / 2 - L / 2
    c.setFillColor(TAGC); c.rect(fx * mm, fy * mm, TAG_W * mm, L * mm, stroke=0, fill=1)
    jg_face, jgw = place(jg, jw0, jh0, 0, 0, 14.0)
    draw(c, jg_face, fx + TAG_W / 2, fy + TAG_FOLD + TAG_H * 1.5, INK, evenodd=True)
    c.setStrokeColor(GUIDE); c.setLineWidth(0.3); c.setDash(2, 1.5)
    for y in (fy + TAG_FOLD, fy + TAG_FOLD + TAG_H, fy + L - TAG_FOLD):
        c.line((fx - 4) * mm, y * mm, (fx + TAG_W + 4) * mm, y * mm)
    c.setDash()
    lab(c, fx + TAG_W + 6, fy + TAG_FOLD + TAG_H - 1, 'fold line', 7, False, GUIDE)
    lab(c, fx + TAG_W + 6, fy + TAG_FOLD / 2 - 1, f'{TAG_FOLD:.0f} mm sewn into the hem', 7, False, GUIDE)
    lab(c, fx + TAG_W + 6, fy + L - TAG_FOLD / 2 - 1, f'{TAG_FOLD:.0f} mm sewn into the hem', 7, False, GUIDE)
    dim_v(c, fx - 8, fy, fy + L, f'{L:.0f} mm', -1)
    dim_h(c, fx, fx + TAG_W, fy - 6, f'{TAG_W:.0f} mm')
    lab(c, fx + TAG_W / 2, fy + L + 6, 'UNFOLDED', 8, True, GREY, 'c')
    # folded face, plus a 3x view for checking
    gx, gy = 170, PH / 2 - TAG_H / 2
    c.setFillColor(TAGC); c.rect(gx * mm, gy * mm, TAG_W * mm, TAG_H * mm, stroke=0, fill=1)
    draw(c, jg_face, gx + TAG_W / 2, gy + TAG_H / 2, INK, evenodd=True)
    lab(c, gx + TAG_W / 2, gy + TAG_H + 6, 'FOLDED FACE 100%', 8, True, GREY, 'c')
    dim_v(c, gx + TAG_W + 4, gy + TAG_H / 2 - 7, gy + TAG_H / 2 + 7, 'JG 14 mm high')
    c.showPage()

    # ---- page 4: spec ----
    header(c, 'PRODUCTION NOTES', 'for the embroidery digitiser and the label maker')
    rows = [
        ('Main mark', f'{ART_W:.0f} mm wide × {D["total_h"]:.0f} mm high, centred on the towel end panel, {60} mm above the woven border'),
        ('Method', 'embroidery (satin stitch for letters and bars, fill stitch only if a digitiser needs it for the wordmark)'),
        ('Thread', '1 colour: black — polyester embroidery thread (e.g. Madeira Polyneon 1800 or Isacord 0020)'),
        ('Wordmark', f'JE GOLDEN — {D["wordmark_w"]:.0f} × {D["wordmark_h"]:.0f} mm'),
        ('1ST ANNIVERSARY', f'{D["ann_w"]:.0f} mm wide, capitals {D["ann_cap"]:.1f} mm high · Cinzel Black (very bold) for the embroidery'),
        ('Bars / star', f'bars {D["bar"]:.0f} × {MIN_LINE} mm each · four-point star {D["star"]:.0f} mm high'),
        ('Terry towel', 'use water-soluble topping on top so the stitches sit above the loops; tear-away or cut-away backing'),
        ('Minimum size', 'do not reduce the main mark below 140 mm wide (the small line gets too thin to stitch)'),
        ('JG tag', f'woven loop label, {TAG_W:.0f} × {TAG_H:.0f} mm face ({TAG_W:.0f} × {TAG_H * 2 + TAG_FOLD * 2:.0f} mm unfolded), silver-grey ground, black JG 14 mm high'),
        ('Files', 'this PDF (vector, outlines) + JE-GOLDEN-towel-embroidery-artwork.svg for the digitiser'),
    ]
    y = PH - 38
    for k, v in rows:
        lab(c, 14, y, k, 9, True, CMYKColor(0, 0, 0, 0.9)); lab(c, 70, y, v, 9, False, CMYKColor(0, 0, 0, 0.8))
        c.setStrokeColor(CMYKColor(0, 0, 0, 0.12)); c.setLineWidth(0.3); c.line(14 * mm, (y - 3) * mm, (PW - 14) * mm, (y - 3) * mm)
        y -= 11
    c.showPage(); c.save()

    # ---- SVG: main mark and tag artwork, actual size ----
    SVW, SVH = ART_W + 20 + 40, max(D['total_h'], TAG_H) + 20
    d1 = svg_d(mark, 10 + ART_W / 2, SVH / 2, SVH)
    d2 = svg_d(jg_face, 30 + ART_W + TAG_W / 2 - 10, SVH / 2, SVH)
    tx_ = 30 + ART_W - 10
    open(os.path.join(HERE, 'JE-GOLDEN-towel-embroidery-artwork.svg'), 'w').write(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{SVW:.1f}mm" height="{SVH:.1f}mm" viewBox="0 0 {SVW:.1f} {SVH:.1f}">\n'
        f'<!-- JE GOLDEN 1st anniversary towel: main mark {ART_W:.0f} mm wide (black thread) + JG tag {TAG_W:.0f} x {TAG_H:.0f} mm -->\n'
        f'<g id="main-mark"><path fill="#000000" fill-rule="nonzero" d="{d1}"/></g>\n'
        f'<g id="jg-tag"><rect x="{tx_:.2f}" y="{(SVH - TAG_H) / 2:.2f}" width="{TAG_W}" height="{TAG_H}" fill="#C8C9CB"/>'
        f'<path fill="#000000" fill-rule="evenodd" d="{d2}"/></g>\n</svg>\n')
    print({k: round(v, 1) for k, v in D.items() if k != 'live'})
