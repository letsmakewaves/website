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
  <linearGradient id="chrome" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#FFFFFF"/><stop offset="0.30" stop-color="#C9CED6"/>
    <stop offset="0.48" stop-color="#5A6069"/><stop offset="0.52" stop-color="#2A2E34"/>
    <stop offset="0.70" stop-color="#9AA1AB"/><stop offset="0.88" stop-color="#F4F6F8"/><stop offset="1" stop-color="#B8BEC6"/>
  </linearGradient>
  <filter id="lift" x="-10%" y="-30%" width="120%" height="160%">
    <feDropShadow dx="0" dy="5" stdDeviation="5" flood-color="#2A2E34" flood-opacity="0.35"/>
  </filter>
  <linearGradient id="ink" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK1}"/><stop offset="1" stop-color="{INK2}"/></linearGradient>
</defs>
<image id="key-visual" href="{BG}" xlink:href="{BG}" x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>
<g id="text" fill="url(#ink)" text-anchor="middle">
  <text id="celebrating" x="{CX}" y="290" font-family="Playfair Display" font-style="italic" font-weight="400" font-size="140" letter-spacing="2">Celebrating</text>
  <text id="anniversary" x="{CX-6}" y="460" font-family="Times New Roman" font-weight="700" font-size="104" letter-spacing="12" fill="url(#chrome)" stroke="#3A3F46" stroke-width="1.6" paint-order="stroke" filter="url(#lift)">1ST YEAR ANNIVERSARY</text>
  <rect x="{CX-260}" y="545" width="180" height="2.5"/>
  <rect x="{CX+80}" y="545" width="180" height="2.5"/>
  <text id="of" x="{CX-4}" y="563" font-family="Times New Roman" font-size="50" letter-spacing="8">OF</text>
  <text id="je-golden" x="{CX-9}" y="715" font-family="Prida65" font-size="128" letter-spacing="18">JE GOLDEN</text>
</g>
</svg>
'''
open(os.path.join(HERE,"flyer-v1.svg"),"w").write(svg)
