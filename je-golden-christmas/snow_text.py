"""Write the JE GOLDEN wordmark (real Prida65) and the Christmas message INTO the snow, as grooves in a height map
that is then lit from the top like the photo. usage: snow_text.py in.jpg out.png ["message"] [tree style, 0 = none] [how far the glasses were lowered] [output px per photo px, 2] [how far down the photo starts, 0] [seed, 12] [layout: flyer or story]
story: snow_text.py story-base-4k.png out.png "message" 0 0 2.5 0 7 story   (base = snow_story_base.py output cropped to x 40-823, y 120-1512, then snow_story_4k.py)
3:4 in 4K: snow_text.py snow-3x4-base-4k.png out.png "message" 0 0 3.3333333333333335 0 7"""
import sys, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
K = float(sys.argv[6]) if len(sys.argv) > 6 else 2; K = int(K) if K == int(K) else K; DY = int(sys.argv[7]) if len(sys.argv) > 7 else 0
# where every line sits (photo px, 864 wide): width, centre height, brush size. 'story' fills the tall frame: wordmark up, message down, all bigger
STORY = len(sys.argv) > 9 and sys.argv[9] == 'story'
L = dict(mark=(290, 190, 1.2), xmas=(680, 1150, 1.3), msg=(15.2, 1282, 1.36), sign=(244, 1352, 1.3), calm=1255, bank=(785, 172)) if STORY else \
    dict(mark=(230, 92, 1), xmas=(500, 915, 1), msg=(11.1, 1008, 1), sign=(184, 1058, 1), calm=985, bank=(660, 196))
Q = K/2                                                        # brush sizes below are for K = 2
PRIDA = HERE+'/../je-golden-door/font/Prida65.otf'; SCRIPT = HERE+'/fonts/WindSong-Medium.ttf'; ITAL = HERE+'/fonts/CormorantGaramond-Italic.ttf'
src = Image.open(sys.argv[1]).convert('RGB'); W = round(864*K); H = round(src.height*W/src.width)
im = np.asarray(src.resize((W, H), Image.LANCZOS)).astype(np.float32); rng = np.random.default_rng(int(sys.argv[8]) if len(sys.argv) > 8 else 12); im0 = im.copy()
G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s)
def noise(s):
    a = G(rng.standard_normal((H, W)).astype(np.float32), s*Q); return a/a.std()
def text(s, font, width, cx, cy, track=0., wght=None):
    """mask of a line, `width` photo px wide, ink box centred on (cx, cy)"""
    f = ImageFont.truetype(font, 400)
    if wght: f.set_variation_by_axes([wght])
    if track:
        x = 0; im_ = Image.new('L', (6000, 1000)); d = ImageDraw.Draw(im_)
        for i, c in enumerate(s):
            d.text((200+x, 200), c, font=f, fill=255); x += f.getlength(s[i:i+2])-(f.getlength(s[i+1]) if i+1 < len(s) else 0)+track*400
    else:
        im_ = Image.new('L', (int(f.getlength(s))+800, 1200)); ImageDraw.Draw(im_).text((400, 300), s, font=f, fill=255)
    a = np.asarray(im_.crop(im_.getbbox())).astype(np.float32)/255; k = width*K/a.shape[1]
    a = cv2.resize(a, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); h, w = a.shape
    o = np.zeros((H, W), np.float32); y, x = int((cy+DY)*K-h/2), int(cx*K-w/2); o[y:y+h, x:x+w] = a; print(s, 'box', x/K, y/K, w/K, h/K); return o
N1, N2, N3, N4, N5 = noise(1.0), noise(2.2), noise(4.5), noise(10), noise(28)
def sdf(mask):
    m = (mask > .5).astype(np.uint8)
    return cv2.distanceTransform(m, cv2.DIST_L2, 5)-cv2.distanceTransform(1-m, cv2.DIST_L2, 5)
def groove(mask, press, depth, wall, rough, crumbs, big, qs=1):
    """height field of a line drawn in snow with a stick: rounded trench, broken edge, loose snow thrown to the sides"""
    qs = qs*Q; press, depth, wall, rough, big, crumbs = press*qs, depth*qs, wall*qs, rough*qs, big*qs, crumbs/qs**2
    clean = G(sdf(mask), 1.*Q)+press                            # press = how much wider than the pen line the stick is
    sd = clean + rough*(.45*N1+.75*N2+.8*N3+.4*N4)
    t = np.clip(sd/wall, 0, 1); h = -depth*np.sin(t*np.pi/2)*np.clip(1+.16*N5, .6 if Q == 1 else .97, 1.4)
    out_ = np.clip(-clean, 0, None); s = big*2.2
    h += depth*.20*np.exp(-(out_/s)**2)*(sd < 0)*np.clip(.6+.5*N3+.5*N2, 0, 2)    # low bank of pushed-up snow
    # crumbs: little round clumps, densest right at the lip, a few further out and a few fallen in
    p = np.exp(-(out_/(s*1.1))**2)*(clean < 1) + .10*(clean >= 1) + .05*np.exp(-(out_/(s*3.2))**2)*(clean < 1)
    ys, xs = np.where(rng.random((H, W)) < p*crumbs)
    for y, x in zip(ys, xs):
        r = float(np.clip(big*np.exp(rng.normal(-.35, .45)), 1.3*qs, big*2)); R = int(r+2)
        if y < R or x < R or y >= H-R or x >= W-R: continue
        q = np.sqrt(np.clip(1-(YY[:2*R+1, :2*R+1]-R)**2/(r*r*rng.uniform(.6, 1.1))-(XX[:2*R+1, :2*R+1]-R)**2/(r*r), 0, 1))*r*.8
        w = h[y-R:y+R+1, x-R:x+R+1]; w += np.where(q > 0, q*.75, 0)*(w < r*1.2)
    return h, np.clip(clean/(2*Q)+.5, 0, 1)
YY, XX = np.mgrid[0:60, 0:60].astype(np.float32)
#         mask                                                     press depth wall rough crumbs big
MSG = sys.argv[3] if len(sys.argv) > 3 else 'Joy looks good on you.'
f_ = ImageFont.truetype(ITAL, 400); f_.set_variation_by_axes([600]); MW = L['msg'][0]*f_.getlength(MSG)/f_.getlength('x')*.98     # same letter size whatever the length
lines = [(text('JE GOLDEN', PRIDA, L['mark'][0], 432, L['mark'][1], .10), 1.6, 12., 3.8, .72, .030, 2.3, L['mark'][2]),
         (text('Merry Christmas', SCRIPT, L['xmas'][0], 432, L['xmas'][1]), 2.7, 15.5, 5.2, .68, .020, 2.6, L['xmas'][2]),
         (text(MSG, ITAL, MW, 432, L['msg'][1], 0, 600), .95, 11., 2.8, .15, .004, 1.5, L['msg'][2]),
         (np.minimum(text('\u2014 JE GOLDEN', PRIDA, L['sign'][0], 432, L['sign'][1], .12)*2.6, 1), 1.0, 13., 2.8, .15, .004, 1.5, L['sign'][2])]
def tree(style, cx=432, top=150, base=494, half=146):
    """one-line Christmas tree standing on the glasses, drawn with the same stick: centre line + changing pressure"""
    m = np.zeros((H*2, W*2), np.uint8)
    def stroke(x, y, w):                                      # photo px path, w = full width in output px
        for a, b, c in zip(x, y, w): cv2.circle(m, (int(a*K*2*16), int(b*K*2*16)), int(max(c, .6)*16), 255, -1, cv2.LINE_AA, 4)
    # one flowing line: each branch sags like a garland and flicks up at the tip, pen pressure swells mid-stroke
    n, sag, rnd, pw, x0 = {1: (6, .17, .985, 1.0, .05), 2: (5, .24, .97, 1.0, .05), 3: (7, .13, .985, 1.0, .05)}[style]
    t = np.linspace(0, 1, 14000); ph = np.pi*n*t                                      # one branch per half turn
    tri = np.arcsin(rnd*np.cos(ph))/np.arcsin(rnd)*(-1 if n % 2 else 1)               # side to side with small round turns
    w = half*(x0+(1-x0)*t**pw); x = cx+w*tri+5*(1-t)**6
    y = top+(base-top)*t**1.0 + sag*w*(1-tri**2)
    sp = np.abs(np.sin(ph)); stroke(x, y, (6.0+6.5*sp**1.2)*np.clip(.35+t*7, 0, 1))
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)/255
    # the glasses lie on top of the drawing: nothing is drawn below the upper edge of the frame
    hsv = cv2.cvtColor(im.clip(0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV); f = cv2.morphologyEx(((hsv[..., 1] > 30)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5)))
    f[:900] = 0; ed = np.where(f.any(0), f.argmax(0), H).astype(np.float32); ed = -cv2.dilate(-ed[None], np.ones((1, 7)))[0]; ed = G(ed[None], 3)[0]-2.5
    return m, ed
LOW = int(sys.argv[5]) if len(sys.argv) > 5 else 0
TREE = int(sys.argv[4]) if len(sys.argv) > 4 else 0
h = np.zeros((H, W), np.float32); inside = np.zeros((H, W), np.float32)
for m, *a in lines:
    a, b = groove(m, *a); h += a; inside = np.maximum(inside, b)
keep = np.ones((H, W), np.float32)
if TREE:
    m, ed = tree(TREE, top=150+int(LOW*.52), base=494+LOW); a, b = groove(m, 1.2, 15.5, 5.2, .68, .020, 2.6); yy = np.arange(H)[:, None]
    keep = np.clip((ed[None]-yy)/2, 0, 1).astype(np.float32); near0 = inside.copy(); h += a; inside = np.maximum(inside, b)
near = np.clip(G(inside, 6*Q)*3.2, 0, 1)
calm = np.where(np.arange(H)[:, None] > (L['calm']+DY)*K, .35, .8).astype(np.float32)         # finer snow under the smallest line, so it stays readable
h += Q*near*calm*(.40*N1+.7*N2+.4*N3)*(.5+.3*inside)               # broken, grainy surface
# light: soft overcast light from the top, a little from the left (as on the glasses: the snow wall above them is in shade)
hs = G(h, .9*Q); gx, gy = cv2.Sobel(hs, cv2.CV_32F, 1, 0, ksize=3)/8, cv2.Sobel(hs, cv2.CV_32F, 0, 1, ksize=3)/8
lam = (gx*.30+gy*.95)/np.sqrt(1+gx*gx+gy*gy)
ao = np.clip(G(h, 6*Q)-h, 0, None)*.012/Q + np.clip(G(h, 16*Q)-h, 0, None)*.013/Q + np.clip(-h, 0, None)*.0085/Q    # deeper = sees less sky
cast = np.zeros_like(h)                                       # shadow the top edge throws into the trench
for i in range(1, int(14*Q)+1):
    cast = np.maximum(cast, cv2.warpAffine(h, np.float32([[1, 0, i*.3], [0, 1, i]]), (W, H))-h-i*.8)
cast = G(np.clip(cast, 0, 7*Q)/(7*Q), 1.8*Q)
dark = np.clip(-lam, 0, None)*.27 + ao + .14*cast
dark = .72*dark+.28*G(dark, 4*Q); dark = .40*np.tanh(dark/.40)               # light bleeds through snow, so shadows stay soft
light = np.clip(lam, 0, None)*.50*np.clip(1-ao*1.5, 0, 1)
col = np.float32([1.07, 1.0, .88])                            # shadow tone sampled from the snow above the glasses
# real crystals: the fine detail of the loose snow banked under the glasses in this same photo, laid over the writing
ph = im[int((L['bank'][0]+LOW+DY)*K):int((L['bank'][0]+62+LOW+DY)*K), int(L['bank'][1]*K):int((L['bank'][1]+134)*K)]; ph = (ph-G(ph, 5*Q)).mean(2); ph = np.pad(ph, ((0, 0), (0, 0)))
tile = np.block([[ph, ph[:, ::-1]], [ph[::-1], ph[::-1, ::-1]]]); ty, tx = np.mgrid[0:H, 0:W]
cry = cv2.remap(np.tile(tile, (1, 1)).astype(np.float32), ((tx+16*Q*N5+ty*.31) % tile.shape[1]).astype(np.float32), ((ty+12*Q*np.roll(N5, 300, 1)+tx*.17) % tile.shape[0]).astype(np.float32), cv2.INTER_LINEAR)
im = im + (cry*near*calm*1.1)[..., None]
out = im*(1-dark[..., None]*col); out = out+(np.float32([252, 253, 255])-out)*np.clip(light, 0, .7)[..., None]
if TREE: k_ = keep[..., None]; k_ = np.where((np.arange(H) < 1500)[:, None, None], k_, 1); out = out*k_+im0*(1-k_)
Image.fromarray(np.clip(out+.5, 0, 255).astype(np.uint8)).save(sys.argv[2])
