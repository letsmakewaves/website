import numpy as np
from PIL import Image
from scipy import ndimage as nd
import sys
# usage: cutout.py white_bg.png out.png [K] [origin_x origin_y]  (K = upscale factor of input vs original render)
SRC, OUTP = sys.argv[1], sys.argv[2]
K = int(sys.argv[3]) if len(sys.argv) > 3 else 1
OX, OY = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, 0)
I=np.asarray(Image.open(SRC).convert('RGB')).astype(float)
H,W,_=I.shape
mn=I.min(2); lum=I.mean(2)
white=mn>238
lab,n=nd.label(white)
sizes=nd.sum(white,lab,range(1,n+1))
border=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
# lens mask: mid-dark greenish pixels, big components, holes filled
g=(lum>55)&(lum<165)&(I[...,1]>=I[...,0]-6)&(I[...,1]>I[...,2])
g=nd.binary_opening(g,iterations=2*K)
gl,gn=nd.label(g); gs=nd.sum(g,gl,range(1,gn+1))
lens=np.isin(gl,[i+1 for i,s in enumerate(gs) if s>20000*K*K])
lens=nd.binary_fill_holes(nd.binary_closing(lens,iterations=6*K))
print('lens comps',[int(s) for s in gs if s>20000*K*K])
bgids=[i+1 for i,s in enumerate(sizes) if (i+1) in border or s>4000*K*K]
bg=np.isin(lab,bgids)&~lens
# soft alpha at edges
dist=nd.distance_transform_edt(~bg)
edge=(dist<=3*K)&~bg
a=np.ones((H,W))
a[bg]=0
ea=np.clip((255-mn)/45.0,0,1)
a[edge]=np.minimum(1,ea[edge]*1.0)
# lens translucency
la=0.84
inner=lens&(dist>3)
a[inner]=np.where(lum[inner]>200,1.0,la)  # keep bright pad/highlights opaque
C=I.copy()
m=a>0.02
C[m]=(I[m]-(1-a[m])[:,None]*255)/a[m][:,None]
C=np.clip(C,0,255)
out=np.dstack([C,a*255]).astype(np.uint8)
im=Image.fromarray(out,'RGBA')
if len(sys.argv) > 5:   # place into the original-render frame: crop box given in original pixels
    bx = [int(v) for v in sys.argv[6:10]]
    im = im.crop(((bx[0]-OX)*K, (bx[1]-OY)*K, (bx[2]-OX)*K, (bx[3]-OY)*K))
else:
    bb=im.getbbox(); pad=40
    box=(max(bb[0]-pad,0),max(bb[1]-pad,0),min(bb[2]+pad,W),min(bb[3]+pad,H)); print('box',box)
    im=im.crop(box)
im.save(OUTP); print('size',im.size,'lens px',int(lens.sum()))

