"""JE GOLDEN official flyer: 3D chrome lettering (live SVG text) on the carved concrete wall.
usage: python3 make_official.py [wall.png] [out.svg]"""
import os, sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

HERE = os.path.dirname(os.path.abspath(__file__))
WALL = sys.argv[1] if len(sys.argv) > 1 else 'concrete-wall-v1.png'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'official-flyer.svg'
W, H = 1856, 2304
CX = W / 2
BURG = '#6E1F2B'

prida = TTFont(os.path.join(HERE, '..', 'je-golden-door', 'font', 'Prida65.otf'))
cinzel = instantiateVariableFont(TTFont(os.path.expanduser('~/.fonts/Cinzel.ttf')), {'wght': 800})
def width(font, text, size, ls):
    cmap, upm = font.getBestCmap(), font['head'].unitsPerEm
    return sum(font['hmtx'][cmap[ord(c)]][0] for c in text) * size / upm + ls * (len(text) - 1)
def fit(font, text, target, ls_em):
    s = 100; return target / (width(font, text, s, ls_em * s) / s)

def chrome(text, x, y, size, family, weight=700, ls=0, depth=None, anchor='middle', id_=None):
    """3D chrome lettering: soft wall shadow, stepped extrusion, mirror-chrome face, bright rim."""
    d = depth if depth is not None else max(4, size * 0.085)
    n = int(max(6, d * 1.2))
    common = (f'font-family="{family}" font-weight="{weight}" font-size="{size:.1f}" '
              f'letter-spacing="{ls:.2f}" text-anchor="{anchor}"')
    g = [f'<g id="{id_ or text}">']
    g.append(f'<text x="{x+d*0.9:.1f}" y="{y+d*1.3:.1f}" {common} fill="#000" opacity="0.38" filter="url(#wallshadow)">{text}</text>')
    for i in range(n, 0, -1):
        t = i / n
        g.append(f'<text x="{x+d*0.45*t:.2f}" y="{y+d*t:.2f}" {common} fill="url(#side)">{text}</text>')
    g.append(f'<text x="{x:.1f}" y="{y:.1f}" {common} fill="#1B1D21" stroke="#1B1D21" stroke-width="{max(2, size*0.035):.2f}" stroke-linejoin="round"/>'.replace('/>', f'>{text}</text>'))
    g.append(f'<text x="{x:.1f}" y="{y:.1f}" {common} fill="url(#chrome)" stroke="url(#rim)" stroke-width="{max(1, size*0.012):.2f}">{text}</text>')
    g.append('</g>')
    return '\n'.join(g)

def pin(x, y, s):
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<path d="M0,-22 C-12,-22 -20,-13 -20,-2 C-20,12 0,30 0,30 C0,30 20,12 20,-2 C20,-13 12,-22 0,-22 Z" fill="{BURG}" stroke="#2A0E13" stroke-width="1.5"/>'
            f'<circle cx="0" cy="-3" r="7" fill="#E9E6E2"/></g>')

# ---- text ----
s_je = fit(prida, 'JE GOLDEN', 1640, 0.05)
s_ann = fit(cinzel, '1ST YEAR ANNIVERSARY', 1180, 0.06)
s_hi = 66; s_we = 46; s_det = 74; s_sub = 50

body = [
    chrome('JE GOLDEN', CX, 300, s_je, 'Prida65', 400, 0.05 * s_je, id_='je-golden'),
    chrome('1ST YEAR ANNIVERSARY', CX, 300 + 175, s_ann, 'Cinzel', 800, 0.06 * s_ann, id_='anniversary'),
    chrome('DJ SETS · FASHION · FOOD · DRINKS', CX, 1835, s_hi, 'Cinzel', 800, 0.05 * s_hi, id_='highlights'),
    chrome('EVERYONE IS WELCOME', CX, 1915, s_we, 'Cinzel', 800, 0.12 * s_we, id_='welcome'),
    chrome('FOG ORIGINALS', 480, 2085, s_det, 'Cinzel', 800, 0.03 * s_det, id_='venue'),
    chrome('LEKKI, LAGOS', 480, 2170, s_sub, 'Cinzel', 800, 0.06 * s_sub, id_='city'),
    chrome('27.12.2026', 1376, 2085, s_det, 'Cinzel', 800, 0.03 * s_det, id_='date'),
    chrome('SUNDAY · 3:00 PM', 1376, 2170, s_sub, 'Cinzel', 800, 0.06 * s_sub, id_='time'),
    pin(480, 1985, 1.25),
]

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
  <linearGradient id="chrome" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#FDFEFF"/><stop offset="0.28" stop-color="#D9DDE2"/>
    <stop offset="0.46" stop-color="#7E858E"/><stop offset="0.52" stop-color="#2F343A"/>
    <stop offset="0.60" stop-color="#8A9099"/><stop offset="0.82" stop-color="#D3D7DC"/>
    <stop offset="1" stop-color="#F3F5F7"/>
  </linearGradient>
  <linearGradient id="side" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#6B717A"/><stop offset="0.5" stop-color="#3A3E44"/><stop offset="1" stop-color="#22252A"/>
  </linearGradient>
  <linearGradient id="rim" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.95"/><stop offset="0.5" stop-color="#FFFFFF" stop-opacity="0.25"/>
    <stop offset="1" stop-color="#FFFFFF" stop-opacity="0.7"/>
  </linearGradient>
  <filter id="wallshadow" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="7"/></filter>
</defs>
<image id="wall" href="{WALL}" x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>
<rect id="wall-tone" width="{W}" height="{H}" fill="#1A1C1F" opacity="0.16"/>
<g id="text">
{chr(10).join(body)}
</g>
</svg>
'''
open(os.path.join(HERE, OUT), 'w').write(svg)
print('JE GOLDEN size', round(s_je, 1), 'anniversary size', round(s_ann, 1))
