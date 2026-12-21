import math
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
OUT="/home/user/website/je-golden-1-ring/"
band=30; GAP=9
class Ring:
    def __init__(s,cx,cy,rx,ry,th): s.cx,s.cy,s.rx,s.ry,s.th=cx,cy,rx,ry,th
    def pt(s,a,b,t):
        r=math.radians(s.th); x,y=a*math.cos(t),b*math.sin(t)
        return s.cx+x*math.cos(r)-y*math.sin(r), s.cy+x*math.sin(r)+y*math.cos(r)
    def c(s,t): return s.pt(s.rx,s.ry,t)
    def local(s,x,y):  # value of ellipse eq for centerline
        r=math.radians(-s.th); dx,dy=x-s.cx,y-s.cy
        u=dx*math.cos(r)-dy*math.sin(r); v=dx*math.sin(r)+dy*math.cos(r)
        return (u/s.rx)**2+(v/s.ry)**2-1
def f(p): return f"{p[0]:.2f} {p[1]:.2f}"
def seg(R,ta,tb,half):
    """band segment of ring R from ta to tb (ta<tb, span<pi), half-width half"""
    o=(R.rx+half,R.ry+half); i=(R.rx-half,R.ry-half)
    large=1 if tb-ta>math.pi else 0
    return (f"M {f(R.pt(*o,ta))} A {o[0]:.2f} {o[1]:.2f} {R.th} {large} 1 {f(R.pt(*o,tb))} "
            f"L {f(R.pt(*i,tb))} A {i[0]:.2f} {i[1]:.2f} {R.th} {large} 0 {f(R.pt(*i,ta))} Z")
def full(R):
    out=[]
    for a,b in ((R.rx+band/2,R.ry+band/2),(R.rx-band/2,R.ry-band/2)):
        p0,p1=R.pt(a,b,0),R.pt(a,b,math.pi)
        out.append(f"M {f(p0)} A {a:.2f} {b:.2f} {R.th} 1 1 {f(p1)} A {a:.2f} {b:.2f} {R.th} 1 1 {f(p0)} Z")
    return " ".join(out)
def crossings(A,B):
    N=4000; ts=[2*math.pi*k/N for k in range(N+1)]; res=[]
    for t0,t1 in zip(ts,ts[1:]):
        v0,v1=B.local(*A.c(t0)),B.local(*A.c(t1))
        if v0==0 or v0*v1<0:
            for _ in range(40):
                tm=(t0+t1)/2
                if B.local(*A.c(t0))*B.local(*A.c(tm))<=0: t1=tm
                else: t0=tm
            res.append(t0)
    return res
def t_at(R,p):  # parameter on R nearest to point p
    return min((2*math.pi*k/4000 for k in range(4000)), key=lambda t:(R.c(t)[0]-p[0])**2+(R.c(t)[1]-p[1])**2)
def span(R,t,L):  # dt giving arc length ~L around t
    d=1e-3; x0,y0=R.c(t-d); x1,y1=R.c(t+d); v=math.hypot(x1-x0,y1-y0)/(2*d); return L/v
# --- glyph: the real Times New Roman Bold Italic "1" (timesbi.ttf, Microsoft core fonts).
# The font is not stored in the repo: point TNR_BI at your timesbi.ttf.
import os
_f=TTFont(os.environ.get("TNR_BI","/tmp/claude-0/s/503859110521/scratchpad/tnr/out/Timesbi.TTF"))
_gs=_f.getGlyphSet(); _g=_gs[_f.getBestCmap()[ord("1")]]
S=534/1352; X0=500-537.8*S; BASE=600; FS=round(2048*S,2)
_p=SVGPathPen(_gs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip(".")); _g.draw(TransformPen(_p,(S,0,0,-S,X0,BASE)))
ONE=_p.getCommands()
A=Ring(505,345,290,72,-21)
B=Ring(495,345,290,72,21)
STEM=(428,562)
def stem_patch(R):  # ring passing in front of the stem: lower arc over stem x-range
    ts=[math.pi*k/2000 for k in range(2001)]; c=[t for t in ts if STEM[0]-40<=R.c(t)[0]<=STEM[1]+40]
    return min(c),max(c)
def build():
    layers=[]
    # crossings of the two rings; classify
    xs=[A.c(t) for t in crossings(A,B)]
    patches=[]
    for p in xs:
        if STEM[0]-15<p[0]<STEM[1]+15 and p[1]<345: continue   # top: hidden behind stem
        tA,tB=t_at(A,p),t_at(B,p)
        if STEM[0]-15<p[0]<STEM[1]+15: top=(A,tA)              # bottom, in front of stem: A over B
        elif p[0]<500: top=(B,tB)                                 # left: B over A
        else: top=(A,tA)                                          # right: A over B
        patches.append(top)
    return xs,patches
XS,PATCHES=build()
W,H=800,1200
DX,DY=-100,267   # centre the artwork (bbox centre ~500,333) on the portrait page
def svg(fill_one,ring_a,ring_b,bg,title,live=False):
    gs=f'stroke="{bg}" stroke-width="14" stroke-linejoin="round"'
    if live:
        num=(f'    <text id="one-gap" x="{X0:.2f}" y="{BASE}" font-family="Times New Roman" font-weight="700" font-style="italic" font-size="{FS}" fill="{bg}" {gs}>1</text>\n'
             f'    <text id="one" x="{X0:.2f}" y="{BASE}" font-family="Times New Roman" font-weight="700" font-style="italic" font-size="{FS}" fill="{fill_one}">1</text>')
    else:
        num=f'    <path fill="{fill_one}" {gs} paint-order="stroke" d="{ONE}"/>'
    out=[f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n  <title>{title}</title>',
         f'  <rect id="background" width="{W}" height="{H}" fill="{bg}"/>',
         f'  <g id="artwork" transform="translate({DX} {DY})">',
         f'  <g id="rings-back">\n    <path id="ring-a" fill="{ring_a}" fill-rule="evenodd" d="{full(A)}"/>\n    <path id="ring-b" fill="{ring_b}" fill-rule="evenodd" d="{full(B)}"/>\n  </g>',
         f'  <g id="number-1">\n{num}\n  </g>','  <g id="rings-front">']
    for name,R,col in (("b",B,ring_b),("a",A,ring_a)):
        ta,tb=stem_patch(R)
        out.append(f'    <path id="gap-{name}-stem" fill="{bg}" d="{seg(R,ta,tb,band/2+GAP+5)}"/>')
        out.append(f'    <path id="ring-{name}-front" fill="{col}" d="{seg(R,0,math.pi,band/2)}"/>')
    out.append('  </g>\n  <g id="crossings">')
    for k,(R,t) in enumerate(PATCHES):
        col=ring_a if R is A else ring_b; d=span(R,t,34); d2=span(R,t,46)
        out.append(f'    <path id="gap-x{k}" fill="{bg}" d="{seg(R,t-d,t+d,band/2+GAP)}"/>')
        out.append(f'    <path id="over-x{k}" fill="{col}" d="{seg(R,t-d2,t+d2,band/2)}"/>')
    out.append('  </g>\n  </g>\n</svg>\n')
    return "\n".join(out)
open(OUT+"je-golden-1-ring-flat-white.svg","w").write(svg("#FFFFFF","#FFFFFF","#FFFFFF","#000000","1 with crossed rings - white on black"))
open(OUT+"je-golden-1-ring-flat-silver.svg","w").write(svg("#C9CCD1","#A7ABB2","#A7ABB2","#000000","1 with crossed rings - silver on black"))
open(OUT+"je-golden-1-ring-live-text.svg","w").write(svg("#C9CCD1","#A7ABB2","#A7ABB2","#000000","1 with crossed rings - live text, Times New Roman Bold Italic",live=True))
print([tuple(round(v) for v in p) for p in XS])
