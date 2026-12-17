"""Lift a generated base toward a target backdrop tone with one smooth tone curve.
Blacks (temples, crystals' dark facets) stay put; mid-greys (backdrop) move to the target values.
usage: match_backdrop.py in.png out.png"""
import sys, numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
# measured backdrop (generated) -> sampled from the user's reference backdrop
src = [0, 30, 60, 0x70, 0x7F, 0xA8, 0xC8, 0xE6, 255]
dst = [0, 30, 72, 0x9E, 0xAD, 0xCE, 0xDE, 0xEE, 255]
out = np.interp(a, src, dst)
# the generated backdrop is warmer/browner than the reference: pull its chroma in (warm greys only, not the blue lenses)
L = out @ [0.299, 0.587, 0.114]
warm = np.clip((out[..., 0] - out[..., 2]) / 6, 0, 1) * np.clip((L - 60) / 50, 0, 1)
k = 1 - 0.45 * warm
out = L[..., None] + (out - L[..., None]) * k[..., None]
Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(sys.argv[2])
