"""Soften the pedestal reflection on the floor of front-view-scene-v2 so the bottom text sits on a calm surface.
usage: soften_reflection.py SRC DST   (works at any resolution; coordinates are fractions of the image height)"""
import sys, numpy as np, cv2
src, dst = sys.argv[1], sys.argv[2]
im = cv2.imread(src).astype(np.float32); H, W = im.shape[:2]
y0, y1 = int(H*0.875), int(H*0.925)          # fade in just under the pedestal's base plate
blur = cv2.GaussianBlur(im, (0, 0), H*0.03)
# smooth floor tone: per-row median of the blurred floor, so the dark reflection is replaced by surrounding colour
rowtone = np.median(blur, axis=1, keepdims=True).repeat(W, 1)
rowtone = cv2.GaussianBlur(rowtone, (0, 0), H*0.02)
calm = blur*0.35 + rowtone*0.65
m = np.zeros((H, 1, 1), np.float32); m[y1:] = 1; m[y0:y1, 0, 0] = np.linspace(0, 1, y1-y0)**1.5
out = im*(1-m) + calm*m
cv2.imwrite(dst, np.clip(out, 0, 255).astype(np.uint8))
print('ok', W, H)
