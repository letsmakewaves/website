"""Live-text door decal at real size (mm) with its sizes marked around it, for the sticker maker."""
import re, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'je-golden-door-decal-live-text.svg')).read()
VW, VH = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', src).groups())
texts = '\n'.join(re.findall(r'<text .*?</text>', src))
M = 10; IW, IH = VW - 2*M, VH - 2*M          # ink size
OX, OY = 60, 95                               # where the 670 x 131 film starts on the sheet
W, H = VW + 190, VH + 200
R, F = '#C0392B', 'font-family="Arial, Helvetica, sans-serif"'
def lab(x, y, t, a='middle', s=9, rot=None):
    tr = f' transform="rotate({rot} {x} {y})"' if rot else ''
    return f'<text x="{x}" y="{y}" text-anchor="{a}" {F} font-size="{s}" font-weight="700" fill="{R}"{tr}>{t}</text>'
def hd(x0, x1, y, t, below=False):
    return (f'<g stroke="{R}" stroke-width="0.6"><line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}"/>'
            f'<line x1="{x0}" y1="{y-4}" x2="{x0}" y2="{y+4}"/><line x1="{x1}" y1="{y-4}" x2="{x1}" y2="{y+4}"/></g>'
            + lab((x0+x1)/2, y + (12 if below else -4), t))
def vd(x, y0, y1, t, right=True):
    return (f'<g stroke="{R}" stroke-width="0.6"><line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}"/>'
            f'<line x1="{x-4}" y1="{y0}" x2="{x+4}" y2="{y0}"/><line x1="{x-4}" y1="{y1}" x2="{x+4}" y2="{y1}"/></g>'
            + lab(x + (6 if right else -6), (y0+y1)/2 + 3, t, 'start' if right else 'end'))
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}mm" height="{H:.0f}mm" viewBox="0 0 {W:.2f} {H:.2f}">',
     f'<rect width="{W:.2f}" height="{H:.2f}" fill="#FFFFFF"/>',
     f'<text x="{OX}" y="24" {F} font-size="14" font-weight="700" fill="#22262C">JE GOLDEN — door sticker (1 piece, one door) · actual size 1:1</text>',
     f'<text x="{OX}" y="40" {F} font-size="9" fill="#4A5059">Fonts: Prida65 (JE GOLDEN) · Cinzel Bold (1ST ANNIVERSARY) · Colour: burgundy #5E1A24 · cut vinyl, no background</text>',
     f'<text x="{OX}" y="52" {F} font-size="9" fill="#4A5059">Door ≈ 106 × 52 cm: centre the sticker on the door, top of the lettering ≈ 16 cm below the chrome strip</text>',
     # film outline (sticker edge) - guide only
     f'<g id="sticker-guide"><rect x="{OX}" y="{OY}" width="{VW:.2f}" height="{VH:.2f}" fill="none" stroke="#9AA1AB" stroke-width="0.4" stroke-dasharray="3 2"/></g>',
     f'<g id="artwork" transform="translate({OX} {OY})">\n{texts}\n</g>',
     hd(OX+M, OX+M+IW, OY-8, f'{IW:.0f} mm  (65 cm · 25.6 in) — lettering width'),
     vd(OX+VW+12, OY+M, OY+M+IH, f'{IH:.0f} mm (11 cm · 4.4 in)'),
     hd(OX, OX+VW, OY+VH+14, f'{VW:.0f} mm — sticker with 10 mm clear edge', below=True),
     vd(OX-12, OY, OY+VH, f'{VH:.0f} mm', right=False),
     lab(OX + VW/2, OY+VH+48, 'JE GOLDEN letters ≈ 61 mm tall  ·  1ST ANNIVERSARY letters ≈ 31 mm tall', s=9),
     '</svg>']
open(os.path.join(HERE, 'je-golden-door-sticker-live-text-with-sizes.svg'), 'w').write('\n'.join(o))
