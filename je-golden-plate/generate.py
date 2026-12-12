from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
OUT="/home/user/website/je-golden-plate/"
F=TTFont("font/Prida65.otf")
gs=F.getGlyphSet(); cmap=F.getBestCmap(); UPM=F["head"].unitsPerEm
print(F["name"].getDebugName(1), F["name"].getDebugName(2), UPM)
TXT="JE GOLDEN"; W,H=305,152; R=8   # 12 x 6 in plate, mm
LS_EM=0.06                           # letter spacing, in em
def run(fs):
    s=fs/UPM; x=0; out=[]
    for c in TXT:
        g=cmap[ord(c)]; out.append((g,x)); x+=F["hmtx"][g][0]*s+LS_EM*fs
    return out, x-LS_EM*fs
# ink bounds at 1000 units to size it: target ink width 82% of plate
bp=BoundsPen(gs); g0,_=run(UPM)
for g,x in g0: gs[g].draw(TransformPen(bp,(1,0,0,1,x,0)))
xmin,ymin,xmax,ymax=bp.bounds
fs=UPM*(W*0.82)/(xmax-xmin); s=fs/UPM
inkw=(xmax-xmin)*s; inkh=(ymax-ymin)*s
x0=(W-inkw)/2 - xmin*s; base=H/2 + inkh/2 + ymin*s
p=SVGPathPen(gs, ntos=lambda v: f"{v:.3f}".rstrip("0").rstrip("."))
for g,x in run(fs)[0]: gs[g].draw(TransformPen(p,(s,0,0,-s,x0+x,base)))
def doc(body):
    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">
  <title>JE GOLDEN plate - 305 x 152 mm</title>
  <rect id="plate" width="{W}" height="{H}" rx="{R}" fill="#000000"/>
{body}
</svg>
'''
open(OUT+"je-golden-plate-outlined.svg","w").write(doc(f'  <path id="je-golden" fill="#FFFFFF" d="{p.getCommands()}"/>'))
open(OUT+"je-golden-plate-live-text.svg","w").write(doc(
 f'  <text id="je-golden" x="{x0:.3f}" y="{base:.3f}" font-family="Prida65" font-size="{fs:.3f}" letter-spacing="{LS_EM*fs:.3f}" fill="#FFFFFF">{TXT}</text>'))
print(f"font size {fs:.1f} mm, letter height {inkh:.1f} mm, text width {inkw:.1f} mm")
