"""Put extruded 3D text on the blank chrome sign, warped to each panel's perspective.

Each text block is laid out flat in HTML (Playwright, transparent background),
extruded with stacked text-shadows, then warped onto the panel quad with a homography.
"""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image

HERE = Path(__file__).parent
SRC = HERE / 'sign-blank-chrome-v2.png'
OUT = HERE / (sys.argv[1] if len(sys.argv) > 1 else 'sign-one-year-in-motion.png')
TMP = Path('/tmp/claude-0/s/503859110521/signtmp'); TMP.mkdir(parents=True, exist_ok=True)

NAVY, NAVY_SIDE, BURG = '#0f1c36', '#050a16', '#6a1b27'

def extrude(depth, dx=-0.38, dy=1.0, c0=(34, 50, 82), c1=(4, 8, 18)):
    """Stacked text-shadows: a solid side wall from the face down to the base."""
    out = []
    for i in range(1, depth + 1):
        t = i / depth
        c = tuple(round(a + (b - a) * t) for a, b in zip(c0, c1))
        out.append(f'{dx*i:.2f}px {dy*i:.2f}px 0 rgb{c}')
    # soft contact shadow on the chrome behind the letters
    out.append(f'{dx*depth*1.6:.1f}px {dy*depth*1.6:.1f}px {depth*1.4:.0f}px rgba(0,0,0,.35)')
    return ','.join(out)

CSS = """
@font-face{font-family:Anton;src:url(%(f)s/anton-latin-400-normal.woff2)}
@font-face{font-family:Oswald;src:url(%(f)s/oswald-latin-700-normal.woff2);font-weight:700}
@font-face{font-family:Prida;src:url(%(f)s/Prida65.otf)}
*{margin:0;padding:0}
html,body{background:transparent}
.c{position:relative;width:%(w)dpx;height:%(h)dpx}
.t{position:absolute;white-space:nowrap;line-height:1}
.t .s,.t .f{position:absolute;left:0;top:0}
.t .f{-webkit-background-clip:text;background-clip:text;color:transparent}
""" % {'f': (HERE / 'fonts').as_uri(), 'w': 0, 'h': 0}

def block(text, x, y, font, size, face, side, depth, spacing=0, anchor='left', weight=400):
    """One 3D text item: a shadow layer (extrusion) and a face layer (gradient fill)."""
    st = f"font-family:{font};font-size:{size}px;letter-spacing:{spacing}px;font-weight:{weight}"
    tr = {'left': 'translateX(0)', 'center': 'translateX(-50%)', 'right': 'translateX(-100%)'}[anchor]
    return (f'<div class="t" style="left:{x}px;top:{y}px;{st};transform:{tr}">'
            f'<span style="visibility:hidden">{text}</span>'
            f'<span class="s" style="color:{side};text-shadow:{extrude(depth, c0=side_rgb(side,1.6), c1=side_rgb(side,.35))}">{text}</span>'
            f'<span class="f" style="background-image:{face}">{text}</span></div>')

def side_rgb(hexcol, k):
    h = hexcol.lstrip('#'); r, g, b = (int(h[i:i+2], 16) for i in (0, 2, 4))
    return tuple(min(255, round(v * k)) for v in (r, g, b))

def face(c_top, c_mid, c_bot):
    return f'linear-gradient(180deg,{c_top} 0%,{c_mid} 45%,{c_bot} 100%)'

NAVY_FACE = face('#3d5277', '#14213d', '#0a1428')
BURG_FACE = face('#a8414f', '#6a1b27', '#3e0d15')

# panels: flat size, destination quad (TL, TR, BR, BL) in sign pixels, and the text items
PANELS = [
    dict(name='upper', w=1100, h=170, quad=[(410, 448), (1478, 770), (1478, 924), (410, 604)], items=[
        block('ONE YEAR', 560, -4, 'Anton', 132, NAVY_FACE, NAVY, 13, spacing=8, anchor='center'),
    ]),
    dict(name='crown', w=720, h=120, quad=[(800, 372), (1172, 480), (1172, 552), (800, 444)], items=[
        block('JE GOLDEN', 360, 12, 'Prida', 80, BURG_FACE, BURG, 8, spacing=6, anchor='center'),
    ]),
    dict(name='lower_board', w=1100, h=230, quad=[(410, 642), (1478, 960), (1492, 1108), (402, 852)], items=[
        block('IN MOTION', 560, 8, 'Anton', 175, NAVY_FACE, NAVY, 16, spacing=10, anchor='center'),
    ]),
    dict(name='lightbox', w=1000, h=420, quad=[(712, 1352), (1258, 1450), (1260, 1655), (708, 1578)], items=[
        block('1ST YEAR ANNIVERSARY', 500, 66, 'Anton', 100, NAVY_FACE, NAVY, 11, spacing=3, anchor='center'),
        block('★ PARTY ★', 500, 226, 'Anton', 112, BURG_FACE, BURG, 12, spacing=10, anchor='center'),
    ]),
    dict(name='lower', w=1000, h=420, quad=[(708, 1702), (1268, 1805), (1280, 2008), (706, 1930)], items=[
        block('SUNDAY 27.12.2026 · 3PM', 500, 70, 'Oswald', 80, NAVY_FACE, NAVY, 10, spacing=2, anchor='center', weight=700),
        block('FOG ORIGINALS, LEKKI', 500, 222, 'Oswald', 80, NAVY_FACE, NAVY, 10, spacing=2, anchor='center', weight=700),
    ]),
]

RENDER = r"""
const {chromium}=require('playwright');
(async()=>{const jobs=JSON.parse(process.argv[2]);const b=await chromium.launch({args:['--allow-file-access-from-files']});
for(const j of jobs){const p=await b.newPage({viewport:{width:j.w,height:j.h},deviceScaleFactor:2});
await p.goto('file://'+j.html);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(150);
await p.screenshot({path:j.png,omitBackground:true});await p.close();}
await b.close();})();
"""

def main():
    jobs = []
    for P in PANELS:
        css = CSS.replace('width:0px;height:0px', f"width:{P['w']}px;height:{P['h']}px")
        html = f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body><div class='c'>{''.join(P['items'])}</div></body></html>"
        hp = TMP / f"{P['name']}.html"; hp.write_text(html)
        jobs.append(dict(w=P['w'], h=P['h'], html=str(hp), png=str(TMP / f"{P['name']}.png")))
    js = TMP / 'render.js'; js.write_text(RENDER)
    subprocess.run(['node', str(js), json.dumps(jobs)], check=True,
                   env={**os.environ, 'NODE_PATH': '/opt/node-tools/node_modules'})

    base = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
    H, W, _ = base.shape
    for P, j in zip(PANELS, jobs):
        flat = np.asarray(Image.open(j['png']).convert('RGBA')).astype(np.float32)
        fh, fw = flat.shape[:2]
        src = np.float32([[0, 0], [fw, 0], [fw, fh], [0, fh]])
        M = cv2.getPerspectiveTransform(src, np.float32(P['quad']))
        warped = cv2.warpPerspective(flat, M, (W, H), flags=cv2.INTER_CUBIC, borderValue=(0, 0, 0, 0))
        a = np.clip(warped[..., 3:4] / 255.0, 0, 1)
        base = base * (1 - a) + warped[..., :3] * a
    # light film grain so the type sits in the photo
    rng = np.random.default_rng(1)
    base += rng.normal(0, 2.2, base.shape[:2])[..., None]
    Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).save(OUT)
    print('saved', OUT)

if __name__ == '__main__':
    main()
