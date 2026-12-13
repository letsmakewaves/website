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
<g id="text" fill="#1A1D22" text-anchor="middle">
  <text id="celebrating" x="{CX-7}" y="200" font-family="Cinzel" font-weight="700" font-size="48" letter-spacing="14">CELEBRATING</text>
  <image id="anniversary-3d" href="headline-3d.png" xlink:href="headline-3d.png" x="{CX-430}" y="232" width="860" height="180" filter="url(#lift)"/>
  <rect x="{CX-160}" y="466" width="104" height="3"/>
  <rect x="{CX+56}" y="466" width="104" height="3"/>
  <text id="of" x="{CX-3}" y="480" font-family="Cinzel" font-weight="700" font-size="36" letter-spacing="6">OF</text>
  <text id="je-golden" x="{CX-5}" y="572" font-family="Prida65" font-size="76" letter-spacing="10">JE GOLDEN</text>
  <g id="details" font-family="Cinzel" font-weight="700">
    <rect x="{CX-1.5}" y="612" width="3" height="90"/>
    <text x="{CX-34}" y="646" text-anchor="end" font-size="33" letter-spacing="3">FOG ORIGINALS</text>
    <text x="{CX-34}" y="690" text-anchor="end" font-size="28" letter-spacing="3">LEKKI, LAGOS</text>
    <text x="{CX+34}" y="646" text-anchor="start" font-size="33" letter-spacing="3">27.12.2026</text>
    <text x="{CX+34}" y="690" text-anchor="start" font-size="28" letter-spacing="3">SUNDAY · 3:00 PM</text>
    <rect x="{CX-70}" y="730" width="140" height="2.5"/>
    <text x="{CX+2}" y="776" font-size="28" letter-spacing="5">DJ SETS  ·  FASHION  ·  FOOD  ·  DRINKS</text>
  </g>
</g>
</svg>
'''
open(os.path.join(HERE,"flyer-v1.svg"),"w").write(svg)
