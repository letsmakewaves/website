import numpy as np
from PIL import Image
from scipy import ndimage as nd
S='/tmp/claude-0/s/503859110521/scratchpad/'
I=np.asarray(Image.open(S+'white.png').convert('RGB')).astype(float)
H,W,_=I.shape
mn=I.min(2); lum=I.mean(2)
white=mn>238
lab,n=nd.label(white)
sizes=nd.sum(white,lab,range(1,n+1))
border=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}
# lens mask: mid-dark greenish pixels, big components, holes filled
g=(lum>55)&(lum<165)&(I[...,1]>=I[...,0]-6)&(I[...,1]>I[...,2])
g=nd.binary_opening(g,iterations=2)
gl,gn=nd.label(g); gs=nd.sum(g,gl,range(1,gn+1))
lens=np.isin(gl,[i+1 for i,s in enumerate(gs) if s>20000])
lens=nd.binary_fill_holes(nd.binary_closing(lens,iterations=6))
print('lens comps',[int(s) for s in gs if s>20000])
bgids=[i+1 for i,s in enumerate(sizes) if (i+1) in border or s>4000]
bg=np.isin(lab,bgids)&~lens
# soft alpha at edges
dist=nd.distance_transform_edt(~bg)
edge=(dist<=3)&~bg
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
bb=im.getbbox(); pad=40
im=im.crop((max(bb[0]-pad,0),max(bb[1]-pad,0),min(bb[2]+pad,W),min(bb[3]+pad,H)))
im.save(S+'cutout.png'); print('size',im.size,'lens px',int(lens.sum()))
# check composites
for name,col in [('dark',(25,25,28)),('red',(160,40,40))]:
    bgim=Image.new('RGBA',im.size,col+(255,)); bgim.alpha_composite(im); bgim.convert('RGB').save(S+f'chk_{name}.jpg',quality=88)
