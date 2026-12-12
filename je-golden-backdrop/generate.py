from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
OUT="/home/user/website/je-golden-backdrop/"
F=TTFont("/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf")  # metric clone of Times New Roman
gs=F.getGlyphSet(); cmap=F.getBestCmap(); UPM=F["head"].unitsPerEm
CAP=F["OS/2"].sCapHeight/UPM
W,H=1000,2000; LEFT=140
def width(txt,fs,ls):  # advance width in mm incl. tracking between letters
    return sum(F["hmtx"][cmap[ord(c)]][0] for c in txt)*fs/UPM + ls*(len(txt)-1)
def fit_ls(txt,fs,target): return (target-width(txt,fs,0))/(len(txt)-1)
def outline(txt,x,base,fs,ls):
    p=SVGPathPen(gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip(".")); s=fs/UPM
    for c in txt:
        g=cmap[ord(c)]; gs[g].draw(TransformPen(p,(s,0,0,-s,x,base))); x+=F["hmtx"][g][0]*s+ls
    return p.getCommands(), x-ls
# sizes measured from the photo (panel 320 px = 1000 mm -> 1 px = 3.125 mm)
T1=dict(txt="JE GOLDEN", fs=78/CAP, base=480, target=740)
T2=dict(txt="1ST",        fs=56/CAP, base=480+240+56)
T3=dict(txt="ANNIVERSARY",fs=56/CAP, base=480+240+56+112, target=672)
T1["ls"]=fit_ls(T1["txt"],T1["fs"],T1["target"]); T3["ls"]=fit_ls(T3["txt"],T3["fs"],T3["target"]); T2["ls"]=T3["ls"]
LINE_Y=T3["base"]+100; LINE_W=260; LINE_T=4
REG_FS=32
def build(live):
    o=[f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}">',
       '  <title>JE GOLDEN 1st Anniversary backdrop - 1 x 2 m</title>',
       f'  <rect id="background" width="{W}" height="{H}" fill="#000000"/>','  <g id="text" fill="#FFFFFF">']
    for name,t in (("je-golden",T1),("1st",T2),("anniversary",T3)):
        if live:
            o.append(f'    <text id="{name}" x="{LEFT}" y="{t["base"]:.1f}" font-family="Times New Roman" font-size="{t["fs"]:.2f}" letter-spacing="{t["ls"]:.2f}">{t["txt"]}</text>')
            end=LEFT+width(t["txt"],t["fs"],t["ls"])
        else:
            d,end=outline(t["txt"],LEFT,t["base"],t["fs"],t["ls"]); o.append(f'    <path id="{name}" d="{d}"/>')
        if name=="je-golden": regx=end+8
    capt=T1["base"]-78
    if live: o.append(f'    <text id="registered" x="{regx:.1f}" y="{capt+REG_FS*0.72:.1f}" font-family="Times New Roman" font-size="{REG_FS}">®</text>')
    else:
        d,_=outline("®",regx,capt+REG_FS*0.72,REG_FS,0); o.append(f'    <path id="registered" d="{d}"/>')
    o.append(f'    <rect id="line" x="{LEFT}" y="{LINE_Y-LINE_T/2}" width="{LINE_W}" height="{LINE_T}"/>')
    o.append('  </g>\n</svg>\n'); return "\n".join(o)
open(OUT+"je-golden-backdrop-1x2m-live-text.svg","w").write(build(True))
open(OUT+"je-golden-backdrop-1x2m-outlined.svg","w").write(build(False))
print({k:round(v,1) for k,v in dict(fs1=T1["fs"],ls1=T1["ls"],fs3=T3["fs"],ls3=T3["ls"]).items()})
