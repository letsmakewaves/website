"""To-scale size check of the 3 ft "1" in the real car (Mercedes 190 SL), beside a 1.78 m man.
The car is the 190 SL scale drawing from getoutlines.com (CC), scaled by its 2400 mm wheelbase
(1 drawing px = 5.04 mm; the rear view checks out at 1740 mm wide on the same scale).
The "1" stands where the bottom box used to be: its base on the body line at the back seat
(~87 cm from the ground), with boxes stacked round it like a Christmas tree.
Writes size-check-car.svg; render with Playwright."""
import re, os, io, base64, sys
BOXES = '--no-boxes' not in sys.argv
REAR = '--no-rear' not in sys.argv
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
BP = '/tmp/claude-0/s/503859110521/scratchpad/bp/bp.png'   # getoutlines.com 190 SL drawing (873 x 881)
if not os.path.exists(BP):
    BP = os.path.join(HERE, 'mercedes-190sl-blueprint-getoutlines.png')
PX = 300                         # pixels per metre
BPM = 2400 / 476 / 1000          # metres per drawing pixel
K = BPM * PX                     # drawing px -> sheet px
BG = '#EEF0F2'
H1 = 0.9144                      # the "1": 3 ft
BASE = 0.87                      # base of the "1": body line at the back seat (measured on the drawing)
MAN = 1.78

src = open(os.path.join(HERE, '..', 'je-golden-1-ring-flat-silver.svg')).read()
art = re.search(r'<g id="artwork".*</g>\s*</svg>', src, re.S).group(0).rsplit('</svg>', 1)[0]
art = art.replace('fill="#000000"', f'fill="{BG}"').replace('stroke="#000000"', 'stroke="#8A9099"')
AX, AY, AW, AH = 108, 320.36, 583, 546.64

def emblem(cx, bottom_y, h_m):
    s = h_m * PX / AH
    return (f'<g transform="translate({cx - AW*s/2:.1f} {bottom_y - AH*s:.1f}) scale({s:.4f}) translate({-AX} {-AY})">'
            f'{art}</g>'), AW * s, AH * s

def car_png(box, ground_y):
    """Crop a view from the drawing, fill the body silver, lines dark, background transparent."""
    im = np.array(Image.open(BP).convert('L').crop(box))
    ink = im < 140
    body = ndimage.binary_fill_holes(ndimage.binary_closing(ink, iterations=1))
    rgba = np.zeros(im.shape + (4,), np.uint8)
    rgba[body] = (201, 207, 214, 255)
    a = np.clip((200 - im.astype(int)) * 2, 0, 255).astype(np.uint8)
    line = a > 0
    rgba[line, :3] = (62, 68, 76); rgba[line, 3] = np.maximum(rgba[line, 3], a[line])
    img = Image.fromarray(rgba, 'RGBA')
    img = img.resize((img.width * 3, img.height * 3), Image.LANCZOS)
    buf = io.BytesIO(); img.save(buf, 'PNG')
    w, h = (box[2] - box[0]) * K, (box[3] - box[1]) * K
    return base64.b64encode(buf.getvalue()).decode(), w, h, (ground_y - box[1]) * K

def man(cx, ground_y, h_m):
    u = h_m * PX / 8.0; top = ground_y - h_m * PX; c = '#3B4048'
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

RED = '#C0392B'
def lab(x, y, t, a='middle', s=32, w=700, c=RED):
    return (f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="{a}" font-size="{s}" font-weight="{w}" fill="{c}" '
            f'stroke="{BG}" stroke-width="8" paint-order="stroke">{t}</text>')
def vdim(x, y0, y1, t, side='right', s=32):
    tx, a = (x + 18, 'start') if side == 'right' else (x - 18, 'end')
    return (f'<g stroke="{RED}" stroke-width="3"><line x1="{x}" y1="{y0}" x2="{x}" y2="{y1}"/>'
            f'<line x1="{x-14}" y1="{y0}" x2="{x+14}" y2="{y0}"/><line x1="{x-14}" y1="{y1}" x2="{x+14}" y2="{y1}"/></g>'
            + lab(tx, (y0 + y1) / 2 + 11, t, a, s))
def hdim(x0, x1, y, t):
    return (f'<g stroke="{RED}" stroke-width="3"><line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}"/>'
            f'<line x1="{x0}" y1="{y-14}" x2="{x0}" y2="{y+14}"/><line x1="{x1}" y1="{y-14}" x2="{x1}" y2="{y+14}"/></g>'
            + lab((x0 + x1) / 2, y - 18, t))
def grid(x0, x1, ground, top_m):
    g = []
    for i in range(0, int(top_m * 2) + 1):
        m = i / 2; y = ground - m * PX
        g.append(f'<line x1="{x0}" y1="{y}" x2="{x1}" y2="{y}" stroke="#C9CDD3" stroke-width="{2 if i%2==0 else 1}" '
                 f'stroke-dasharray="{"" if i%2==0 else "8 8"}"/>')
        if i % 2 == 0: g.append(f'<text x="{x0+6}" y="{y-8}" font-size="26" fill="#7A808A">{m:.0f} m</text>')
    return '\n'.join(g)

def tree(cx, base_y, tiers):
    """Boxes stacked round the "1" like a Christmas tree (behind it). tiers: [(width m, height m), ...] bottom up."""
    out, y = [], base_y
    for w, h in tiers:
        W_, H_ = w * PX, h * PX; y -= H_
        n = max(1, round(w / 0.35))
        for i in range(n):
            bx = cx - W_/2 + i * W_/n
            out.append(f'<rect x="{bx:.1f}" y="{y:.1f}" width="{W_/n:.1f}" height="{H_:.1f}" fill="#EADFC6" stroke="#B9A57A" stroke-width="2"/>')
    return '\n'.join(out), base_y - y

TIERS = [(1.30, 0.22), (1.00, 0.22), (0.70, 0.22), (0.40, 0.22)]   # illustrative box stack, 88 cm high

W, H = 3300, int(2.5 * PX) + 420
GROUND = H - 150
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Liberation Sans, Arial, sans-serif">',
     f'<rect width="{W}" height="{H}" fill="{BG}"/>',
     '<text x="60" y="90" font-size="56" font-weight="700" fill="#22262C">JE GOLDEN "1" in the Mercedes 190 SL (to scale)</text>',
     f'<text x="60" y="145" font-size="32" fill="#4A5059">"1" 3 ft (91 cm) high × 3 ft {H1*AW/AH/0.0254-36:.1f} in ({H1*AW/AH*100:.0f} cm) wide · base on the body line at the back seat (≈ {BASE*100:.0f} cm) · man {MAN*100:.0f} cm · grid every 50 cm</text>']

# ---- Panel A: side view --------------------------------------------------------
ax0 = 60
side_box = (0, 0, 873, 241)
b64, cw, ch, gy = car_png(side_box, 237)
ax1 = ax0 + 720 + cw + 60
o.append(grid(ax0, ax1, GROUND, 2.5))
mx = ax0 + 330
o.append(man(mx, GROUND, MAN)); o.append(vdim(mx - 170, GROUND - MAN*PX, GROUND, f'{MAN*100:.0f} cm', 'left'))
carx = ax0 + 520
cx1 = carx + cw - 322 * K               # the back seat, just behind the door (drawing x ≈ 322); car drawn mirrored, front to the left
base_y = GROUND - BASE * PX
tr, th = tree(cx1, base_y, TIERS)
if BOXES: o.append(tr)
o.append(f'<image transform="translate({2*carx+cw:.1f} 0) scale(-1 1)" x="{carx:.1f}" y="{GROUND-gy:.1f}" width="{cw:.1f}" height="{ch:.1f}" href="data:image/png;base64,{b64}"/>')
g, ew, eh = emblem(cx1, base_y, H1); o.append(g)
top_y = base_y - eh
o.append(vdim(cx1 + ew/2 + 40, top_y, base_y, '3 ft (91 cm)', 'right'))
o.append(vdim(cx1 - ew/2 - 40, base_y, GROUND, f'≈ {BASE*100:.0f} cm', 'left'))
o.append(vdim(carx + cw + 30, top_y, GROUND, f'top ≈ {(BASE+H1):.2f} m', 'right'))
o.append(f'<line x1="{cx1-ew/2-60}" y1="{base_y}" x2="{cx1+ew/2+60}" y2="{base_y}" stroke="{RED}" stroke-width="3" stroke-dasharray="10 8"/>')
o.append(lab(cx1 - ew/2 - 70, base_y - 30, 'base of the "1"', 'end', 28, 700))
o.append(lab(cx1 - ew/2 - 70, base_y + 4, '(where the bottom box was)' if BOXES else '(on the body line at the back seat)', 'end', 24, 400))
if BOXES: o.append(lab(cx1 - 0.65*PX - 15, base_y - 0.48*PX, 'boxes round the "1"', 'end', 26, 700, '#7A6A45'))
if BOXES: o.append(lab(cx1 - 0.65*PX - 15, base_y - 0.48*PX + 30, '(like a Christmas tree)', 'end', 24, 400, '#7A6A45'))
o.append(f'<text x="{carx + cw*0.38:.1f}" y="{GROUND+45}" text-anchor="middle" font-size="26" fill="#4A5059">190 SL · 4.29 m long · 2.40 m wheelbase</text>')
o.append(f'<line x1="{ax0}" y1="{GROUND}" x2="{ax1}" y2="{GROUND}" stroke="#22262C" stroke-width="4"/>')
o.append(f'<text x="{(ax0+ax1)/2}" y="{GROUND+105}" text-anchor="middle" font-size="40" font-weight="700" fill="#22262C">{'A · Side view' if REAR else 'Side view'}</text>')

# ---- Panel B: rear view (does the emblem width fit across the car?) --------------------------
if REAR:
    bx0 = ax1 + 80
    rear_box = (30, 615, 402, 873)
    b64r, rw, rh, rgy = car_png(rear_box, 871)
    bx1 = min(W - 40, bx0 + rw + 420)
    o.append(grid(bx0, bx1, GROUND, 2.5))
    rx = bx0 + 200
    rcx = rx + (215 - rear_box[0]) * K
    tr2, _ = tree(rcx, base_y, TIERS)
    if BOXES: o.append(tr2)
    o.append(f'<image x="{rx:.1f}" y="{GROUND-rgy:.1f}" width="{rw:.1f}" height="{rh:.1f}" href="data:image/png;base64,{b64r}"/>')
    g2, ew2, eh2 = emblem(rcx, base_y, H1); o.append(g2)
    o.append(hdim(rcx - ew2/2, rcx + ew2/2, top_y - 30, f'{H1*AW/AH*100:.0f} cm'))
    o.append(lab(rcx, GROUND + 45, 'car 174 cm wide', 'middle', 26, 400, '#4A5059'))
    o.append(vdim(rx + rw + 30, top_y, GROUND, f'≈ {(BASE+H1):.2f} m', 'right'))
    o.append(f'<line x1="{bx0}" y1="{GROUND}" x2="{bx1}" y2="{GROUND}" stroke="#22262C" stroke-width="4"/>')
    o.append(f'<text x="{(bx0+bx1)/2}" y="{GROUND+105}" text-anchor="middle" font-size="40" font-weight="700" fill="#22262C">B · From the back</text>')
o.append('</svg>')
if not REAR:
    W2 = int(ax1 + 60)
    o[0] = o[0].replace(f'width="{W}"', f'width="{W2}"').replace(f'viewBox="0 0 {W} {H}"', f'viewBox="0 0 {W2} {H}"')
    o[1] = o[1].replace(f'width="{W}"', f'width="{W2}"')
open(os.path.join(HERE, 'size-check-car' + ('' if BOXES else '-no-boxes') + ('' if REAR else '-side-only') + '.svg'), 'w').write('\n'.join(o))
print('top of 1', BASE + H1)
