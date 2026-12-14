"""Fabrication sheet for the JE GOLDEN "1" with crossed rings at the final size (914.4 mm = 3 ft high).
Every measurement is read from the master artwork (je-golden-1-ring-flat-silver.svg), not estimated:
artwork units x (914.4 / 534) = mm.
Writes JE-GOLDEN-1-rings-FABRICATION-sizes.svg (+ PNG via Playwright)."""
import math, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
S = 914.4 / 534                       # mm per artwork unit
K = 0.85                              # sheet px per mm
RED, INK, GREY, SIL, RING, BG = '#C0392B', '#22262C', '#9AA1AB', '#C9CCD1', '#A7ABB2', '#FFFFFF'
FONT = 'font-family="Liberation Sans, Arial, sans-serif"'

src = open(os.path.join(HERE, '..', 'je-golden-1-ring-flat-silver.svg')).read()
ONE_D = re.search(r'<g id="number-1">.*?d="([^"]+)"', src, re.S).group(1)
ART = re.search(r'<g id="artwork".*</g>\s*</svg>', src, re.S).group(0).rsplit('</svg>', 1)[0]
ART = ART.replace('fill="#000000"', f'fill="{BG}"').replace('stroke="#000000"', f'stroke="{BG}"')
ART = re.sub(r'<g id="artwork"[^>]*>', '<g>', ART, count=1)

def mm(v): return f'{v:.0f}'
def inch(v):
    i = v / 25.4; ft, r = divmod(i, 12)
    return f'{int(ft)} ft {r:.1f} in' if ft >= 1 else f'{i:.1f} in'

o = []
def T(x, y, t, s=22, w=700, c=RED, a='middle', rot=None):
    tr = f' transform="rotate({rot} {x:.1f} {y:.1f})"' if rot is not None else ''
    o.append(f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{s}" font-weight="{w}" fill="{c}" text-anchor="{a}" '
             f'stroke="{BG}" stroke-width="6" paint-order="stroke"{tr}>{t}</text>')
def L(x0, y0, x1, y1, c=RED, w=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    o.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{c}" stroke-width="{w}"{d}/>')
def ext(x0, y0, x1, y1): L(x0, y0, x1, y1, GREY, 1.2, '5 4')
def hdim(x0, x1, y, t, above=True):
    L(x0, y, x1, y); L(x0, y-9, x0, y+9); L(x1, y-9, x1, y+9)
    T((x0+x1)/2, y-10 if above else y+26, t)
def vdim(x, y0, y1, t, side='left'):
    L(x, y0, x, y1); L(x-9, y0, x+9, y0); L(x-9, y1, x+9, y1)
    T(x-12 if side == 'left' else x+12, (y0+y1)/2+8, t, a='end' if side == 'left' else 'start')

W, H = 4300, 1980
o.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
T(70, 95, 'JE GOLDEN "1" with crossed rings — fabrication sizes', 52, 700, INK, 'start')
T(70, 145, 'Final size 914 × 998 mm (3 ft × 3 ft 3 in) · all sizes in millimetres, measured from the master artwork · drawing not to scale, follow the numbers', 26, 400, '#4A5059', 'start')

# ---------------- Panel A: the "1" ----------------
ox, oy = 820, 1330                    # sheet position of the bottom-left corner of the foot
def P(x, h): return ox + x*K, oy - h*K
def Pu(u, v): return P((u-306.54)*S, (600-v)*S)
o.append(f'<path d="{ONE_D}" fill="{SIL}" stroke="#7D838C" stroke-width="{1.5/(S*K):.3f}" '
         f'transform="translate({ox-306.54*S*K:.2f} {oy-600*S*K:.2f}) scale({S*K:.5f})"/>')
T(ox + 260*K, 260, 'A · THE "1"', 34, 700, INK)
pts = dict(fLb=(0, 0), fRb=(510.0, 0), fRt=(520.1, 58.2), sRb=(358.5, 74.4), tR=(506.6, 914.4), tL=(417.3, 914.4),
           tipT=(135.3, 764.3), tipB=(125.1, 706.8), join=(296.2, 754.8), sLb=(176.5, 74.4), fLt=(10.2, 58.2))
X = {k: P(*v) for k, v in pts.items()}
# overall height (right)
xr = X['fRt'][0] + 300
ext(X['tR'][0], X['tR'][1], xr+10, X['tR'][1]); ext(X['fRb'][0], X['fRb'][1], xr+10, X['fRb'][1])
vdim(xr, X['tR'][1], X['fRb'][1], '914 (3 ft)', 'right')
# widths (below)
hdim(X['fLb'][0], X['fRb'][0], oy+45, '510 base (bottom edge)', above=False)
ext(X['fRt'][0], X['fRt'][1], X['fRt'][0], oy+115)
hdim(X['fLb'][0], X['fRt'][0], oy+105, '520 overall width of the "1"', above=False)
# foot thickness (left)
ext(X['fLt'][0], X['fLt'][1], ox-55, X['fLt'][1])
vdim(ox-45, X['fLt'][1], oy, '58 foot at the ends')
ext(X['sRb'][0], X['sRb'][1], X['fRt'][0]+50, X['sRb'][1])
vdim(X['fRt'][0]+40, X['sRb'][1], oy, '74 foot at the stem', 'right')
# stem width
h = 400; xl = 176.5 + (296.2-176.5)*(h-74.4)/(754.8-74.4); xr2 = 358.5 + (506.6-358.5)*(h-74.4)/(914.4-74.4)
a, b = P(xl, h), P(xr2, h)
hdim(a[0], b[0], a[1], '182 stem', above=True)
T(b[0] + 20, a[1] + 40, '(179 square to the slant)', 19, 400, RED, 'start')
T(P(470, 250)[0] + 20, P(470, 250)[1], 'slant 10°', 22, 700, RED, 'start')
# top flat
ext(X['tL'][0], X['tL'][1], X['tL'][0], X['tL'][1]-50); ext(X['tR'][0], X['tR'][1], X['tR'][0], X['tR'][1]-50)
hdim(X['tL'][0], X['tR'][0], X['tL'][1]-40, '89 top')
# flag: overall reach and projection
ext(X['tipB'][0], X['tipB'][1], X['tipB'][0], X['tR'][1]-110)
hdim(X['tipB'][0], X['tR'][0], X['tR'][1]-100, '382 flag tip to top-right corner')
ext(X['join'][0], X['join'][1], X['join'][0], X['tipB'][1]+70)
hdim(X['tipB'][0], X['join'][0], X['tipB'][1]+60, '171 flag sticks out', above=False)
# flag tip edge and heights (far left)
T(X['tipB'][0]-14, (X['tipT'][1]+X['tipB'][1])/2+8, '58 tip edge', 20, 700, RED, 'end')
ext(X['tipT'][0], X['tipT'][1], ox-425, X['tipT'][1]); ext(X['tipB'][0], X['tipB'][1], ox-375, X['tipB'][1])
vdim(ox-415, X['tipT'][1], oy, '764 to top of flag tip')
vdim(ox-365, X['tipB'][1], oy, '707 to bottom of flag tip', 'right')
T(P(250, 840)[0], P(250, 840)[1], 'flag top edge 28°', 20, 700, RED, 'middle', -28)

# ---------------- Panel B: one ring (shown level) ----------------
cx, cy = 2200, 830
a_o, b_o, a_i, b_i = 305*S, 87*S, 275*S, 57*S
T(cx, 260, 'B · RING (make 2, identical)', 34, 700, INK)
o.append(f'<path fill-rule="evenodd" fill="{RING}" stroke="#7D838C" stroke-width="1.5" d="'
         f'M {cx-a_o*K} {cy} a {a_o*K} {b_o*K} 0 1 0 {2*a_o*K} 0 a {a_o*K} {b_o*K} 0 1 0 {-2*a_o*K} 0 Z '
         f'M {cx-a_i*K} {cy} a {a_i*K} {b_i*K} 0 1 0 {2*a_i*K} 0 a {a_i*K} {b_i*K} 0 1 0 {-2*a_i*K} 0 Z"/>')
hdim(cx-a_o*K, cx+a_o*K, cy-b_o*K-50, f'1045 outside length ({inch(1044.5)})')
ext(cx-a_o*K, cy, cx-a_o*K, cy-b_o*K-60); ext(cx+a_o*K, cy, cx+a_o*K, cy-b_o*K-60)
hdim(cx-a_i*K, cx+a_i*K, cy, '', above=True); T(cx+220, cy-10, '942 inside opening')
vdim(cx+a_o*K+50, cy-b_o*K, cy+b_o*K, '298 outside height', 'right')
ext(cx, cy-b_o*K, cx+a_o*K+60, cy-b_o*K); ext(cx, cy+b_o*K, cx+a_o*K+60, cy+b_o*K)
vdim(cx-120, cy-b_i*K, cy+b_i*K, '', 'left'); T(cx-132, cy-22, '195 inside', a='end')
vdim(cx-30, cy+b_i*K, cy+b_o*K, '', 'right'); T(cx-20, cy+b_o*K+40, '51 band width (all the way round)', 22, 700, RED, 'start')
T(cx, cy+b_o*K+110, 'Elliptical ring: outside 1045 × 298 · inside 942 × 195 · band 51 wide', 24, 400, INK)
T(cx, cy+b_o*K+145, 'Fitted tilted 21° — one ring rising to the left, one rising to the right (see C)', 24, 400, INK)

# ---------------- Panel C: assembled ----------------
ax, ay = 3150, 1330                   # bottom-left of the whole emblem (artwork x 208, y 600)
T(ax + 499*K/2*1.0 + 70, 260, 'C · ASSEMBLED', 34, 700, INK)
o.append(f'<g transform="translate({ax-208*S*K:.2f} {ay-600*S*K:.2f}) scale({S*K:.5f})">{ART}</g>')
def Q(u, v): return ax + (u-208)*S*K, ay - (600-v)*S*K
x0, _ = Q(208, 600); x1, _ = Q(791, 600); _, ytop = Q(0, 66)
hdim(x0, x1, ytop-40, '998 overall width (3 ft 3 in)')
vdim(x1+40, ytop, ay, '914 overall height (3 ft)', 'right')
rc = Q(500, 345)
ext(rc[0]-30, rc[1], x0-30, rc[1])
vdim(x0-20, rc[1], ay, '437 ring centre above the bottom', 'left')
f0 = Q(306.54, 600)
ext(f0[0], ay, f0[0], ay+60)
hdim(f0[0], rc[0], ay+50, '331 from left end of the foot to ring centre', above=False)
T(Q(700, 250)[0]+10, Q(700, 250)[1]-6, '21°', 24, 700, RED, 'start'); T(Q(300, 250)[0]-10, Q(300, 250)[1]-6, '21°', 24, 700, RED, 'end')
o.append(f'<circle cx="{rc[0]:.1f}" cy="{rc[1]:.1f}" r="6" fill="{RED}"/>')

# ---------------- Table ----------------
rows = [
 ('Whole emblem', '914 high × 998 wide (3 ft × 3 ft 3 in)'),
 ('"1" — height / overall width', '914 high · 520 wide · leans 10° (italic)'),
 ('"1" — base (foot)', '510 long at the bottom · 58 thick at the ends, 74 thick where it meets the stem'),
 ('"1" — stem', '182 wide measured level (179 square to the slant) · 89 wide flat top'),
 ('"1" — flag (the part pointing out)', 'sticks out 171 from the stem · 382 from tip to top-right corner · tip edge 58 · tip sits 707–764 above the bottom'),
 ('Rings (×2, identical)', 'ellipse: outside 1045 × 298 · inside opening 942 × 195 · band 51 wide'),
 ('Ring position', 'tilted 21° each way, crossing each other · centre 437 above the bottom · centres 17 apart'),
 ('How they cross', 'rings pass behind the stem above the centre, in front of it below · flat sign: 12 gap round the "1", 15 gap where rings cross'),
 ('Depth / thickness', 'not set in the artwork — fabricator to choose'),
]
ty = 1560
for i, (k_, v) in enumerate(rows):
    y = ty + i*44
    L(70, y+14, W-70, y+14, '#E1E4E8', 1.5)
    T(70, y, k_, 24, 700, INK, 'start'); T(720, y, v, 24, 400, INK, 'start')

svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n'
       + '\n'.join(o) + '\n</svg>\n')
open(os.path.join(HERE, 'JE-GOLDEN-1-rings-FABRICATION-sizes.svg'), 'w').write(svg)
print('ok')
