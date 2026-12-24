"""JE GOLDEN wordmark (real Prida65) engraved in the concrete above the glasses + Christmas message printed on the card.
Output is 2x the photo so the small text is crisp. usage: add_text.py in.png out.png [headline option 1-8]"""
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
PRIDA = HERE + '/../je-golden-door/font/Prida65.otf'; ITAL = HERE + '/fonts/CormorantGaramond-Italic.ttf'
K, SS = 2, 4                                     # output scale, text supersampling
src = Image.open(sys.argv[1]).convert('RGB'); W, H = src.width*K, src.height*K
im = np.asarray(src.resize((W, H), Image.LANCZOS)).astype(np.float32)
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
CX = 433.5                                       # centre of the glasses (and of the bow knot)

def line(text, font, size, cx, base, track=0., wght=None, width=None):
    """one centred line -> coverage mask at output size. units = photo px. optical centring on the ink."""
    q = K*SS
    def mk(sz):
        f = ImageFont.truetype(font, sz*q)
        if wght: f.set_variation_by_axes([wght])
        return f
    def xs(f, sz):
        if not track: return [(0, text)]
        return [(f.getlength(text[:i+1]) - f.getlength(text[i]) + i*track*sz*q, ch) for i, ch in enumerate(text)]
    def ink(f, sz):
        b = [(x+f.getbbox(c, anchor='ls')[0], x+f.getbbox(c, anchor='ls')[2]) for x, c in xs(f, sz) if c.strip()]
        return min(a for a, _ in b), max(b_ for _, b_ in b)
    f = mk(size)
    if width: a, b = ink(f, size); size *= width*q/(b-a); f = mk(size)
    a, b = ink(f, size); x0 = cx*q - (a+b)/2
    top, bot = int((base-size*1.7)*K), int((base+size*1.1)*K)
    m = Image.new('L', (W*SS, (bot-top)*SS), 0); d = ImageDraw.Draw(m)
    for x, c in xs(f, size): d.text((x0+x, base*q-top*SS), c, font=f, fill=255, anchor='ls')
    full = np.zeros((H, W), np.float32)
    full[top:bot] = np.asarray(m.resize((W, bot-top), Image.BOX), np.float32)/255
    ys, xx = np.where(full > .5); print(f'{text!r}: size {size:.1f}  x {xx.min()/K:.1f}-{xx.max()/K:.1f}  y {ys.min()/K:.1f}-{ys.max()/K:.1f}')
    return full

# ---------- wordmark, engraved: light comes from the top left (same as the glasses' shadow)
m = G(line('JE GOLDEN', PRIDA, 50, CX, 186, track=.06, width=300), .6)
def shift(a, dx, dy): return cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (W, H))
inner = m*np.clip(1 - G(shift(m, 3.6, 4.2), 1.6), 0, 1)         # shadow cast into the groove by its top-left wall
lit = np.clip(G(shift(m, 1.6, 1.9), .8) - m, 0, 1)              # bottom-right lip catching light
ao = np.clip(G(m, 3.5) - m, 0, 1)                               # slight dirt/softening round the edge
rough = im/np.maximum(G(im, 14), 1)                             # concrete grain, a little stronger in the groove
g = im*(1 - m[..., None]*(1 - .60*rough**.5))
g *= 1 - .62*inner[..., None]; g *= 1 - .10*ao[..., None]
g += lit[..., None]*np.float32([66, 65, 62])*np.clip(rough, .7, 1.3)
im = g

# ---------- card message, printed: ink multiplies the paper so the paper texture shows through
INK = np.float32([44, 40, 40])/255
def ink(mask, col, a=.96):
    global im
    k = (G(mask, .45)*a)[..., None]; im = im*(1-k) + im*(col+.02)*k
CARD = 432
# headline options: font, body font, body size, body weight
OPT = {1: ('PinyonScript-Regular', ITAL, 21, 600), 2: ('ImperialScript-Regular', ITAL, 21, 600),
       3: ('Italianno-Regular', ITAL, 21, 600), 4: ('WindSong-Medium', ITAL, 21, 600),
       5: ('HerrVonMuellerhoff-Regular', ITAL, 21, 600), 6: ('MonsieurLaDoulaise-Regular', ITAL, 21, 600),
       7: ('BodoniModa-Italic', HERE + '/fonts/BodoniModa-Italic.ttf', 16.5, None),
       8: ('InstrumentSerif-Italic', HERE + '/fonts/InstrumentSerif-Italic.ttf', 20.5, None)}
name, body, bs, bw = OPT[int(sys.argv[3]) if len(sys.argv) > 3 else 4]
hf = f'{HERE}/fonts/{name}.ttf'
# fit the headline's ink inside a box on the card (max 370 wide, 74 tall, serifs smaller), centred at y=538
b = ImageFont.truetype(hf, 1000).getbbox('Merry Christmas', anchor='ls')
serif = int(sys.argv[3]) > 6 if len(sys.argv) > 3 else False
size = 1000*min((345 if serif else 370)/(b[2]-b[0]), 74/(b[3]-b[1]))
ink(line('Merry Christmas', hf, size, CARD, 538 - (b[1]+b[3])/2*size/1000), INK)
ink(line('Thank you for seeing the world with us.', body, bs, CARD, 598, wght=bw, track=.01), INK)
ink(line('— JE GOLDEN', PRIDA, 14.5, CARD, 632, track=.10), INK)
Image.fromarray(np.clip(im+.5, 0, 255).astype(np.uint8)).save(sys.argv[2])
