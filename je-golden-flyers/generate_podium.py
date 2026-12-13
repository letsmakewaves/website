"""Flyer 4 - 'Golden Podium': 3D '1' with ANNIVERSARY ribbon, podium, sparkles. 1080 x 1350.
Fonts: Great Vibes (script), Prida65 (wordmark/ribbon), Times New Roman (details)."""
import os, random, math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
HERE=os.path.dirname(os.path.abspath(__file__))
W,H=1080,1350
F=TTFont("/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf")  # = Times New Roman Bold Italic
gs=F.getGlyphSet(); g=gs[F.getBestCmap()[ord("1")]]
bp=BoundsPen(gs); g.draw(bp); x0,y0,x1,y1=bp.bounds
TOP,BOT=330,880; S=(BOT-TOP)/(y1-y0); CX=545
tx=CX-(x0+x1)/2*S; ty=BOT+y0*S
p=SVGPathPen(gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip(".")); g.draw(TransformPen(p,(S,0,0,-S,tx,ty)))
ONE=p.getCommands()
GOLD1,GOLD2,GOLD3="#F6E2A6","#D9AE5B","#9C6E2A"
rnd=random.Random(27)
def sparkles():
    out=[]
    for _ in range(150):
        a=rnd.uniform(0,2*math.pi); r=rnd.uniform(240,470)**1
        x=CX+math.cos(a)*r*1.05; y=600+math.sin(a)*r*0.95
        if not (0<x<W and 120<y<980): continue
        rr=rnd.choice([1,1,1.3,1.6,2,2.5,3.5]); op=rnd.uniform(0.35,1)
        f=' filter="url(#glow)"' if rr>2.4 else ''
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rr}" fill="{GOLD1}" opacity="{op:.2f}"{f}/>')
    for x,y,r in ((270,560,95),(820,520,80),(860,840,110),(250,880,70),(760,330,55)):
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{GOLD2}" opacity="0.10" filter="url(#bokeh)"/>')
    return "\n".join(out)
def star(x,y,s):
    return (f'<path fill="#FFF6D8" filter="url(#glow)" d="M {x} {y-s} Q {x+s*0.12} {y-s*0.12} {x+s} {y} '
            f'Q {x+s*0.12} {y+s*0.12} {x} {y+s} Q {x-s*0.12} {y+s*0.12} {x-s} {y} Q {x-s*0.12} {y-s*0.12} {x} {y-s} Z"/>')
# ribbon centre curve (lower-left to upper-right, over the 1)
RIB="M 300 735 C 450 720 620 640 805 560"
def off(d,dy):  # shift a path vertically
    import re
    nums=re.findall(r"-?\d+\.?\d*",d); parts=[]
    it=iter(nums)
    return d  # unused helper
ribbon_front=("M 300 693 C 450 678 620 598 805 518 L 805 602 C 620 682 450 762 300 777 Z")
tail_left="M 300 693 L 300 777 L 228 838 L 252 790 L 196 772 Z"
fold_left="M 300 693 L 300 777 L 330 760 L 330 690 Z"
tail_right="M 805 518 L 805 602 L 850 560 L 845 500 Z"
svg=f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<title>JE GOLDEN 1st Anniversary - Golden Podium</title>
<defs>
  <radialGradient id="bg" cx="50%" cy="45%" r="75%"><stop offset="0" stop-color="#5B0F1D"/><stop offset="0.55" stop-color="#330810"/><stop offset="1" stop-color="#140306"/></radialGradient>
  <linearGradient id="beam" x1="0" y1="0" x2="1" y2="1"><stop offset="0.35" stop-color="#C2384F" stop-opacity="0"/><stop offset="0.5" stop-color="#C2384F" stop-opacity="0.18"/><stop offset="0.65" stop-color="#C2384F" stop-opacity="0"/></linearGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{GOLD1}"/><stop offset="0.45" stop-color="{GOLD2}"/><stop offset="0.7" stop-color="{GOLD3}"/><stop offset="1" stop-color="{GOLD1}"/></linearGradient>
  <linearGradient id="face" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#B0283F"/><stop offset="0.5" stop-color="#7E1526"/><stop offset="1" stop-color="#4E0914"/></linearGradient>
  <linearGradient id="satin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#C99A4A"/><stop offset="0.35" stop-color="#F8E6AE"/><stop offset="0.55" stop-color="#D9AE5B"/><stop offset="1" stop-color="#9C6E2A"/></linearGradient>
  <linearGradient id="podium" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#3A0811"/><stop offset="0.5" stop-color="#7E1526"/><stop offset="1" stop-color="#3A0811"/></linearGradient>
  <radialGradient id="spot" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#FFE9B0" stop-opacity="0.95"/><stop offset="0.35" stop-color="{GOLD2}" stop-opacity="0.45"/><stop offset="1" stop-color="{GOLD2}" stop-opacity="0"/></radialGradient>
  <filter id="glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="bokeh" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
  <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter>
  <path id="ribbon-path" d="{RIB}"/>
</defs>
<rect id="background" width="{W}" height="{H}" fill="url(#bg)"/>
<rect id="light-beam" width="{W}" height="{H}" fill="url(#beam)"/>
<g id="sparkles">{sparkles()}</g>
<text id="celebrating" x="540" y="245" font-family="Great Vibes" font-size="118" fill="url(#gold)" text-anchor="middle">Celebrating</text>
<g id="podium">
  <ellipse cx="{CX}" cy="935" rx="300" ry="44" fill="#000" opacity="0.55" filter="url(#soft)"/>
  <path d="M 285 905 L 285 935 A 260 40 0 0 0 805 935 L 805 905 Z" fill="url(#podium)"/>
  <ellipse cx="{CX}" cy="905" rx="260" ry="40" fill="#6A1221" stroke="url(#gold)" stroke-width="3"/>
  <path d="M 335 880 L 335 900 A 210 30 0 0 0 755 900 L 755 880 Z" fill="url(#podium)"/>
  <ellipse cx="{CX}" cy="880" rx="210" ry="30" fill="#7E1526" stroke="url(#gold)" stroke-width="2.5"/>
  <ellipse cx="{CX}" cy="882" rx="160" ry="26" fill="url(#spot)"/>
</g>
<g id="ribbon-back">
  <path d="{tail_left}" fill="#8E6224" stroke="#F6E2A6" stroke-width="2"/>
  <path d="{tail_right}" fill="#7A5220" stroke="#F6E2A6" stroke-width="2"/>
</g>
<g id="number-one">
  {''.join(f'<path d="{ONE}" transform="translate({k*0.9:.1f} {k*0.9:.1f})" fill="#2A050C"/>' for k in range(14,0,-1))}
  <path d="{ONE}" fill="url(#face)" stroke="url(#gold)" stroke-width="9" stroke-linejoin="round" paint-order="stroke"/>
  <path d="{ONE}" fill="none" stroke="#F6E2A6" stroke-opacity="0.5" stroke-width="1.5" transform="translate(-3 -3)"/>
</g>
{star(612,335,16)}
<text id="st" x="745" y="440" font-family="Great Vibes" font-size="120" fill="url(#gold)">st</text>
<g id="ribbon-front">
  <path d="{fold_left}" fill="#6E4A1C"/>
  <path d="{ribbon_front}" fill="url(#satin)"/>
  <path d="M 300 701 C 450 686 620 606 805 526" fill="none" stroke="#FFF3CF" stroke-width="2"/>
  <path d="M 300 769 C 450 754 620 674 805 594" fill="none" stroke="#FFF3CF" stroke-width="2"/>
  <text font-family="Times New Roman" font-weight="700" font-size="50" fill="#5B0F1D" letter-spacing="5" dy="17"><textPath xlink:href="#ribbon-path" href="#ribbon-path" startOffset="50%" text-anchor="middle">ANNIVERSARY</textPath></text>
</g>
<g id="footer" text-anchor="middle">
  <rect x="330" y="1033" width="150" height="1.5" fill="{GOLD2}"/><rect x="600" y="1033" width="150" height="1.5" fill="{GOLD2}"/>
  <text x="540" y="1046" font-family="Times New Roman" font-size="36" fill="#FFFFFF" letter-spacing="4">OF</text>
  <text x="540" y="1122" font-family="Prida65" font-size="70" fill="#FFFFFF" letter-spacing="10">JE GOLDEN</text>
  <text x="540" y="1180" font-family="Times New Roman" font-style="italic" font-size="36" fill="{GOLD2}">A year of gold, gratitude and good company.</text>
  <text x="540" y="1236" font-family="Times New Roman" font-size="27" fill="#FFFFFF" letter-spacing="4">SUNDAY, 27TH DECEMBER  ·  3:00 PM</text>
  <text x="540" y="1276" font-family="Times New Roman" font-size="27" fill="#FFFFFF" letter-spacing="4">FOG ORIGINALS, LEKKI, LAGOS</text>
</g>
</svg>
'''
open(os.path.join(HERE,"flyer-4-golden-podium.svg"),"w").write(svg)
