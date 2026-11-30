"""Składa assets/header.svg: logo, nick, role, tło z klatki banera."""
import base64, io
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT.parent / "assets"          # pliki źródłowe poza repozytorium
FONT = "'Segoe UI', system-ui, -apple-system, 'Noto Sans', 'DejaVu Sans', Arial, sans-serif"
STAR = "M0-10L2.5-2.5L10 0L2.5 2.5L0 10L-2.5 2.5L-10 0L-2.5-2.5Z"


def b64(img, fmt, **kw):
    buf = io.BytesIO()
    img.save(buf, fmt, **kw)
    return base64.b64encode(buf.getvalue()).decode()


avatar = Image.open(SRC / "avatar.png").convert("RGB").resize((240, 240), Image.LANCZOS)
bg = Image.open(ROOT / "assets" / "banner-static.png").convert("L")
bg = bg.resize((850, 340), Image.LANCZOS)

stars = [(560, 40, 1.1, "#ffffff", 4.6, 0.4), (640, 96, 0.8, "#9e6bff", 5.4, 2.1),
         (708, 36, 0.8, "#ffffff", 6.2, 3.3), (800, 60, 1.2, "#ffffff", 5.0, 1.2),
         (745, 112, 0.9, "#9e6bff", 6.8, 4.5)]
stars_svg = "\n".join(
    f'  <g transform="translate({x} {y}) scale({s})"><path class="hd-star" '
    f'style="animation-duration:{d}s;animation-delay:-{dl}s" d="{STAR}" fill="{c}"/></g>'
    for x, y, s, c, d, dl in stars)

svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 850 250" role="img" aria-label="347Aza, Janek, age 21. Programmer, community manager, graphics and video editing, Minecraft models.">
  <title>347Aza - profile header</title>
  <defs>
    <clipPath id="hd-clip"><circle cx="125" cy="125" r="85"/></clipPath>
    <clipPath id="hd-panel"><rect x="2" y="2" width="846" height="246" rx="14"/></clipPath>
    <filter id="hd-glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
  </defs>
  <style>
    .hd-t {{ font-family: {FONT}; letter-spacing: 3px; font-weight: 700; }}
    .hd-r {{ font-family: {FONT}; letter-spacing: 2px; font-weight: 600; font-size: 22px; }}
    .hd-ring {{ transform-box: fill-box; transform-origin: 50% 50%; animation: hd-spin 48s linear infinite; }}
    .hd-star {{ transform-box: fill-box; transform-origin: 50% 50%; animation: hd-twinkle 5s ease-in-out infinite; }}
    .hd-body {{ transform-box: fill-box; transform-origin: 50% 100%; animation: hd-breathe 3.8s ease-in-out infinite; }}
    .hd-eyes {{ transform-box: fill-box; transform-origin: 50% 50%; animation: hd-blink 4s ease-in-out infinite; }}
    @keyframes hd-spin {{ from {{ transform: rotate(0deg); }} to {{ transform: rotate(360deg); }} }}
    @keyframes hd-twinkle {{ 0%, 40%, 100% {{ opacity: 1; transform: scale(1); }} 70% {{ opacity: 0.35; transform: scale(0.55); }} }}
    @keyframes hd-breathe {{ 0%, 55%, 100% {{ transform: scale(1, 1); }} 28% {{ transform: scale(1.05, 0.95); }} }}
    @keyframes hd-blink {{ 0%, 91%, 100% {{ transform: scaleY(1); }} 95% {{ transform: scaleY(0.1); }} }}
    @media (prefers-reduced-motion: reduce) {{ * {{ animation: none !important; }} }}
  </style>
  <rect x="2" y="2" width="846" height="246" rx="14" fill="#000000"/>
  <g clip-path="url(#hd-panel)">
    <image x="0" y="-45" width="850" height="340" preserveAspectRatio="xMidYMid slice" href="data:image/jpeg;base64,{b64(bg, "JPEG", quality=62, optimize=True)}"/>
    <rect x="0" y="0" width="850" height="250" fill="#000000" opacity="0.72"/>
  </g>
  <rect x="2" y="2" width="846" height="246" rx="14" fill="none" stroke="#9e6bff" stroke-width="2"/>
{stars_svg}
  <circle cx="125" cy="125" r="80" fill="#9e6bff" opacity="0.35" filter="url(#hd-glow)"/>
  <circle class="hd-ring" cx="125" cy="125" r="98" fill="none" stroke="#9e6bff" stroke-width="1.5" stroke-dasharray="6 10" opacity="0.8"/>
  <circle cx="125" cy="125" r="85" fill="#000000"/>
  <image x="40" y="40" width="170" height="170" preserveAspectRatio="xMidYMid slice" clip-path="url(#hd-clip)" href="data:image/jpeg;base64,{b64(avatar, "JPEG", quality=82, optimize=True)}"/>
  <circle cx="125" cy="125" r="85" fill="none" stroke="#9e6bff" stroke-width="3"/>
  <text class="hd-t" x="250" y="84" font-size="60" fill="#ffffff">347AZA</text>
  <text class="hd-t" x="250" y="119" font-size="24" fill="#9e6bff">JANEK · AGE 21</text>
  <g fill="#ffffff" fill-opacity="0.85">
    <text class="hd-r" x="250" y="152" textLength="470" lengthAdjust="spacingAndGlyphs">PROGRAMMER · COMMUNITY MANAGER</text>
    <text class="hd-r" x="250" y="181">GRAPHICS AND VIDEO EDITING</text>
    <text class="hd-r" x="250" y="210">MINECRAFT MODELS</text>
  </g>
  <g transform="translate(790 200) scale(0.6)">
    <ellipse cx="0" cy="22" rx="52" ry="7" fill="#9e6bff" opacity="0.25"/>
    <g class="hd-body">
      <path d="M-60 0C-60-50-30-78 0-78C30-78 60-50 60 0C60 14 40 20 0 20C-40 20-60 14-60 0Z" fill="#9e6bff" fill-opacity="0.85" stroke="#9e6bff" stroke-width="3"/>
      <ellipse cx="-24" cy="-50" rx="12" ry="6" transform="rotate(-30 -24 -50)" fill="#ffffff" opacity="0.9"/>
      <circle cx="-38" cy="-34" r="3" fill="#ffffff" opacity="0.6"/>
      <g class="hd-eyes">
        <ellipse cx="-16" cy="-24" rx="5" ry="9" fill="#000000"/>
        <ellipse cx="16" cy="-24" rx="5" ry="9" fill="#000000"/>
        <circle cx="-15" cy="-29" r="1.6" fill="#ffffff"/>
        <circle cx="17" cy="-29" r="1.6" fill="#ffffff"/>
      </g>
    </g>
  </g>
</svg>
'''
out = ROOT / "assets" / "header.svg"
out.write_text(svg, encoding="utf-8", newline="\n")
print("header.svg", out.stat().st_size, "B")
