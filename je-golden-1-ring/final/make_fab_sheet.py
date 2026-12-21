"""Fabrication sheet for the JE GOLDEN "1" with crossed rings at the final size (914.4 mm = 3 ft high).
Every measurement is read from the master artwork (je-golden-1-ring-flat-silver.svg), not estimated:
artwork units x (914.4 / 546.64) = mm. The "1" is the real Times New Roman Bold Italic glyph.
Writes JE-GOLDEN-1-rings-FABRICATION-sizes.svg (+ PNG via Playwright)."""
import math, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
AH = 546.64                           # artwork height: tip of the "1" (y 53.36) to the bottom of the foot (y 600)
S = 914.4 / AH                        # mm per artwork unit
G = (534 / 1352) * S                  # mm per font unit of Times New Roman Bold Italic (2048 upm)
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

W, H = 4300, 2030
o.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')
T(70, 95, 'JE GOLDEN "1" with crossed rings — fabrication sizes', 52, 700, INK, 'start')
T(70, 145, f'Final size 914 × {583*S:.0f} mm (3 ft × {inch(583*S)}) · all sizes in millimetres, measured from the master artwork · drawing not to scale, follow the numbers', 26, 400, '#4A5059', 'start')

# ---------------- Panel A: the "1" (Times New Roman Bold Italic) ----------------
ox, oy = 820, 1330                    # sheet position of the bottom-left corner of the foot
def P(x, h): return ox + x*K, oy - h*K
def F(fx, fy): return P((fx-48)*G, fy*G)          # glyph font units -> sheet
def n(v): return f'{v*G:.0f}'                       # font units -> mm text
o.append(f'<path d="{ONE_D}" fill="{SIL}" stroke="#7D838C" stroke-width="{1.5/(S*K):.3f}" '
         f'transform="translate({ox-306.54*S*K:.2f} {oy-600*S*K:.2f}) scale({S*K:.5f})"/>')
T(ox + 290*K, 260, 'A · THE "1"', 34, 700, INK)
# key points of the glyph outline (font units)
fLb, fRb, fLt, fRt = F(48, 0), F(731, 0), F(59, 37), F(742, 37)
tL, tR = F(869, 1384), F(911, 1384)
tipT, tipB = F(360, 1261), F(368, 1224)
bulge = F(573, 1134)
# overall height (right)
xr = tR[0] + 90
ext(tR[0], tR[1], xr+10, tR[1]); ext(fRb[0], fRb[1], xr+10, fRb[1])
vdim(xr, tR[1], fRb[1], f'{n(1384)} (3 ft)', 'right')
# widths (below)
hdim(fLb[0], fRb[0], oy+45, f'{n(731-48)} base (bottom edge)', above=False)
ext(tR[0], tR[1], tR[0], oy+115)
hdim(fLb[0], tR[0], oy+105, f'{n(911-48)} overall width of the "1"', above=False)
# foot thickness at the ends (left) and height of the curved flare (right)
ext(fLt[0], fLt[1], ox-55, fLt[1])
vdim(ox-45, fLt[1], oy, f'{n(37)} foot at the ends')
fl = F(580, 246); ext(fl[0], fl[1], fRt[0]+60, fl[1])
vdim(fRt[0]+50, fl[1], oy, f'{n(246)} curved flare up into the stem', 'right')
# stem width at 600 font units up
hs = 600; xl = 324 + 196*(hs-246)/676; xr2 = 580 + 331*(hs-246)/1138
sa = math.degrees(math.atan(331/1138)); sw = xr2 - xl
a_, b_ = F(xl, hs), F(xr2, hs)
hdim(a_[0], b_[0], a_[1], f'{n(sw)} stem', above=True)
T(F(700, 420)[0] + 20, F(700, 420)[1] + 32, f'({sw*math.cos(math.radians(sa))*G:.0f} stem square to the slant)', 19, 400, RED, 'start')
T(F(700, 420)[0] + 20, F(700, 420)[1], f'slant {sa:.0f}°', 22, 700, RED, 'start')
# top flat
ext(tL[0], tL[1], tL[0], tL[1]-50); ext(tR[0], tR[1], tR[0], tR[1]-50)
hdim(tL[0], tR[0], tL[1]-40, f'{n(42)} top')
# flag
ext(tipT[0], tipT[1], tipT[0], tR[1]-110)
hdim(tipT[0], tR[0], tR[1]-100, f'{n(911-360)} flag tip to top-right corner')
ext(bulge[0], bulge[1], bulge[0], tipB[1]+70)
hdim(tipT[0], bulge[0], tipB[1]+60, f'{n(573-360)} flag reaches out', above=False)
T(tipB[0]-14, (tipT[1]+tipB[1])/2+8, f'{math.hypot(8,37)*G:.0f} tip edge', 20, 700, RED, 'end')
x1_, x2_ = tipT[0]-150, tipT[0]-80
ext(tipT[0], tipT[1], x1_-10, tipT[1]); ext(tipB[0], tipB[1], x2_-10, tipB[1])
vdim(x1_, tipT[1], oy, f'{n(1261)} to top of flag tip')
vdim(x2_, tipB[1], oy, '')
T(x1_-12, (tipB[1]+oy)/2+60, f'{n(1224)} to bottom of flag tip', a='end')
L(x1_-8, (tipB[1]+oy)/2+52, x2_, (tipB[1]+oy)/2+52, RED, 1.2, '3 3')
fa = math.degrees(math.atan(123/509)); mid = F(600, 1335)
T(mid[0], mid[1]-12, f'flag top edge {fa:.0f}°', 20, 700, RED, 'middle', -fa)

# ---------------- Panel B: one ring (shown level) ----------------
cx, cy = 2200, 830
a_o, b_o, a_i, b_i = 305*S, 87*S, 275*S, 57*S
RO, RH, RI, RIH, RB = 2*a_o, 2*b_o, 2*a_i, 2*b_i, 30*S
T(cx, 260, 'B · RING (make 2, identical)', 34, 700, INK)
o.append(f'<path fill-rule="evenodd" fill="{RING}" stroke="#7D838C" stroke-width="1.5" d="'
         f'M {cx-a_o*K} {cy} a {a_o*K} {b_o*K} 0 1 0 {2*a_o*K} 0 a {a_o*K} {b_o*K} 0 1 0 {-2*a_o*K} 0 Z '
         f'M {cx-a_i*K} {cy} a {a_i*K} {b_i*K} 0 1 0 {2*a_i*K} 0 a {a_i*K} {b_i*K} 0 1 0 {-2*a_i*K} 0 Z"/>')
hdim(cx-a_o*K, cx+a_o*K, cy-b_o*K-50, f'{RO:.0f} outside length ({inch(RO)})')
ext(cx-a_o*K, cy, cx-a_o*K, cy-b_o*K-60); ext(cx+a_o*K, cy, cx+a_o*K, cy-b_o*K-60)
hdim(cx-a_i*K, cx+a_i*K, cy, '', above=True); T(cx+220, cy-10, f'{RI:.0f} inside opening')
vdim(cx+a_o*K+50, cy-b_o*K, cy+b_o*K, f'{RH:.0f} outside height', 'right')
ext(cx, cy-b_o*K, cx+a_o*K+60, cy-b_o*K); ext(cx, cy+b_o*K, cx+a_o*K+60, cy+b_o*K)
vdim(cx-120, cy-b_i*K, cy+b_i*K, '', 'left'); T(cx-132, cy-22, f'{RIH:.0f} inside', a='end')
vdim(cx-30, cy+b_i*K, cy+b_o*K, '', 'right'); T(cx-20, cy+b_o*K+40, f'{RB:.0f} band width (all the way round)', 22, 700, RED, 'start')
T(cx, cy+b_o*K+110, f'Elliptical ring: outside {RO:.0f} × {RH:.0f} · inside {RI:.0f} × {RIH:.0f} · band {RB:.0f} wide', 24, 400, INK)
T(cx, cy+b_o*K+145, 'Fitted tilted 21° — one ring rising to the left, one rising to the right (see C)', 24, 400, INK)

# ---------------- Panel C: assembled ----------------
ax, ay = 3150, 1330                   # bottom-left of the whole emblem (artwork x 208, y 600)
T(ax + 499*K/2*1.0 + 70, 260, 'C · ASSEMBLED', 34, 700, INK)
o.append(f'<g transform="translate({ax-208*S*K:.2f} {ay-600*S*K:.2f}) scale({S*K:.5f})">{ART}</g>')
def Q(u, v): return ax + (u-208)*S*K, ay - (600-v)*S*K
x0, _ = Q(208, 600); x1, _ = Q(791, 600); _, ytop = Q(0, 53.36)
hdim(x0, x1, ytop-40, f'{583*S:.0f} overall width ({inch(583*S)})')
vdim(x1+40, ytop, ay, '914 overall height (3 ft)', 'right')
rc = Q(500, 345)
ext(rc[0]-30, rc[1], x0-30, rc[1])
vdim(x0-20, rc[1], ay, f'{255*S:.0f} ring centre above the bottom', 'left')
f0 = Q(306.54, 600)
ext(f0[0], ay, f0[0], ay+60)
hdim(f0[0], rc[0], ay+50, f'{(500-306.54)*S:.0f} from left end of the foot to ring centre', above=False)
T(Q(700, 250)[0]+10, Q(700, 250)[1]-6, '21°', 24, 700, RED, 'start'); T(Q(300, 250)[0]-10, Q(300, 250)[1]-6, '21°', 24, 700, RED, 'end')
o.append(f'<circle cx="{rc[0]:.1f}" cy="{rc[1]:.1f}" r="6" fill="{RED}"/>')

# ---------------- Table ----------------
sa = math.degrees(math.atan(331/1138)); sw = (580 + 331*354/1138) - (324 + 196*354/676)
rows = [
 ('Whole emblem', f'914 high × {583*S:.0f} wide (3 ft × {inch(583*S)})'),
 ('"1" — font', 'Times New Roman Bold Italic — use the outline in the artwork file, do not retype it'),
 ('"1" — height / overall width', f'914 high · {n(863)} wide · leans {sa:.0f}° (italic)'),
 ('"1" — base (foot)', f'{n(683)} long at the bottom · {n(37)} thick at the ends · curves up into the stem over {n(246)}'),
 ('"1" — stem', f'{n(sw)} wide measured level ({sw*math.cos(math.radians(sa))*G:.0f} square to the slant) · {n(42)} wide flat top'),
 ('"1" — flag (the curved hook)', f'reaches out {n(213)} from the stem · {n(551)} from tip to top-right corner · tip edge {math.hypot(8,37)*G:.0f} · tip sits {n(1224)}–{n(1261)} above the bottom'),
 ('Rings (×2, identical)', f'ellipse: outside {RO:.0f} × {RH:.0f} · inside opening {RI:.0f} × {RIH:.0f} · band {RB:.0f} wide'),
 ('Ring position', f'tilted 21° each way, crossing each other · centre {255*S:.0f} above the bottom · centres {10*S:.0f} apart'),
 ('How they cross', f'rings pass behind the stem above the centre, in front of it below · flat sign: {7*S:.0f} gap round the "1", {9*S:.0f} gap where rings cross'),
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
