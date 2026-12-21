"""To-scale size check: the 1-with-rings emblem beside a 1.78 m man, on the floor and mounted on the car.
Scale: 1 m = PX pixels. Writes size-check.svg; render with Playwright."""
import re, os
HERE = os.path.dirname(os.path.abspath(__file__))
PX = 300                       # pixels per metre
BG = '#EEF0F2'
H1 = 0.9144                    # height of the "1" emblem: 3 ft
MAN = 1.78                     # man's height in metres (5 ft 10 in)
DECK, BOXES = 0.90, 0.45       # Mercedes 190 SL rear-deck height and box stack (approx.)

src = open(os.path.join(HERE, '..', 'je-golden-1-ring-flat-silver.svg')).read()
art = re.search(r'<g id="artwork".*</g>\s*</svg>', src, re.S).group(0).rsplit('</svg>', 1)[0]
art = art.replace('fill="#000000"', f'fill="{BG}"').replace('stroke="#000000"', 'stroke="#8A9099"')
# artwork bbox in page px: x 108..691, y 320.36..867 -> 583 x 546.64 (Times New Roman Bold Italic 1)
AX, AY, AW, AH = 108, 320.36, 583, 546.64

def emblem(x, ground_y, h_m):
    s = h_m * PX / AH
    return (f'<g transform="translate({x:.1f} {ground_y - AH*s:.1f}) scale({s:.4f}) translate({-AX} {-AY})">'
            f'{art}</g>'), AW * s, AH * s

def man(cx, ground_y, h_m):
    u = h_m * PX / 8.0   # figure built on an 8-heads canon
    top = ground_y - h_m * PX
    c = '#3B4048'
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

def vdim(x, y_top, y_bot, label, side='left'):
    tx = x - 14 if side == 'left' else x + 14
    anchor = 'end' if side == 'left' else 'start'
    mid = (y_top + y_bot) / 2
    return f'''<g stroke="#C0392B" stroke-width="3" fill="none">
  <line x1="{x}" y1="{y_top}" x2="{x}" y2="{y_bot}"/><line x1="{x-14}" y1="{y_top}" x2="{x+14}" y2="{y_top}"/><line x1="{x-14}" y1="{y_bot}" x2="{x+14}" y2="{y_bot}"/></g>
<text x="{tx}" y="{mid+12}" text-anchor="{anchor}" font-size="34" font-weight="700" fill="#C0392B">{label}</text>'''

def hdim(x0, x1, y, label):
    return f'''<g stroke="#C0392B" stroke-width="3"><line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}"/><line x1="{x0}" y1="{y-14}" x2="{x0}" y2="{y+14}"/><line x1="{x1}" y1="{y-14}" x2="{x1}" y2="{y+14}"/></g>
<text x="{(x0+x1)/2}" y="{y-18}" text-anchor="middle" font-size="34" font-weight="700" fill="#C0392B">{label}</text>'''

def grid(x0, x1, ground, top_m):
    g = []
    for i in range(0, int(top_m*2)+1):
        m = i / 2; y = ground - m*PX
        g.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#C9CDD3" stroke-width="{2 if i%2==0 else 1}" stroke-dasharray="{"" if i%2==0 else "8 8"}"/>')
        if i % 2 == 0: g.append(f'<text x="{x0+6}" y="{y-8}" font-size="26" fill="#7A808A">{m:.0f} m</text>')
    return '\n'.join(g)

W, H = 2600, int(3.0*PX) + 440
GROUND = H - 160
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Liberation Sans, Arial, sans-serif">',
       f'<rect width="{W}" height="{H}" fill="{BG}"/>',
       '<text x="60" y="90" font-size="56" font-weight="700" fill="#22262C">JE GOLDEN "1" — size check (to scale)</text>',
       f'<text x="60" y="145" font-size="32" fill="#4A5059">Emblem 3 ft ({H1*100:.0f} cm) high × {H1*AW/AH*100:.0f} cm wide  ·  man {MAN*100:.0f} cm (5 ft 10 in)  ·  grid lines every 50 cm</text>']

# Panel A: on the floor
ax0, ax1 = 60, 1180
out.append(grid(ax0, ax1, GROUND, 3.0))
out.append(f'<line x1="{ax0}" y1="{GROUND}" x2="{ax1}" y2="{GROUND}" stroke="#22262C" stroke-width="4"/>')
out.append(f'<text x="{(ax0+ax1)/2}" y="{GROUND+80}" text-anchor="middle" font-size="40" font-weight="700" fill="#22262C">A · Standing on the floor</text>')
mx = 430
out.append(man(mx, GROUND, MAN)); out.append(vdim(mx-150, GROUND-MAN*PX, GROUND, f'{MAN*100:.0f} cm'))
g, ew, eh = emblem(640, GROUND, H1); out.append(g)
out.append(vdim(640+ew+40, GROUND-eh, GROUND, f'3 ft ({H1*100:.0f} cm)', 'right'))
out.append(hdim(640, 640+ew, GROUND-eh-40, f'3 ft {H1*AW/AH/0.0254-36:.1f} in ({H1*AW/AH*100:.0f} cm)'))

# Panel B: on the car (side elevation, simplified)
bx0, bx1 = 1300, 2560
out.append(grid(bx0, bx1, GROUND, 3.0))
out.append(f'<line x1="{bx0}" y1="{GROUND}" x2="{bx1}" y2="{GROUND}" stroke="#22262C" stroke-width="4"/>')
out.append(f'<text x="{(bx0+bx1)/2}" y="{GROUND+80}" text-anchor="middle" font-size="40" font-weight="700" fill="#22262C">B · Mounted in the 190 SL on boxes</text>')
deck = GROUND - DECK*PX
cx0, cx1 = 1720, 2560   # rear half of the car
out.append(f'<path d="M{cx0},{deck} L{cx1-40},{deck} Q{cx1},{deck} {cx1},{deck+60} L{cx1},{GROUND-70} L{cx0},{GROUND-70} Z" fill="#B9BDC4" stroke="#8A9099" stroke-width="3"/>')
out.append(f'<circle cx="{cx1-260}" cy="{GROUND-0.32*PX}" r="{0.32*PX}" fill="#2B2F35"/><circle cx="{cx1-260}" cy="{GROUND-0.32*PX}" r="{0.18*PX}" fill="#B9BDC4"/>')
out.append(f'<text x="{cx0+20}" y="{deck+60}" font-size="28" fill="#3B4048">190 SL rear deck ≈ {DECK*100:.0f} cm</text>')
bt = deck - BOXES*PX; bxl = 1880; bw = 0.80*PX
for i, (dx, dy, w) in enumerate([(0, 0, bw), (bw*0.12, -BOXES*PX/2, bw*0.76)]):
    y = deck + dy - BOXES*PX/2
    out.append(f'<rect x="{bxl+dx}" y="{y}" width="{w}" height="{BOXES*PX/2}" fill="#E8DFC9" stroke="#B5A886" stroke-width="3"/>')
out.append(f'<text x="{bxl+bw+16}" y="{deck-BOXES*PX/2}" font-size="28" fill="#3B4048">boxes ≈ {BOXES*100:.0f} cm</text>')
g, ew, eh = emblem(bxl + bw/2 - ew/2, bt, H1); out.append(g)
mx2 = 1540
out.append(man(mx2, GROUND, MAN)); out.append(vdim(mx2-150, GROUND-MAN*PX, GROUND, f'{MAN*100:.0f} cm'))
top = DECK + BOXES + H1
ex = bxl + bw/2 + ew/2 + 40
out.append(vdim(ex, bt-eh, bt, f'3 ft ({H1*100:.0f} cm)', 'right'))
out.append(vdim(bx1-30, bt-eh, GROUND, '', 'left'))
out.append(f'<text x="{bx1-50}" y="{bt-eh-20}" text-anchor="end" font-size="34" font-weight="700" fill="#C0392B">top ≈ {top:.2f} m from ground</text>')
out.append('</svg>')
open(os.path.join(HERE, 'size-check.svg'), 'w').write('\n'.join(out))
print('ok', W, H)
