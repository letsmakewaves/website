"""LIVE-TEXT version of the towel embroidery artwork: JE GOLDEN (Prida65) and 1ST ANNIVERSARY (Cinzel Black)
stay as real, editable text with the fonts embedded; bars, star and the JG tag are vector shapes.
Same positions and sizes as JE-GOLDEN-towel-embroidery.pdf (built from make_towel_pdf.main_mark).
Writes JE-GOLDEN-towel-embroidery-LIVE-TEXT.pdf."""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont, newTable
from fontTools.varLib import instancer
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLTTF
import make_towel_pdf as T

TMP = tempfile.mkdtemp()

def otf_to_ttf(src, dst):
    """CFF outlines -> TrueType (quadratic) outlines, same metrics, so the PDF can embed it as TrueType"""
    f = TTFont(src); gs = f.getGlyphSet(); order = f.getGlyphOrder()
    glyf = {}
    for g in order:
        pen = TTGlyphPen(gs); gs[g].draw(Cu2QuPen(pen, max_err=0.5, reverse_direction=True)); glyf[g] = pen.glyph()
    del f['CFF ']
    if 'VORG' in f: del f['VORG']
    f['glyf'] = newTable('glyf'); f['glyf'].glyphOrder = order; f['glyf'].glyphs = glyf
    f['loca'] = newTable('loca'); f['maxp'] = newTable('maxp'); f['maxp'].tableVersion = 0x00010000
    for k in ('maxZones', 'maxTwilightPoints', 'maxStorage', 'maxFunctionDefs', 'maxInstructionDefs',
              'maxStackElements', 'maxSizeOfInstructions', 'maxComponentElements'):
        setattr(f['maxp'], k, 0)
    f['maxp'].maxZones = 1
    f['head'].glyphDataFormat = 0; f['head'].indexToLocFormat = 0
    f.sfntVersion = '\x00\x01\x00\x00'
    f['post'].formatType = 2.0; f['post'].extraNames = []; f['post'].mapping = {}
    f['post'].glyphOrder = order
    f.save(dst)

prida_ttf = os.path.join(TMP, 'Prida65.ttf'); otf_to_ttf(T.PRIDA, prida_ttf)
cin = instancer.instantiateVariableFont(TTFont(T.CINZEL), {'wght': T.CINZEL_W})
for rec in cin['name'].names:                                # name the static instance as the Black weight
    v = {1: 'Cinzel Black', 2: 'Regular', 4: 'Cinzel Black', 6: 'Cinzel-Black', 16: 'Cinzel', 17: 'Black'}.get(rec.nameID)
    if v: rec.string = v
cin['OS/2'].usWeightClass = 900
cin_ttf = os.path.join(TMP, 'Cinzel-Black.ttf'); cin.save(cin_ttf)
pdfmetrics.registerFont(RLTTF('Prida65', prida_ttf))
pdfmetrics.registerFont(RLTTF('Cinzel-Black', cin_ttf))

def live_text(c, fontname, fpath, parts, cx, cy, ink_w, X, Y, w=None):
    """draw parts as live text with the ink box centred at (cx, cy) exactly like make_towel_pdf.text_paths"""
    f = T.font(fpath, w); upm = f['head'].unitsPerEm; cap = f['OS/2'].sCapHeight
    _, _, (x0, y0, x1, y1) = T.layout(fpath, parts, w)
    s = ink_w / (x1 - x0)                                   # mm per font unit
    ox, oy = cx - (x0 + x1) / 2 * s, cy - (y0 + y1) / 2 * s
    to = c.beginText(); to.setTextOrigin((X + ox) * mm, (Y + oy) * mm)
    c.saveState(); c.setFillOverprint(True); c.setFillColor(T.INK)
    for text, sc, rise, track in parts:
        to.setFont(fontname, upm * s * sc * mm)              # pt
        to.setCharSpace(track * upm * s * mm)
        to.setRise(rise * cap * s * mm)
        to.textOut(text)
    c.drawText(to); c.restoreState()

if __name__ == '__main__':
    mark, D = T.main_mark(); L = D['live']
    jg, jw0, jh0 = T.jg_paths()
    out = os.path.join(T.HERE, 'JE-GOLDEN-towel-embroidery-LIVE-TEXT.pdf')
    c = canvas.Canvas(out, pagesize=(T.PW * mm, T.PH * mm), initialFontName='Lab')
    c.setTitle('JE GOLDEN 1st Anniversary towel - embroidery artwork (live text)'); c.setAuthor('JE GOLDEN')

    T.header(c, 'TOWEL EMBROIDERY — MAIN MARK (ACTUAL SIZE 100%) · LIVE TEXT',
             f'{T.ART_W:.0f} × {D["total_h"]:.0f} mm · black thread · fonts: Prida65 (JE GOLDEN), Cinzel Black (1ST ANNIVERSARY) — embedded, text editable')
    X, Y = T.PW / 2, T.PH / 2 + 4
    live_text(c, 'Prida65', T.PRIDA, [('JE GOLDEN', 1, 0, 0.06)], 0, L['dy'], L['WM'], X, Y)
    live_text(c, 'Cinzel-Black', T.CINZEL, L['an_parts'], 0, L['acy'] + L['dy'], L['an_w'], X, Y, T.CINZEL_W)
    T.draw(c, L['shapes'], X, Y, T.INK)
    T.centre_marks(c, X, Y, T.ART_W, D['total_h'])
    T.dim_h(c, X - T.ART_W / 2, X + T.ART_W / 2, Y - D['total_h'] / 2 - 14, f'{T.ART_W:.0f} mm overall (bar end to bar end)')
    T.dim_v(c, X + T.ART_W / 2 + 14, Y - D['total_h'] / 2, Y + D['total_h'] / 2, f'{D["total_h"]:.0f} mm')
    c.showPage()

    T.header(c, 'JG TAG — ACTUAL SIZE', f'woven label {T.TAG_W:.0f} × {T.TAG_H:.0f} mm face · black JG 14 mm high on silver-grey · logo is vector artwork')
    jg_face, _ = T.place(jg, jw0, jh0, 0, 0, 14.0)
    gx, gy = T.PW / 2 - T.TAG_W / 2, T.PH / 2 - T.TAG_H / 2
    c.setFillColor(T.TAGC); c.rect(gx * mm, gy * mm, T.TAG_W * mm, T.TAG_H * mm, stroke=0, fill=1)
    T.draw(c, jg_face, gx + T.TAG_W / 2, gy + T.TAG_H / 2, T.INK, evenodd=True)
    c.showPage(); c.save()
    print('ok', out)
