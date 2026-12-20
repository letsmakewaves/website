"""Story (9:16) layout: header + the event details as a large centred block in the open backdrop above the
glasses, the activities line at the bottom right. Temple prints are done before by typeset.py (PART=temples).
usage: [TEXT=dark] python3 story_layout.py extended.png out.png"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PRIDA = '/home/user/website/je-golden-door/font/Prida65.otf'
CINZEL = '/root/.fonts/Cinzel.ttf'
INTER = '/usr/share/fonts/opentype/inter/Inter-{}.otf'
IVORY = (242, 236, 228)
INK = (40, 36, 34) if os.environ.get('TEXT') == 'dark' else IVORY

im = Image.open(sys.argv[1]).convert('RGBA'); W, H = im.size
f = lambda v: v * H                                 # fraction of height -> px

def text_layer(text, font, track=0.0, fill=(255, 255, 255, 255)):
    size = font.size; pad = size
    w = int(sum(font.getlength(c) for c in text) + track * size * (len(text) - 1) + 2 * pad)
    lay = Image.new('RGBA', (w, int(size * 2.2)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x = pad
    for c in text:
        d.text((x, size * 0.4), c, font=font, fill=fill); x += font.getlength(c) + track * size
    return lay.crop(lay.getbbox())
def fit(path, text, target, track):
    fo = ImageFont.truetype(path, 200); w = text_layer(text, fo, track).width
    return ImageFont.truetype(path, int(200 * target / w))
def put(lay, cx, cy):
    im.alpha_composite(lay, (int(round(cx - lay.width / 2)), int(round(cy - lay.height / 2))))
def rule(cx, cy, length, a=200):
    ImageDraw.Draw(im).line([(cx - length / 2, cy), (cx + length / 2, cy)], fill=INK + (a,), width=max(2, int(W * 0.0012)))

# ---------- header ----------
HY = float(os.environ.get('HY', 0.152))
je = text_layer('JE GOLDEN', fit(PRIDA, 'JE GOLDEN', W * 0.58, 0.06), 0.06, INK + (255,))
put(je, W / 2, f(HY))
cz = ImageFont.truetype(CINZEL, int(W * 0.024)); cz.set_variation_by_axes([400])
ann = text_layer('1ST  ANNIVERSARY', cz, 0.42, INK + (235,))
ay = f(HY) + je.height / 2 + W * 0.046
put(ann, W / 2, ay)
g, ln = W * 0.024, W * 0.075
for s in (-1, 1):
    rule(W / 2 + s * (ann.width / 2 + g + ln / 2), ay, ln)

# ---------- event details: the main information, large and centred ----------
DY = float(os.environ.get('DY', 0.262))
# the flyer's own wording, unchanged: only its position and size differ
date = text_layer('SUN. 27 DEC 2026', fit(INTER.format('Medium'), 'SUN. 27 DEC 2026', W * 0.56, 0.05), 0.05, INK + (250,))
t3 = text_layer('3PM', ImageFont.truetype(INTER.format('SemiBold'), int(W * 0.050)), 0.05, INK + (250,))
ven = text_layer('FOG ORIGINALS', ImageFont.truetype(INTER.format('Bold'), int(W * 0.040)), 0.015, INK + (250,))
adr = text_layer('15A ADMIRALTY WAY, LEKKI PHASE 1', fit(INTER.format('Regular'), '15A ADMIRALTY WAY, LEKKI PHASE 1', W * 0.66, 0.015), 0.015, INK + (235,))
gap = W * 0.034
y = f(DY)
put(date, W / 2, y)
y += date.height / 2 + gap + t3.height / 2; put(t3, W / 2, y)
y += t3.height / 2 + gap * 1.15; rule(W / 2, y, W * 0.10, 170)
y += gap * 1.15 + ven.height / 2; put(ven, W / 2, y)
y += ven.height / 2 + gap * 0.75 + adr.height / 2; put(adr, W / 2, y)
print('details block %.3f-%.3f of height' % ((f(DY) - date.height / 2) / H, (y + adr.height / 2) / H))

# ---------- activities: bottom right on the clear backdrop ----------
FY = float(os.environ.get('FY', 0.822))
fs = ImageFont.truetype(INTER.format('Regular'), int(W * 0.019))
l1 = text_layer('MUSIC  •  FASHION  •  FOOD  •  DRINKS', fs, 0.32, INK + (225,))
l2 = text_layer('EVERYONE IS WELCOME!', fs, 0.32, INK + (225,))
oy = text_layer('ONE YEAR IN MOTION.', ImageFont.truetype(INTER.format('SemiBold'), int(W * 0.0275)), 0.5, INK + (240,))
FX = W - W * 0.063 - max(l1.width, oy.width) / 2
put(oy, FX, f(FY) - W * 0.075); put(l1, FX, f(FY)); put(l2, FX, f(FY) + l1.height * 2.3)
print('footer ends %.3f of height' % ((f(FY) + l1.height * 2.3 + l2.height / 2) / H))
im.convert('RGB').save(sys.argv[2])
