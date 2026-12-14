"""To-scale check of the door decal on one door of the Mercedes 190 SL, beside a 1.78 m man.
1 px = 1 mm. Door size measured from a 190 SL scale drawing (getoutlines.com, CC), scaled by the 2400 mm wheelbase.
Writes door-size-check.svg; render with Playwright."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
BG, CAR, EDGE, RED = '#EEF0F2', '#B9C3CC', '#6F7A85', '#C0392B'

DOOR_L = 1060            # door length at mid-height, mm (111 cm at its widest, 89 cm along the bottom edge)
SILL, BELT = 320, 840    # bottom and top edge of the door above the ground, mm
DOOR_H = BELT - SILL
MAN = 1780

svg = open(os.path.join(HERE, 'je-golden-door-decal-outlined.svg')).read()
VW, VH = map(float, re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', svg).groups())
decal = re.search(r'<g id="decal".*?</g>', svg, re.S).group(0)
MARGIN = 10
DW, DH = VW - 2*MARGIN, VH - 2*MARGIN          # ink size in mm

def inch(mm):
    i = mm / 25.4; ft, r = divmod(i, 12)
    return f'{int(ft)} ft {r:.0f} in' if ft else f'{i:.1f} in'

def man(cx, ground, h):
    u = h / 8.0; top = ground - h; c = '#3B4048'
    return f'''<g fill="{c}">
  <ellipse cx="{cx}" cy="{top+0.5*u}" rx="{0.36*u}" ry="{0.5*u}"/>
  <rect x="{cx-0.14*u}" y="{top+0.9*u}" width="{0.28*u}" height="{0.35*u}"/>
  <path d="M{cx-0.95*u},{top+1.25*u} Q{cx},{top+1.1*u} {cx+0.95*u},{top+1.25*u} L{cx+0.8*u},{top+4.1*u} L{cx-0.8*u},{top+4.1*u} Z"/>
  <path d="M{cx-0.95*u},{top+1.3*u} L{cx-1.22*u},{top+4.3*u} L{cx-0.98*u},{top+4.35*u} L{cx-0.72*u},{top+1.6*u} Z"/>
  <path d="M{cx+0.95*u},{top+1.3*u} L{cx+1.22*u},{top+4.3*u} L{cx+0.98*u},{top+4.35*u} L{cx+0.72*u},{top+1.6*u} Z"/>
  <path d="M{cx-0.8*u},{top+4.0*u} L{cx-0.06*u},{top+4.0*u} L{cx-0.1*u},{top+7.85*u} L{cx-0.62*u},{top+7.85*u} Z"/>
  <path d="M{cx+0.8*u},{top+4.0*u} L{cx+0.06*u},{top+4.0*u} L{cx+0.1*u},{top+7.85*u} L{cx+0.62*u},{top+7.85*u} Z"/>
  <rect x="{cx-0.75*u}" y="{top+7.8*u}" width="{0.7*u}" height="{0.2*u}" rx="{0.08*u}"/>
  <rect x="{cx+0.05*u}" y="{top+7.8*u}" width="{0.7*u}" height="{0.2*u}" rx="{0.08*u}"/>
</g>'''

T = 4; F = 30; TK = 14   # stroke, font size, tick
def hdim(x0, x1, y, label, above=True):
    ty = y - 14 if above else y + F + 6
    return (f'<g stroke="{RED}" stroke-width="{T}"><line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}"/>'
            f'<line x1="{x0}" y1="{y-TK}" x2="{x0}" y2="{y+TK}"/><line x1="{x1}" y1="{y-TK}" x2="{x1}" y2="{y+TK}"/></g>'
            f'<text x="{(x0+x1)/2}" y="{ty}" text-anchor="middle" font-size="{F}" font-weight="700" fill="{RED}" stroke="{BG}" stroke-width="10" paint-order="stroke">{label}</text>')
def vdim(x, y0, y1, label, side='right'):
    tx, a = (x + 20, 'start') if side == 'right' else (x - 20, 'end')
    return (f'<g stroke="{RED}" stroke-width="{T}"><line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}"/>'
            f'<line x1="{x-TK}" y1="{y0}" x2="{x+TK}" y2="{y0}"/><line x1="{x-TK}" y1="{y1}" x2="{x+TK}" y2="{y1}"/></g>'
            f'<text x="{tx}" y="{(y0+y1)/2+F*0.35}" text-anchor="{a}" font-size="{F}" font-weight="700" fill="{RED}" stroke="{BG}" stroke-width="10" paint-order="stroke">{label}</text>')

W, H = 3800, 2250
GROUND = H - 170
DX = 1450                                # door front (hinge) edge
DTOP, DBOT = GROUND - BELT, GROUND - SILL
DX1 = DX + DOOR_L

# decal: centred on the door, a little above the middle of the panel
cx = DX + DOOR_L / 2
dec_top = DTOP + 0.42 * DOOR_H - DH / 2
dec_x = cx - DW / 2
gap_top = dec_top - DTOP
gap_bot = DBOT - (dec_top + DH)
side = (DOOR_L - DW) / 2

o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Liberation Sans, Arial, sans-serif">',
     f'<rect width="{W}" height="{H}" fill="{BG}"/>',
     f'<text x="60" y="110" font-size="64" font-weight="700" fill="#22262C">JE GOLDEN door decal — size on the 190 SL door (to scale)</text>',
     f'<text x="60" y="170" font-size="36" fill="#4A5059">Decal {DW/10:.0f} × {DH/10:.0f} cm ({inch(DW)} × {inch(DH)})  ·  one door only  ·  man {MAN/10:.0f} cm  ·  door measured from a scale drawing (±3 cm)</text>']

# body around the door (simplified side view, front of car to the left)
fw0, rq1 = DX - 700, DX1 + 750
o.append(f'<path d="M{fw0},{DBOT+40} L{fw0},{DTOP+70} Q{fw0+40},{DTOP+10} {fw0+200},{DTOP} L{rq1-160},{DTOP} '
         f'Q{rq1-20},{DTOP+10} {rq1},{DTOP+90} L{rq1},{DBOT+40} Z" fill="{CAR}" opacity="0.45"/>')
for wx in (fw0 + 300, rq1 - 300):   # wheel arches and wheels
    o.append(f'<circle cx="{wx}" cy="{GROUND-330}" r="345" fill="{BG}"/>'
             f'<circle cx="{wx}" cy="{GROUND-330}" r="315" fill="#2B2F35"/><circle cx="{wx}" cy="{GROUND-330}" r="190" fill="#9AA3AD"/>')
# the door
o.append(f'<path d="M{DX},{DTOP} L{DX1-60},{DTOP} Q{DX1},{DTOP} {DX1},{DTOP+60} L{DX1-20},{DBOT-40} Q{DX1-30},{DBOT} {DX1-80},{DBOT} '
         f'L{DX+20},{DBOT} Q{DX},{DBOT} {DX},{DBOT-30} Z" fill="{CAR}" stroke="{EDGE}" stroke-width="4"/>')
o.append(f'<rect x="{DX-20}" y="{DTOP-12}" width="{DOOR_L+20}" height="16" rx="8" fill="#DDE2E7" stroke="{EDGE}" stroke-width="2"/>')  # chrome beltline
o.append(f'<rect x="{DX1-230}" y="{DTOP+45}" width="150" height="26" rx="13" fill="#DDE2E7" stroke="{EDGE}" stroke-width="2"/>')  # handle
# the decal at real size
o.append(f'<g transform="translate({dec_x - MARGIN:.1f} {dec_top - MARGIN:.1f})">{decal}</g>')
# ground
o.append(f'<line x1="40" y1="{GROUND}" x2="{W-40}" y2="{GROUND}" stroke="#22262C" stroke-width="5"/>')

# dimensions
db = dec_top + DH
o.append(hdim(dec_x, dec_x + DW, db + 45, f'{DW/10:.0f} cm ({inch(DW)})', above=False))
o.append(vdim(dec_x + DW + 45, dec_top, db, f'{DH/10:.0f} cm ({inch(DH)})'))
o.append(hdim(DX, dec_x, db + 140, f'{side/10:.0f} cm', above=False))
o.append(hdim(dec_x + DW, DX1, db + 140, f'{side/10:.0f} cm', above=False))
o.append(vdim(DX + 60, DTOP, dec_top, f'{gap_top/10:.0f} cm', 'right'))
o.append(hdim(DX, DX1, DBOT + 70, f'door ≈ {DOOR_L/10:.0f} cm ({inch(DOOR_L)}) at mid-height', above=False))
o.append(vdim(DX1 + 60, DTOP, DBOT, f'door height ≈ {DOOR_H/10:.0f} cm', 'right'))
o.append(vdim(rq1 + 70, GROUND - BELT, GROUND, f'top of door ≈ {BELT/10:.0f} cm', 'right'))

# man
mx = 330
o.append(man(mx, GROUND, MAN))
o.append(f'<text x="{mx}" y="{GROUND-MAN-24}" text-anchor="middle" font-size="{F}" font-weight="700" fill="#3B4048">{MAN/10:.0f} cm</text>')

# notes
ny = GROUND - 1500
notes = [f'Decal ink size: {DW:.0f} × {DH:.0f} mm  (cut vinyl, burgundy {re.search(r"#[0-9A-F]{6}", decal).group(0)})',
         f'With 10 mm clear film around it: {VW:.0f} × {VH:.0f} mm',
         f'JE GOLDEN letters ≈ 6 cm tall · 1ST ANNIVERSARY ≈ 3 cm tall',
         f'Placement: centred on the door, ~{gap_top/10:.0f} cm under the chrome beltline',
         'If the real door is shorter than ~95 cm, scale to 60 cm wide (≈ 10 cm tall)']
for i, n in enumerate(notes):
    o.append(f'<text x="{fw0}" y="{ny + i*56}" font-size="40" fill="#22262C">{"• " + n}</text>')
o.append('</svg>')
open(os.path.join(HERE, 'door-size-check.svg'), 'w').write('\n'.join(o))
print('door', DOOR_L, DOOR_H, 'decal', DW, DH, 'gaps top/bot/side', round(gap_top), round(gap_bot), round(side))
