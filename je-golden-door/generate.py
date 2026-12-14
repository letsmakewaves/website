"""JE GOLDEN 1st-anniversary door decal for the Mercedes 190 SL.
Writes, at real size in millimetres:
  je-golden-door-decal-live-text.svg   (live text: needs Prida65 + Cinzel installed)
  je-golden-door-decal-outlined.svg    (text converted to curves: send this to the printer/cutter)
  je-golden-door-decal.pdf             (from the outlined SVG)
"""
import os
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

HERE = os.path.dirname(os.path.abspath(__file__))
INK = '#5E1A24'          # burgundy, to match the car's livery; change here for white or black

DECAL_W = 650            # mm, ink width of the whole decal
LINE1, LINE2 = 'JE GOLDEN', '1ST ANNIVERSARY'
LS1 = 0.06               # JE GOLDEN letter-spacing in em (same as the plate)
LS2 = 0.42               # 1ST ANNIVERSARY letter-spacing in em (wide)
GAP = 0.30               # gap between the lines, as a fraction of line-1 cap height
MARGIN = 10              # mm of clear film around the ink

prida = TTFont(os.path.join(HERE, 'font/Prida65.otf'))
cinzel = instantiateVariableFont(TTFont(os.path.join(HERE, 'font/Cinzel.ttf')), {'wght': 700})

def layout(font, text, fs, ls_em):
    gs, cmap, upm = font.getGlyphSet(), font.getBestCmap(), font['head'].unitsPerEm
    s = fs / upm; x = 0; out = []
    for c in text:
        g = cmap[ord(c)]; out.append((g, x)); x += font['hmtx'][g][0] * s + ls_em * fs
    return gs, s, out

def ink_box(font, text, fs, ls_em):
    gs, s, run = layout(font, text, fs, ls_em)
    xs, ys = [], []
    for g, x in run:
        bp = BoundsPen(gs); gs[g].draw(bp)
        if bp.bounds:
            x0, y0, x1, y1 = bp.bounds
            xs += [x + x0 * s, x + x1 * s]; ys += [y0 * s, y1 * s]
    return min(xs), max(xs), min(ys), max(ys)   # y up from baseline

def fit(font, text, ls_em, width):
    x0, x1, *_ = ink_box(font, text, 100, ls_em)
    return 100 * width / (x1 - x0)

def outline(font, text, fs, ls_em, left, base):
    gs, s, run = layout(font, text, fs, ls_em)
    ix0 = ink_box(font, text, fs, ls_em)[0]
    d = []
    for g, x in run:
        sp = SVGPathPen(gs); gs[g].draw(TransformPen(sp, (s, 0, 0, -s, left - ix0 + x, base)))
        if sp.getCommands(): d.append(sp.getCommands())
    return ' '.join(d)

fs1 = fit(prida, LINE1, LS1, DECAL_W)
fs2 = fit(cinzel, LINE2, LS2, DECAL_W)
_, _, b1, t1 = ink_box(prida, LINE1, fs1, LS1)
_, _, b2, t2 = ink_box(cinzel, LINE2, fs2, LS2)
cap1 = t1 - b1
base1 = MARGIN + t1
base2 = base1 - b1 + GAP * cap1 + t2
W = DECAL_W + 2 * MARGIN
H = base2 - b2 + MARGIN
INK_H = H - 2 * MARGIN

def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.1f}mm" height="{H:.1f}mm" '
            f'viewBox="0 0 {W:.2f} {H:.2f}">\n'
            f'<!-- JE GOLDEN door decal: ink {DECAL_W} x {INK_H:.0f} mm, film {W:.0f} x {H:.0f} mm, colour {INK} -->\n'
            f'{body}\n</svg>\n')

# live text: positioned by ink, so the left side-bearing is compensated
def live(font, family, weight, text, fs, ls_em, base, id_):
    ix0, ix1, *_ = ink_box(font, text, fs, ls_em)
    x = MARGIN - ix0
    return (f'<text id="{id_}" x="{x:.2f}" y="{base:.2f}" font-family="{family}" font-weight="{weight}" '
            f'font-size="{fs:.2f}" letter-spacing="{ls_em*fs:.2f}" fill="{INK}">{text}</text>')

live_body = '\n'.join([
    live(prida, 'Prida65', 400, LINE1, fs1, LS1, base1, 'je-golden'),
    live(cinzel, 'Cinzel', 700, LINE2, fs2, LS2, base2, 'first-anniversary')])
out_body = (f'<g id="decal" fill="{INK}">\n'
            f'<path id="je-golden" d="{outline(prida, LINE1, fs1, LS1, MARGIN, base1)}"/>\n'
            f'<path id="first-anniversary" d="{outline(cinzel, LINE2, fs2, LS2, MARGIN, base2)}"/>\n</g>')

open(os.path.join(HERE, 'je-golden-door-decal-live-text.svg'), 'w').write(svg(live_body))
open(os.path.join(HERE, 'je-golden-door-decal-outlined.svg'), 'w').write(svg(out_body))
import cairosvg
cairosvg.svg2pdf(url=os.path.join(HERE, 'je-golden-door-decal-outlined.svg'),
                 write_to=os.path.join(HERE, 'je-golden-door-decal.pdf'))
print(f'ink {DECAL_W} x {INK_H:.1f} mm; JE GOLDEN cap {cap1:.1f} mm; '
      f'1ST ANNIVERSARY cap {t2-b2:.1f} mm; film {W:.0f} x {H:.0f} mm')
