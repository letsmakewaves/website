"""Builds three JE GOLDEN 1-year anniversary flyers (1080 x 1350, Instagram portrait).
Fonts: Prida65 (wordmark) and Times New Roman (everything else)."""
import re, os
HERE=os.path.dirname(os.path.abspath(__file__))
EMB=open(os.path.join(HERE,"../je-golden-1-ring/je-golden-1-ring-flat-silver.svg")).read()
# inner artwork of the emblem, in its own coordinates (bbox ~ x 207..793, y 66..600)
INNER=EMB.split('<g id="artwork" transform="translate(-100 267)">',1)[1].rsplit("</g>",1)[0]
def emblem(cx,top,width,one="#C9CCD1",ring="#A7ABB2",bg="#000000"):
    k=width/586; body=INNER.replace("#C9CCD1","@ONE").replace("#A7ABB2","@RING").replace("#000000","@BG")
    body=body.replace("@ONE",one).replace("@RING",ring).replace("@BG",bg)
    return f'<g id="emblem" transform="translate({cx-500*k:.2f} {top-66*k:.2f}) scale({k:.4f})">{body}</g>'
W,H=1080,1350
SERIF='font-family="Times New Roman"'; WORD='font-family="Prida65"'
def t(x,y,txt,size,fill,anchor="middle",ls=0,font=SERIF,extra=""):
    # letter-spacing adds space after the last letter too; shift centred text to compensate
    dx = -ls/2 if anchor=="middle" else 0
    return f'<text x="{x+dx:.1f}" y="{y}" {font} font-size="{size}" fill="{fill}" text-anchor="{anchor}" letter-spacing="{ls}" {extra}>{txt}</text>'
def doc(name,body):
    open(os.path.join(HERE,name),"w").write(f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
{body}
</svg>
''')
DATE="SUNDAY · 27TH DECEMBER"; TIME="3:00 PM"; VENUE="FOG ORIGINALS · LEKKI, LAGOS"

# 1 — NOIR & SILVER: the emblem as hero, on black
SIL="#C9CCD1"; SIL2="#8E939A"
doc("flyer-1-noir-silver.svg","\n".join([
 f'<rect id="background" width="{W}" height="{H}" fill="#000000"/>',
 t(540,150,"JE GOLDEN",64,SIL,ls=10,font=WORD),
 t(540,205,"ONE YEAR ANNIVERSARY",26,SIL2,ls=9),
 emblem(540,265,560),
 t(540,935,"Celebrating one golden year",50,SIL,extra='font-style="italic"'),
 t(540,990,"of craft, culture and the people who made it shine.",30,SIL2,extra='font-style="italic"'),
 f'<rect x="490" y="1040" width="100" height="2" fill="{SIL2}"/>',
 t(540,1110,DATE,30,SIL,ls=6),
 t(540,1160,TIME,30,SIL,ls=6),
 t(540,1210,VENUE,30,SIL,ls=6),
]))

# 2 — BURGUNDY VELVET: classic invitation, framed
BUR="#6E1423"; CRM="#EFE7D6"; CRM2="#CDBFA3"
doc("flyer-2-burgundy-velvet.svg","\n".join([
 f'<rect id="background" width="{W}" height="{H}" fill="{BUR}"/>',
 f'<rect x="40" y="40" width="{W-80}" height="{H-80}" fill="none" stroke="{CRM2}" stroke-width="2"/>',
 f'<rect x="54" y="54" width="{W-108}" height="{H-108}" fill="none" stroke="{CRM2}" stroke-width="1"/>',
 t(540,160,"YOU ARE INVITED",24,CRM2,ls=12),
 t(540,265,"JE GOLDEN",80,CRM,ls=12,font=WORD),
 emblem(540,330,430,one=CRM,ring=CRM2,bg=BUR),
 t(540,830,"One Year Anniversary",72,CRM,extra='font-style="italic"'),
 t(540,900,"Celebrating 365 days of quiet luxury,",32,CRM2,extra='font-style="italic"'),
 t(540,945,"and every one of you who made it golden.",32,CRM2,extra='font-style="italic"'),
 *[s for i,(lab,val) in enumerate((("DATE","Sunday, 27th December"),("TIME","3:00 PM"),("VENUE","FOG Originals, Lekki, Lagos"))) for s in (
   t(540,1040+i*80,lab,18,CRM2,ls=8), t(540,1072+i*80,val,32,CRM,ls=1))],
]))

# 3 — CREAM EDITORIAL: gift-box cream with the car's burgundy livery swoosh
CRB="#E9E1CF"; INK="#141414"; BU2="#7A1E2B"
swoosh=(f'<path id="stripe-1" fill="{BU2}" d="M 600 0 C 720 150 880 250 1080 290 L 1080 360 C 850 320 680 200 540 0 Z"/>'
        f'<path id="stripe-2" fill="{BU2}" opacity="0.6" d="M 790 0 C 870 90 960 140 1080 165 L 1080 200 C 940 175 840 115 755 0 Z"/>'
        f'<path id="stripe-3" fill="{BU2}" d="M 0 1290 C 160 1300 300 1325 380 1350 L 300 1350 C 220 1330 120 1315 0 1310 Z"/>')
doc("flyer-3-cream-editorial.svg","\n".join([
 f'<rect id="background" width="{W}" height="{H}" fill="{CRB}"/>',
 swoosh,
 t(90,150,"JE GOLDEN",54,INK,anchor="start",ls=8,font=WORD),
 f'<rect x="90" y="185" width="70" height="3" fill="{BU2}"/>',
 f'<text x="70" y="760" {SERIF} font-size="640" font-weight="700" font-style="italic" fill="{INK}">1</text>',
 t(400,520,"Year",120,INK,anchor="start",extra='font-style="italic"'),
 t(400,610,"ANNIVERSARY",42,BU2,anchor="start",ls=8),
 t(90,880,"Celebrating a year of style, story",44,INK,anchor="start",extra='font-style="italic"'),
 t(90,935,"and the community behind the gold.",44,INK,anchor="start",extra='font-style="italic"'),
 f'<rect x="90" y="1010" width="{W-180}" height="1.5" fill="{INK}"/>',
 *[s for i,(lab,val) in enumerate((("DATE","Sun, 27th December"),("TIME","3:00 PM"),("VENUE","FOG Originals"))) for s in (
   t(90+i*320,1070,lab,18,BU2,anchor="start",ls=6), t(90+i*320,1115,val,32,INK,anchor="start"))],
 t(90+2*320,1155,"Lekki, Lagos",32,INK,anchor="start"),
 f'<rect x="90" y="1210" width="{W-180}" height="1.5" fill="{INK}"/>',
]))
