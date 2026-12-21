"""Final size of the JE GOLDEN "1" with crossed rings: 3 ft (914.4 mm) high.
Writes an actual-size SVG (mm) and a one-page spec sheet."""
import re, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, '..', 'je-golden-1-ring-flat-silver.svg')).read()
art = re.search(r'<g id="artwork".*</g>\s*</svg>', src, re.S).group(0).rsplit('</svg>', 1)[0]
AX, AY, AW, AH = 108, 320.36, 583, 546.64    # artwork bounding box on the source page (top = tip of the Times New Roman Bold Italic 1)
H_MM = 914.4                                  # 3 ft
s = H_MM / AH; W_MM = AW * s
def ftin(mm):
    i = mm / 25.4; ft, r = divmod(i, 12); return f'{int(ft)} ft {r:.1f} in'

# 1) actual size, canvas = the artwork exactly
open(os.path.join(HERE, f'JE-GOLDEN-1-rings-FINAL-actual-size-{W_MM:.0f}x{H_MM:.0f}mm.svg'), 'w').write(
    f'<svg xmlns="http://www.w3.org/2000/svg" width="{W_MM:.1f}mm" height="{H_MM:.1f}mm" viewBox="0 0 {AW} {AH}">\n'
    f'<!-- JE GOLDEN "1" with crossed rings, final size {W_MM:.0f} x {H_MM:.0f} mm ({ftin(W_MM)} wide x 3 ft high) -->\n'
    f'<rect width="{AW}" height="{AH}" fill="#000000"/>\n'
    f'<g transform="translate({-AX} {-AY})">{art}</g>\n</svg>\n')

# 2) spec sheet (px)
R, INK, F = '#C0392B', '#22262C', 'font-family="Liberation Sans, Arial, sans-serif"'
SW, SH = 1600, 1900
k = 1100 / AH                  # emblem drawn 1100 px high
ex, ey = 110, 330
def t(x, y, s, txt, w=400, c=INK, a='start'):
    return f'<text x="{x}" y="{y}" {F} font-size="{s}" font-weight="{w}" fill="{c}" text-anchor="{a}">{txt}</text>'
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{SW}" height="{SH}" viewBox="0 0 {SW} {SH}">',
     f'<rect width="{SW}" height="{SH}" fill="#FFFFFF"/>',
     t(80, 110, 60, 'JE GOLDEN — "1" with rings', 700),
     t(80, 170, 36, 'Final size · 1st Anniversary · FOG Originals, Lekki · 27.12.2026', 400, '#4A5059'),
     f'<rect x="{ex-30}" y="{ey-30}" width="{AW*k+60}" height="{AH*k+60}" fill="#000000"/>',
     f'<g transform="translate({ex} {ey}) scale({k:.4f}) translate({-AX} {-AY})">{art}</g>']
x1, y1 = ex + AW*k, ey + AH*k
o += [f'<g stroke="{R}" stroke-width="4"><line x1="{x1+70}" y1="{ey}" x2="{x1+70}" y2="{y1}"/>'
      f'<line x1="{x1+52}" y1="{ey}" x2="{x1+88}" y2="{ey}"/><line x1="{x1+52}" y1="{y1}" x2="{x1+88}" y2="{y1}"/>'
      f'<line x1="{ex}" y1="{ey-70}" x2="{x1}" y2="{ey-70}"/><line x1="{ex}" y1="{ey-88}" x2="{ex}" y2="{ey-52}"/><line x1="{x1}" y1="{ey-88}" x2="{x1}" y2="{ey-52}"/></g>',
      t(x1+100, (ey+y1)/2 - 10, 44, 'HEIGHT', 700, R), t(x1+100, (ey+y1)/2 + 45, 40, '3 ft', 700, R),
      t(x1+100, (ey+y1)/2 + 95, 34, '91.4 cm', 400, R),
      t((ex+x1)/2, ey-90, 40, f'WIDTH  {ftin(W_MM)}  ·  {W_MM/10:.1f} cm', 700, R, 'middle')]
rows = [('Height', '3 ft  (91.4 cm / 914 mm)'),
        ('Width', f'{ftin(W_MM)}  ({W_MM/10:.1f} cm / {W_MM:.0f} mm)'),
        ('Finish', 'Chrome / polished silver'),
        ('Placement', 'Back seat of the Mercedes 190 SL, base on the body line (≈ 87 cm), boxes round it'),
        ('Top of the "1"', '≈ 1.78 m above the ground when mounted')]
ty = y1 + 120
for i, (a, b) in enumerate(rows):
    y = ty + i*62
    o += [f'<line x1="80" y1="{y+20}" x2="{SW-80}" y2="{y+20}" stroke="#D5D9DE" stroke-width="2"/>',
          t(80, y, 36, a, 700), t(500, y, 36, b)]
o.append('</svg>')
open(os.path.join(HERE, 'JE-GOLDEN-1-rings-FINAL-size-spec.svg'), 'w').write('\n'.join(o))
print(f'{W_MM:.1f} x {H_MM:.1f} mm')
