"""Print-ready PDF artwork for the JE GOLDEN shopping bags (silver lockup bag, black wordmark bag).
usage: python3 make_print_pdf.py silver|silver-ink|black out.pdf
  silver     = printed on metallised silver stock: only the black prints, the silver is the material
  silver-ink = silver printed as PANTONE 877 C metallic ink flood
Flat bag template, default 400 x 300 x 120 mm (W x H x gusset), 40 mm turn-top, 80 mm bottom, 20 mm glue flap, 3 mm bleed.
SIZE=A3 / SIZE=A4: front panel = A3 / A4 landscape (420 x 297 x 120, 297 x 210 x 90); the artwork scales with the panel.
All text is converted to vector outlines (no fonts needed at the printer).
Silver files open with a visual-reference page (the glossy silver render, do not print), then:
artwork + dieline (spot colour 'Dieline', overprint, do not print) | artwork as printed | specification sheet."""
import sys
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.varLib import instancer
from reportlab.pdfgen import canvas as rl
from reportlab.lib.units import mm
from reportlab.lib.colors import CMYKColor, CMYKColorSep
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLTTF
pdfmetrics.registerFont(RLTTF('Lab', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))       # embedded label font
pdfmetrics.registerFont(RLTTF('LabB', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))

STYLE, OUT = sys.argv[1], sys.argv[2]
HERE = '/home/user/website'
PRIDA = f'{HERE}/je-golden-door/font/Prida65.otf'
CINZEL = '/root/.fonts/Cinzel.ttf'
INTER_SB = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'

# ---------- bag template (mm) ----------
import os
SIZE = os.environ.get('SIZE', '')
#            W      H      G     TOP   GLUE  hole drop
SIZES = {'': (400.0, 300.0, 120.0, 40.0, 20.0, 25.0),
         'A3': (420.0, 297.0, 120.0, 40.0, 20.0, 25.0),
         'A4': (297.0, 210.0, 90.0, 30.0, 15.0, 20.0)}
W, H, G, TOP, GLUE, HOLE_DY = SIZES[SIZE]
BOT = G / 2 + 20                                               # bottom: half the gusset + 20 mm overlap
BLEED, SLUG = 3.0, 22.0
SW, SH = GLUE + 2 * W + 2 * G, BOT + H + TOP                  # flat sheet (trim) 1060 x 420
PANELS = [('GLUE', 0, GLUE), ('FRONT', GLUE, GLUE + W), ('GUSSET', GLUE + W, GLUE + W + G),
          ('BACK', GLUE + W + G, GLUE + 2 * W + G), ('GUSSET', GLUE + 2 * W + G, SW)]
YB, YT = BOT, BOT + H                                          # bottom / top fold lines
HOLE_DX, HOLE_D = 0.1625 * W, 5.0                              # rope holes: +-16% of width from centre, dia 5

# colours
DIE = CMYKColorSep(0, 1, 0, 0, spotName='Dieline')
REG = CMYKColor(1, 1, 1, 1)
SILVER = STYLE.startswith('silver')
STOCK = STYLE == 'silver'
if STOCK:
    # the silver is the material: shown as a non-printing indicator spot, never printed
    BG = CMYKColorSep(0, 0, 0, 0.30, spotName='SILVER STOCK - material, do not print')
    INK = CMYKColor(0, 0, 0, 1)
    BG_NAME = 'Metallised glossy silver board (or white board + gloss silver metallised film) - no background ink'
    INK_NAME = '100% K black only (1 colour)'
elif SILVER:
    BG = CMYKColorSep(0, 0, 0, 0.35, spotName='PANTONE 877 C')   # metallic silver ink
    INK = CMYKColor(0, 0, 0, 1)                                    # 100K
    BG_NAME, INK_NAME = 'PANTONE 877 C metallic silver ink (flood) on white board', '100% K black'
else:
    BG = CMYKColor(0.60, 0.40, 0.40, 1.0)                          # rich black
    INK = CMYKColor(0, 0, 0, 0)                                    # knockout: paper white
    BG_NAME, INK_NAME = 'Rich black C60 M40 Y40 K100 (flood)', 'White = knockout (unprinted white stock) or white foil'

# ---------- outlined text ----------
class RLPen(BasePen):
    def __init__(self, gs, path, x0, y0, s):
        super().__init__(gs); self.p, self.x0, self.y0, self.s = path, x0, y0, s
    def T(self, pt): return (self.x0 + pt[0] * self.s) * mm, (self.y0 + pt[1] * self.s) * mm
    def _moveTo(self, pt): self.p.moveTo(*self.T(pt))
    def _lineTo(self, pt): self.p.lineTo(*self.T(pt))
    def _curveToOne(self, a, b, c): self.p.curveTo(*self.T(a), *self.T(b), *self.T(c))
    def _closePath(self): self.p.close()

_fonts = {}
def font(path):
    if path not in _fonts:
        f = TTFont(path)
        if 'fvar' in f: f = instancer.instantiateVariableFont(f, {'wght': 400})
        _fonts[path] = f
    return _fonts[path]

def run(path, text, track):
    """glyph names and x offsets (font units), per-char tracking like the raster layout; ink bounds"""
    f = font(path); upm = f['head'].unitsPerEm; cmap = f.getBestCmap(); gs = f.getGlyphSet()
    x, items = 0.0, []
    for ch in text:
        g = cmap[ord(ch)]; items.append((g, x)); x += f['hmtx'][g][0] + track * upm
    xmin = ymin = 1e9; xmax = ymax = -1e9
    for g, ox in items:
        bp = BoundsPen(gs); gs[g].draw(bp)
        if bp.bounds:
            a, b, c, d = bp.bounds
            xmin, ymin, xmax, ymax = min(xmin, a + ox), min(ymin, b), max(xmax, c + ox), max(ymax, d)
    return f, gs, upm, items, (xmin, ymin, xmax, ymax)

def draw_text(c, path, text, track, cx, cy, size=None, ink_w=None, fill=INK):
    """centre the INK box of the text at (cx, cy) mm; size = em in mm, or ink_w = ink width in mm"""
    f, gs, upm, items, (x0, y0, x1, y1) = run(path, text, track)
    s = (ink_w / (x1 - x0)) if ink_w else size / upm
    ox, oy = cx - (x0 + x1) / 2 * s, cy - (y0 + y1) / 2 * s
    p = c.beginPath()
    for g, gx in items:
        gs[g].draw(RLPen(gs, p, ox + gx * s, oy, s))
    c.setFillColor(fill); c.drawPath(p, stroke=0, fill=1, fillMode=0)
    return (x1 - x0) * s, (y1 - y0) * s

# ---------- artwork on one panel (same layout as the mockup renders: 2400x1800 canvas = 400x300 mm) ----------
def panel_art(c, px):
    u = lambda f: px + f * W                  # face fraction -> sheet mm
    v = lambda f: YT - f * H
    if SILVER:
        # rope rests on the wordmark tops: wordmark ink box v 0.384..0.456 on the face (as rendered)
        jw, jh = draw_text(c, PRIDA, 'JE GOLDEN', 0.06, u(0.5), v(0.420), ink_w=0.56 * W)
        ay = 0.420 * H + jh / 2 + 0.045 * W                       # mm below the top fold
        aw, _ = draw_text(c, CINZEL, '1ST  ANNIVERSARY', 0.42, u(0.5), YT - ay, size=0.026 * W)
        gp, ln, lw = 0.027 * W, 0.08 * W, max(0.35, 0.0016 * W)
        c.setStrokeColor(INK); c.setLineWidth(lw * mm)
        for sgn in (-1, 1):
            xa = u(0.5) + sgn * (aw / 2 + gp); xb = xa + sgn * ln
            c.line(xa * mm, (YT - ay) * mm, xb * mm, (YT - ay) * mm)
        draw_text(c, INTER_SB, 'ONE YEAR IN MOTION.', 0.5, u(0.5), v(0.765), size=0.024 * W)
    else:
        draw_text(c, PRIDA, 'JE GOLDEN', 0.06, u(0.5), v(0.5), ink_w=0.56 * W)

def artwork(c, X, Y, bg=True):
    c.saveState(); c.translate(X * mm, Y * mm)
    if STOCK: c.setFillOverprint(True)
    if bg: c.setFillColor(BG); c.rect(-BLEED * mm, -BLEED * mm, (SW + 2 * BLEED) * mm, (SH + 2 * BLEED) * mm, stroke=0, fill=1)
    for name, a, b in PANELS:
        if name in ('FRONT', 'BACK'): panel_art(c, a)
    c.restoreState()

def crop_marks(c, X, Y):
    c.saveState(); c.translate(X * mm, Y * mm); c.setStrokeColor(REG); c.setLineWidth(0.25)
    off, L = BLEED + 2, 10
    for x in (0, SW):
        for y in (0, SH):
            sx = -1 if x == 0 else 1; sy = -1 if y == 0 else 1
            c.line((x + sx * off) * mm, y * mm, (x + sx * (off + L)) * mm, y * mm)
            c.line(x * mm, (y + sy * off) * mm, x * mm, (y + sy * (off + L)) * mm)
    c.restoreState()

def dieline(c, X, Y):
    c.saveState(); c.translate(X * mm, Y * mm)
    c.setStrokeColor(DIE); c.setFillColor(DIE); c.setStrokeOverprint(True); c.setFillOverprint(True)
    c.setLineWidth(0.5)
    c.rect(0, 0, SW * mm, SH * mm, stroke=1, fill=0)                                   # cut
    c.setDash(3 * mm, 2 * mm)                                                          # folds / scores
    for x in (GLUE, GLUE + W, GLUE + W + G / 2, GLUE + W + G, GLUE + 2 * W + G, GLUE + 2 * W + 1.5 * G):
        c.line(x * mm, 0, x * mm, SH * mm)
    for y in (YB, YT):
        c.line(0, y * mm, SW * mm, y * mm)
    for gl in (GLUE + W, GLUE + 2 * W + G):                                            # 45 deg gusset bottom folds
        c.line(gl * mm, YB * mm, (gl + G / 2) * mm, (YB + G / 2) * mm)
        c.line((gl + G) * mm, YB * mm, (gl + G / 2) * mm, (YB + G / 2) * mm)
    c.setDash()
    for name, a, b in PANELS:                                                          # rope holes
        if name in ('FRONT', 'BACK'):
            for sgn in (-1, 1):
                c.circle((a + W / 2 + sgn * HOLE_DX) * mm, (YT - HOLE_DY) * mm, HOLE_D / 2 * mm, stroke=1, fill=0)
    c.setFont('Lab', 9)
    for name, a, b in PANELS:
        c.drawCentredString((a + b) / 2 * mm, (SH + BLEED + 6) * mm, name)
    c.drawString((SW + BLEED + 3) * mm, (YT + TOP / 2 - 1) * mm, f'TURN-TOP {TOP:.0f}')
    c.drawString((SW + BLEED + 3) * mm, (YB + H / 2) * mm, f'BODY {H:.0f}')
    c.drawString((SW + BLEED + 3) * mm, (BOT / 2) * mm, f'BOTTOM {BOT:.0f}')
    c.setFont('Lab', 8)
    c.drawString(0, (-BLEED - 9) * mm, 'Dieline (spot "Dieline", overprint, do not print). Solid = cut, dashed = fold. '
                 f'Holes dia {HOLE_D:.0f} mm. Bleed {BLEED:.0f} mm. Confirm against your printer\'s own dieline.')
    c.restoreState()

PW, PH = SW + 2 * (BLEED + SLUG + 40), SH + 2 * (BLEED + SLUG)
X0, Y0 = BLEED + SLUG + 10, BLEED + SLUG
c = rl.Canvas(OUT, pagesize=(PW * mm, PH * mm), initialFontName='Lab')
title = 'JE GOLDEN 1st Anniversary bag' + (f' {SIZE}' if SIZE else '') + ' - ' + {'silver': 'Silver (silver stock)', 'silver-ink': 'Silver (877 metallic ink)', 'black': 'Black'}[STYLE]
c.setTitle(title); c.setAuthor('JE GOLDEN'); c.setSubject(f'Print artwork, {W:.0f} x {H:.0f} x {G:.0f} mm shopping bag')
if SILVER:
    # visual reference: the finish we want, which no PDF colour can show
    c.setPageSize(landscape(A4)); pw, ph = landscape(A4)
    c.setFillColor(CMYKColor(0, 0, 0, 1)); c.setFont('LabB', 15)
    c.drawString(15 * mm, ph - 16 * mm, 'VISUAL REFERENCE ONLY - DO NOT PRINT THIS PAGE')
    c.setFont('Lab', 9.5)
    c.drawString(15 * mm, ph - 23 * mm, 'Target finish: glossy mirror-like metallic silver. Screens and PDF previews cannot show metallic; '
                 'the silver in the artwork pages appears as flat grey.')
    c.drawString(15 * mm, ph - 28.5 * mm, ('Achieved with metallised silver board / gloss silver metallised film - only the black artwork is printed.' if STOCK else
                 'Here achieved with PANTONE 877 C metallic ink + gloss lamination (satin silver, less mirror-like than silver stock).'))
    iw = (ph - 40 * mm) * 4 / 3
    c.drawImage(f'{HERE}/je-golden-bag/JE-GOLDEN-anniversary-bag-silver.jpg', (pw - iw) / 2, 8 * mm, width=iw, height=ph - 40 * mm)
    c.showPage()
c.setPageSize((PW * mm, PH * mm))
# artwork + dieline
artwork(c, X0, Y0); crop_marks(c, X0, Y0); dieline(c, X0, Y0); c.showPage()
# artwork as printed (on silver stock: the black only)
artwork(c, X0, Y0, bg=not STOCK); crop_marks(c, X0, Y0)
c.setFillColor(REG); c.setFont('Lab', 8)
c.drawString((X0 + 6) * mm, (Y0 - BLEED - 9) * mm, title + f' - print artwork, trim {SW:.0f} x {SH:.0f} mm + {BLEED:.0f} mm bleed'
             + (' - prints 100% K only; the white here is the silver board' if STOCK else ''))
c.showPage()
# page 3: specification
c.setPageSize(landscape(A4)); pw, ph = landscape(A4)
c.setFillColor(CMYKColor(0, 0, 0, 1)); c.setFont('LabB', 16); c.drawString(20 * mm, ph - 22 * mm, title)
c.setFont('Lab', 10)
rows = [
    ('Finished size', f'{W:.0f} W x {H:.0f} H x {G:.0f} D mm (landscape' + (f', front panel = {SIZE}' if SIZE else '') + ')'),
    ('Flat sheet (trim)', f'{SW:.0f} x {SH:.0f} mm, + {BLEED:.0f} mm bleed all round'),
    ('Panels', f'glue {GLUE:.0f} | front {W:.0f} | gusset {G:.0f} | back {W:.0f} | gusset {G:.0f}'),
    ('Folds', f'turn-top {TOP:.0f} mm (inside), bottom {BOT:.0f} mm'),
    ('Background', BG_NAME),
    ('Print', INK_NAME),
    ('Artwork', 'front and back panels identical; gussets plain'),
    ('Finish', 'none needed on gloss silver stock (optional clear gloss varnish)' if STOCK else 'gloss lamination' if SILVER else 'soft-touch or gloss lamination'),
    ('Rope', f'white rope, 2 per bag, through dia {HOLE_D:.0f} mm reinforced holes, {2*HOLE_DX:.0f} mm apart, {HOLE_DY:.0f} mm below the top fold'),
    ('Text', 'all text converted to outlines (Prida65, Cinzel, Inter); no fonts required'),
]
if STOCK:
    rows.append(('Note', 'the "SILVER STOCK" spot only marks the material; it is not a printing plate. Alternative: 877 ink file'))
elif SILVER:
    rows.append(('Note', 'for the mirror-gloss look use the silver-stock file instead (black only on metallised board)'))
else:
    rows.append(('Note', 'on black stock print the wordmark in white ink or white foil instead of the knockout'))
y = ph - 36 * mm
for k, val in rows:
    c.setFont('LabB', 10); c.drawString(20 * mm, y, k)
    c.setFont('Lab', 10); c.drawString(65 * mm, y, val); y -= 7 * mm
img = f'{HERE}/je-golden-bag/' + ('JE-GOLDEN-anniversary-bag-silver.jpg' if SILVER else 'JE-GOLDEN-bag-black.jpg')
c.drawImage(img, 20 * mm, 12 * mm, width=104 * mm, height=78 * mm)
# small flat-layout diagram
s = 120 / SW; dx, dy = 150 * mm, 30 * mm
c.saveState(); c.translate(dx, dy); c.scale(s, s)
c.setFillColor(BG); c.rect(0, 0, SW * mm, SH * mm, stroke=0, fill=1)
for name, a, b in PANELS:
    if name in ('FRONT', 'BACK'): panel_art(c, a)
c.setStrokeColor(CMYKColor(0, 1, 0, 0)); c.setLineWidth(2 / s * 0.3); c.rect(0, 0, SW * mm, SH * mm)
c.restoreState()
c.setFont('Lab', 8); c.setFillColor(CMYKColor(0, 0, 0, 1))
c.drawString(dx, dy - 5 * mm, 'Flat layout (not to scale): glue | front | gusset | back | gusset')
c.showPage(); c.save()
print('saved', OUT, f'{PW:.0f} x {PH:.0f} mm')
