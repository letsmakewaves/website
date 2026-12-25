"""Clean 4K base (9:16 at 2160x3840, or 3:4 at 2880x3840). The glasses come from the 4x Real-ESRGAN version, the snow stays the photo's own snow (the upscaler melts it into
clouds) plus finer grain with the same character. usage: snow_story_4k.py base916.png base916_4x.png out.png [width, 2160]"""
import sys, numpy as np, cv2
W = int(sys.argv[4]) if len(sys.argv) > 4 else 2160; Z = W/2160; G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s); rng = np.random.default_rng(5)
b = cv2.imread(sys.argv[1]); H = round(b.shape[0]*W/b.shape[1]); u = cv2.resize(cv2.imread(sys.argv[2]), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)
l = cv2.resize(b, (W, H), interpolation=cv2.INTER_LANCZOS4).astype(np.float32); u += G(l, 12*Z)-G(u, 12*Z)          # the photo's own colour
hsv = cv2.cvtColor(b, cv2.COLOR_BGR2HSV); m = ((hsv[..., 1] > 52) | (hsv[..., 2] < 120)).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = np.isin(lab, [i for i in range(1, n) if st[i, 4] > 150]).astype(np.uint8)
hole, lb, sh, _ = cv2.connectedComponentsWithStats(1-m); m |= np.isin(lb, [i for i in range(1, hole) if sh[i, 4] < 900]).astype(np.uint8)
m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))).astype(np.float32)
m = np.clip(G(cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR), 3.5*Z), 0, 1)[..., None]
# finer grain: same spectrum as the photo's snow at its own pixel size, random phase so nothing repeats; stronger where the photo is grainier
y0 = b.shape[0]-576; p = b[y0:y0+512, 176:688].astype(np.float32).mean(2); p = p-G(p, 3); win = np.outer(np.hanning(512), np.hanning(512))
A = np.fft.fftshift(np.abs(np.fft.fft2(p*win))); A = np.fft.ifftshift(cv2.resize(G(A.astype(np.float32), 3), (W, H)))
g = np.fft.ifft2(np.fft.fft2(rng.standard_normal((H, W)))*A).real.astype(np.float32); g /= g.std()
y = l.mean(2); loc = np.sqrt(G((y-G(y, 5))**2, 25)); loc = np.clip(loc/np.median(loc), .6, 1.6)
snow = l+(g*loc*1.5)[..., None]
o = snow*(1-m)+u*m; cv2.imwrite(sys.argv[3], np.clip(o+.5, 0, 255).astype(np.uint8)); cv2.imwrite(sys.argv[3][:-4]+'-mask.png', (m*255).astype(np.uint8))
