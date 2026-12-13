"""Flyer v1: text over the silver key visual. Layout in 1760x2200 units; exported at 2x (3520x4400)."""
import sys, os
HERE=os.path.dirname(os.path.abspath(__file__))
BG=sys.argv[1] if len(sys.argv)>1 else "step2-silver-scene-4x5.png"
W,H=1760,2200; CX=880
INK1,INK2="#6B7079","#23262B"   # graphite-silver gradient for legibility on the light silver
svg=f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<title>JE GOLDEN 1st Year Anniversary - flyer v1</title>
<defs>
  <linearGradient id="ink" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK1}"/><stop offset="1" stop-color="{INK2}"/></linearGradient>
</defs>
<image id="key-visual" href="{BG}" xlink:href="{BG}" x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>
<g id="text" fill="url(#ink)" text-anchor="middle">
  <text id="celebrating" x="{CX}" y="300" font-family="Great Vibes" font-size="190">Celebrating</text>
  <text id="anniversary" x="{CX-7}" y="455" font-family="Times New Roman" font-size="92" letter-spacing="14">1ST YEAR ANNIVERSARY</text>
  <rect x="{CX-260}" y="530" width="180" height="2.5"/>
  <rect x="{CX+80}" y="530" width="180" height="2.5"/>
  <text id="of" x="{CX-4}" y="548" font-family="Times New Roman" font-size="50" letter-spacing="8">OF</text>
  <text id="je-golden" x="{CX-9}" y="705" font-family="Prida65" font-size="128" letter-spacing="18">JE GOLDEN</text>
</g>
</svg>
'''
open(os.path.join(HERE,"flyer-v1.svg"),"w").write(svg)
