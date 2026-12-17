"""Arrange two copies of the transparent cutout like the layout reference.
Usage: python3 layout.py cutout.png src_scale out.png rear_view_cutout.png
src_scale: pixel scale of the given cutout relative to the 1974x768 original (1 or 4)."""
import sys, math, numpy as np
from PIL import Image, ImageFilter
SRC, K, OUT = sys.argv[1], float(sys.argv[2]), sys.argv[3]
W, H = 2160, 2880
cut = Image.open(SRC).convert('RGBA')
if K >= 4:  # choke the edge ~2 source px to drop the light fringe left by the white background
    cut.putalpha(cut.getchannel('A').filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1)))

# --- backdrop: warm grey, light diagonal band, darker corners
yy, xx = np.mgrid[0:H, 0:W].astype(float)
u, v = xx / W, yy / H
d = (v - (0.62 - 0.35 * u))                     # signed distance to a band rising to the right
band = np.exp(-(d / 0.26) ** 2)
vig = np.clip(1 - 0.9 * (((u - .45) / .9) ** 2 + ((v - .55) / .8) ** 2), 0, 1)
base = np.array([92, 80, 76.]); hi = np.array([208, 197, 189.])
t = np.clip(0.25 + 0.75 * band, 0, 1) * (0.55 + 0.45 * vig)
bg = base + (hi - base) * t[..., None]
canvas = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')

def place(anchor_src, scale, angle, anchor_dst, keep=None, img=None, k=None):
    """Scale the cutout, rotate it by angle (deg, PIL ccw), so anchor_src lands on anchor_dst."""
    cut_, K_ = (img, k) if img is not None else (cut, K)
    s = scale / K_
    src = cut_
    if keep:  # keep = list of rectangles to drop
        src = cut_.copy(); al = np.asarray(src.getchannel('A')).astype(float)
        yy_, xx_ = np.mgrid[0:cut_.height, 0:cut_.width] / K_
        f = np.ones_like(al)
        for x0, y0, x1, y1 in keep:  # drop these rectangles (original-cutout pixels), feathered
            f *= 1 - np.clip((xx_ - x0) / 6, 0, 1) * np.clip((x1 - xx_) / 6, 0, 1) * np.clip((yy_ - y0) / 6, 0, 1) * np.clip((y1 - yy_) / 6, 0, 1)
        src.putalpha(Image.fromarray((al * f).astype(np.uint8)))
    im = src.resize((round(cut_.width * s), round(cut_.height * s)), Image.LANCZOS)
    ax, ay = anchor_src[0] * scale, anchor_src[1] * scale
    cx, cy = im.width / 2, im.height / 2
    rot = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    a = math.radians(angle)
    dx, dy = ax - cx, ay - cy
    rx = dx * math.cos(a) + dy * math.sin(a)
    ry = -dx * math.sin(a) + dy * math.cos(a)
    px = anchor_dst[0] - (rot.width / 2 + rx)
    py = anchor_dst[1] - (rot.height / 2 + ry)
    return rot, (round(px), round(py))

def shadow(layer, pos, off, blur, op):
    al = layer.getchannel('A').filter(ImageFilter.GaussianBlur(blur))
    sh = Image.new('RGBA', layer.size, (35, 28, 26, 0)); sh.putalpha(al.point(lambda p: int(p * op)))
    canvas.alpha_composite(sh, (pos[0] + off[0], pos[1] + off[1]))

# anchors in original-cutout pixels: near hinge joint (top pair), far hinge joint (bottom pair)
NEAR_HINGE = (1262, 478)
FAR_HINGE = (175, 215)
# Placement measured from target-layout.png (1760 wide, x1.227 to this canvas); both copies show the crystal (outer) temple.
R = 2160 / 1760
INNER = Image.open(sys.argv[4]).convert('RGBA') if len(sys.argv) > 4 else None   # rear view: inner temple, no crystals
INNER_START = (470, 1024)   # temple start (centre line) in the rear-view cutout; temple 186 px thick, 25 deg
P = [dict(src=NEAR_HINGE, scale=172 * R / 81, angle=-4.5, dst=(740 * R, 931 * R), keep=[(0, 0, 1150, 300)]),   # top: outer temple, crystals
     dict(src=INNER_START, scale=187 * R / 186, angle=-4.0, dst=(355 * R - 100, 1614 * R), img=INNER, k=1)]          # bottom: inner temple
layers = [place(p['src'], p['scale'], p['angle'], p['dst'], p.get('keep'), p.get('img'), p.get('k')) for p in P]
import os
if os.environ.get('DUMP'):
    for i, (l, pos) in enumerate(layers):
        c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); c.alpha_composite(l, pos); c.save(os.environ['DUMP'] + f'_{i}.png')
for l, pos in layers: shadow(l, pos, (30, 80), 55, 0.14)   # soft ambient shadow, light from upper left
for l, pos in layers: shadow(l, pos, (8, 22), 14, 0.22)   # subtle contact shadow: just resting on the surface
for l, pos in layers: canvas.alpha_composite(l, pos)
canvas.convert('RGB').save(OUT)
print('saved', OUT)
