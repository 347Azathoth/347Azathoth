"""Builds the square-tile panels: skills, tools, guilds, bots.

Every panel gets a texture made from the banner as its background; inner tiles
show the same texture with a stronger blur (frosted glass). Looping motion:
drifting background, rising particles, a light running along the frame,
floating tiles and pulsing logos.
"""
import base64
import io
import itertools
import re
from pathlib import Path

from PIL import Image, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "tools" / "icons"
SRC = ROOT.parent / "assets"
OUT = ROOT / "assets"
FONT = '"Segoe UI", system-ui, -apple-system, "Noto Sans", "DejaVu Sans", Arial, sans-serif'
STAR = "M0-10L2.5-2.5L10 0L2.5 2.5L0 10L-2.5 2.5L-10 0L-2.5-2.5Z"
BRAND = {"pterodactyl": "#10539F", "blockbench": "#1E93D9", "discord": "#5865F2"}
GLOW = {"mysql", "mariadb", "pterodactyl"}  # dark logos that need a light halo
TILE_BLUR = 6      # blur radius of the texture inside tiles
TILE_DARK = 0.76   # darkness of the layer over the tile texture
_ids = itertools.count()

CSS = """
.P-h{font-family:FONT;font-weight:700;letter-spacing:3px;fill:#9e6bff;font-size:30px}
.P-m{font-family:FONT;font-weight:600;letter-spacing:2px;fill:#ffffff;fill-opacity:.75;font-size:22px}
.P-t{font-family:FONT;font-weight:700;letter-spacing:1px;fill:#ffffff;font-size:22px}
.P-a{font-family:FONT;font-weight:700;letter-spacing:1px;fill:#9e6bff;font-size:22px}
.P-b{font-family:FONT;font-weight:700;letter-spacing:1px;fill:#000000;font-size:22px}
.P-float{animation:P-float 6s ease-in-out infinite}
.P-tw{transform-box:fill-box;transform-origin:50% 50%;animation:P-tw 5s ease-in-out infinite}
.P-spin{transform-box:fill-box;transform-origin:50% 50%;animation:P-spin 30s linear infinite}
.P-hl{animation:P-hl 8s ease-in-out infinite}
.P-shine{animation:P-shine 6s ease-in-out infinite}
.P-eye{animation:P-eye 3s ease-in-out infinite}
.P-body{transform-box:fill-box;transform-origin:50% 100%;animation:P-br 3.8s ease-in-out infinite}
.P-drift{transform-box:fill-box;transform-origin:50% 50%;animation:P-drift 36s ease-in-out infinite}
.P-run{animation:P-run 9s linear infinite}
.P-rise{animation:P-rise 9s linear infinite}
.P-pop{transform-box:fill-box;transform-origin:50% 50%;animation:P-pop 5s ease-in-out infinite}
@keyframes P-float{0%,30%,100%{transform:translateY(0)}15%{transform:translateY(-4px)}}
@keyframes P-tw{0%,40%,100%{opacity:1;transform:scale(1)}70%{opacity:.35;transform:scale(.55)}}
@keyframes P-spin{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
@keyframes P-hl{0%,25%,100%{opacity:.15}12%{opacity:1}}
@keyframes P-shine{0%,60%{transform:translateX(0)}100%{transform:translateX(1150px)}}
@keyframes P-eye{0%,100%{opacity:1}50%{opacity:.45}}
@keyframes P-br{0%,55%,100%{transform:scale(1,1)}28%{transform:scale(1.05,.95)}}
@keyframes P-drift{0%,100%{transform:scale(1.08) translate(-14px,-6px)}50%{transform:scale(1.08) translate(14px,6px)}}
@keyframes P-run{from{stroke-dashoffset:0}to{stroke-dashoffset:-1000}}
@keyframes P-rise{0%{transform:translateY(0);opacity:0}12%{opacity:.8}80%{opacity:.5}100%{transform:translateY(-240px);opacity:0}}
@keyframes P-pop{0%,60%,100%{transform:scale(1)}30%{transform:scale(1.07)}}
"""


def css(p):
    return "<style>" + CSS.replace("P-", p + "-").replace("FONT", FONT) + "</style>"


def _jpeg(img, q):
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=q, optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def texture(h):
    """Banner-based texture for a panel 850 x h: (lightly blurred, tile blur) as base64 JPEG."""
    base = Image.open(OUT / "banner-static.png").convert("L").resize((850, 340), Image.LANCZOS)
    canvas = Image.new("L", (850, h))
    y, flip = 0, False
    while y < h:
        canvas.paste(ImageOps.flip(base) if flip else base, (0, y))
        y, flip = y + 340, not flip
    sharp = canvas.filter(ImageFilter.GaussianBlur(1.2))
    blur = canvas.filter(ImageFilter.GaussianBlur(TILE_BLUR)).resize((425, max(1, h // 2)), Image.BILINEAR)
    return _jpeg(sharp, 50), _jpeg(blur, 60)


def texture_defs(p, h):
    """<defs> content: panel clip, the tile texture and the halo filter for dark logos."""
    _, blur = texture(h)
    return (f'<clipPath id="{p}-pc"><rect x="2" y="2" width="846" height="{h - 4}" rx="14"/></clipPath>'
            f'<image id="{p}-bl" width="850" height="{h}" preserveAspectRatio="none" href="data:image/jpeg;base64,{blur}"/>'
            f'<filter id="{p}-lg" x="-30%" y="-30%" width="160%" height="160%">'
            '<feGaussianBlur in="SourceAlpha" stdDeviation="3" result="b"/>'
            '<feFlood flood-color="#ffffff" flood-opacity=".95"/><feComposite in2="b" operator="in" result="g"/>'
            '<feMerge><feMergeNode in="g"/><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


def texture_bg(p, h):
    """Panel background: lightly blurred texture, darkened, slowly drifting."""
    sharp, _ = texture(h)
    return (f'<g clip-path="url(#{p}-pc)"><image class="{p}-drift" width="850" height="{h}" preserveAspectRatio="none" href="data:image/jpeg;base64,{sharp}"/>'
            f'<rect width="850" height="{h}" fill="#000000" opacity=".74"/></g>')


def particles(p, h, n=12):
    """Small mana particles rising inside the panel."""
    out = []
    for i in range(n):
        x = 40 + (i * 67) % 770
        y = h - 20 - (i * 53) % max(h - 120, 40)
        r = 1.5 + (i % 3)
        fill = "#9e6bff" if i % 2 else "#ffffff"
        out.append(f'<circle class="{p}-rise" style="animation-duration:{7 + (i % 5) * 1.3:.1f}s;animation-delay:-{i * 0.9:.1f}s" '
                   f'cx="{x}" cy="{y}" r="{r}" fill="{fill}" opacity=".5"/>')
    return f'<g clip-path="url(#{p}-pc)">' + "".join(out) + "</g>"


def glass(p, x, y, w, h, rx=12):
    """Frosted fill for an inner tile at panel position (x, y)."""
    n = next(_ids)
    return (f'<clipPath id="{p}-g{n}"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>'
            f'<g clip-path="url(#{p}-g{n})"><use href="#{p}-bl" x="{-x}" y="{-y}"/>'
            f'<rect width="{w}" height="{h}" fill="#000000" opacity="{TILE_DARK}"/></g>')


def icon(name, x, y, size, p):
    """Logo in its original colours, always in a size x size square, no backing plate."""
    raw = (ICONS / f"{name}.svg").read_text(encoding="utf-8")
    vb = re.search(r'viewBox="([^"]+)"', raw).group(1)
    inner = re.search(r"<svg[^>]*>(.*)</svg>", raw, re.S).group(1)
    inner = re.sub(r"<title>.*?</title>", "", inner, flags=re.S)
    pre = f"{p}-{name}-"
    inner = re.sub(r'id="([^"]+)"', lambda m: f'id="{pre}{m.group(1)}"', inner)
    inner = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{pre}{m.group(1)})", inner)
    inner = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{pre}{m.group(1)}"', inner)
    fill = f' fill="{BRAND[name]}"' if name in BRAND else ""
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="{vb}"{fill}>{inner}</svg>'


def live_icon(name, x, y, size, p):
    """Icon with a gentle pulse; dark logos also get a light halo."""
    n = next(_ids)
    flt = f' filter="url(#{p}-lg)"' if name in GLOW else ""
    return (f'<g{flt}><g class="{p}-pop" style="animation-delay:-{(n % 7) * 0.7:.1f}s">'
            + icon(name, x, y, size, p) + "</g></g>")


def star(x, y, s, fill="#9e6bff", cls="", delay=0.0, extra=""):
    c = f' class="{cls}" style="animation-delay:-{delay}s"' if cls else ""
    return f'<g transform="translate({x} {y}) scale({s})"><path{c} d="{STAR}" fill="{fill}"{extra}/></g>'


def rank(cx, y, n, total=5):
    out = []
    for i in range(total):
        x = cx - (total - 1) * 10 + i * 20
        if i < n:
            out.append(star(x, y, 0.8))
        else:
            out.append(star(x, y, 0.8, "none", extra=' stroke="#ffffff" stroke-opacity=".4" stroke-width="1.5"'))
    return "".join(out)


def text(cls, x, y, s, fit=None, anchor="middle"):
    tl = f' textLength="{fit}" lengthAdjust="spacingAndGlyphs"' if fit else ""
    return f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}"{tl}>{s}</text>'


def frame(p, h, label, title, body, defs=""):
    return (
        f'<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 850 {h}" role="img" aria-label="{label}">\n'
        f"<title>{title}</title>\n{css(p)}\n<defs>{defs}{texture_defs(p, h)}</defs>\n"
        f'<rect x="2" y="2" width="846" height="{h - 4}" rx="14" fill="#000000"/>\n'
        + texture_bg(p, h) + "\n" + particles(p, h) + "\n"
        f'<rect x="2" y="2" width="846" height="{h - 4}" rx="14" fill="none" stroke="#9e6bff" stroke-width="2"/>\n'
        f'<rect class="{p}-run" x="2" y="2" width="846" height="{h - 4}" rx="14" fill="none" stroke="#ffffff" stroke-opacity=".9" '
        'stroke-width="2" stroke-linecap="round" pathLength="1000" stroke-dasharray="70 930"/>\n'
        f'<text class="{p}-h" x="24" y="52">{title.upper()}</text>\n'
        f'<rect x="24" y="64" width="802" height="2" fill="#9e6bff" opacity=".5"/>\n'
        + star(760, 38, 1.0, "#9e6bff", f"{p}-tw", 0.0)
        + star(796, 46, 0.6, "#ffffff", f"{p}-tw", 1.7)
        + star(728, 46, 0.5, "#ffffff", f"{p}-tw", 3.1)
        + "\n" + body + "\n</svg>\n"
    )


def tile(p, x, y, size, logo, name, i, fit=None, sub=None):
    """Square tile: square logo, name, extra line (rank or role)."""
    plate = round(size * (0.46 if sub else 0.58))
    px = (size - plate) / 2
    top = 14 if sub else round((size - plate - 36) / 2)
    ny = top + plate + 28
    extra = sub(size / 2, ny) if sub else ""
    return (
        f'<g transform="translate({x} {y})"><g class="{p}-float" style="animation-delay:-{i * 0.75:.2f}s">'
        + glass(p, x, y, size, size)
        + f'<rect width="{size}" height="{size}" rx="12" fill="#ffffff" fill-opacity=".05" stroke="#9e6bff" stroke-opacity=".7" stroke-width="1.5"/>'
        f'<rect class="{p}-hl" style="animation-delay:-{i}s" width="{size}" height="{size}" rx="12" fill="none" stroke="#9e6bff" stroke-width="3" opacity=".15"/>'
        + logo(px, top, plate) + text(f"{p}-t", size / 2, ny, name, fit) + extra + "</g></g>"
    )


def bare_icon(name, p):
    def f(px, py, plate):
        return live_icon(name, px, py, plate, p)
    return f


def b64png(path, size, resample):
    img = Image.open(path).convert("RGBA").resize((size, size), resample)
    buf = io.BytesIO()
    img.save(buf, "PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode()


def slime(p, x, y, s):
    return (
        f'<g transform="translate({x} {y}) scale({s})"><ellipse cx="0" cy="22" rx="52" ry="7" fill="#9e6bff" opacity=".25"/><g class="{p}-body">'
        '<path d="M-60 0C-60-50-30-78 0-78C30-78 60-50 60 0C60 14 40 20 0 20C-40 20-60 14-60 0Z" fill="#9e6bff" fill-opacity=".85" stroke="#9e6bff" stroke-width="3"/>'
        '<ellipse cx="-24" cy="-50" rx="12" ry="6" transform="rotate(-30 -24 -50)" fill="#ffffff" opacity=".9"/>'
        '<ellipse cx="-16" cy="-24" rx="5" ry="9" fill="#000000"/><ellipse cx="16" cy="-24" rx="5" ry="9" fill="#000000"/>'
        '<circle cx="-15" cy="-29" r="1.6" fill="#ffffff"/><circle cx="17" cy="-29" r="1.6" fill="#ffffff"/></g></g>'
    )


def skills():
    p, S, G = "sk", 149, 14.25
    b = []
    b.append(
        '<g transform="translate(24 84)">'
        + glass(p, 24, 84, 802, 150)
        + '<rect width="802" height="150" rx="12" fill="#ffffff" fill-opacity=".05" stroke="#9e6bff" stroke-width="2"/>'
        '<rect x="6" y="6" width="790" height="138" rx="8" fill="none" stroke="#9e6bff" stroke-opacity=".6" stroke-width="1.5"/>'
        + live_icon("python", 24, 24, 102, p)
        + f'<text class="{p}-t" x="150" y="62" style="font-size:38px;letter-spacing:3px">PYTHON</text>'
        + "".join(star(162 + i * 30, 88, 1.2, "#9e6bff", f"{p}-tw", i * 0.6) for i in range(5))
        + '<rect x="150" y="106" width="220" height="30" rx="6" fill="#9e6bff"/>'
        + text(f"{p}-b", 260, 129, "UNIQUE SKILL")
        + star(560, 40, 1.0, "#ffffff", f"{p}-tw", 0.5) + star(620, 100, 0.8, "#9e6bff", f"{p}-tw", 2.2)
        + slime(p, 716, 112, 0.75)
        + f'<g clip-path="url(#{p}-clip)"><polygon class="{p}-shine" points="-250,0 -200,0 -280,150 -330,150" fill="#ffffff" opacity=".22"/></g></g>'
    )
    langs = [("javascript", "JAVASCRIPT", 4), ("typescript", "TYPESCRIPT", 4), ("html5", "HTML5", 3), ("css3", "CSS", 3), ("php", "PHP", 3)]
    infra = [("mysql", "MYSQL", 3), ("mariadb", "MARIADB", 3), ("pterodactyl", "PTERODACTYL", 4)]
    b.append(f'<text class="{p}-m" x="24" y="272">LANGUAGES</text>')
    for i, (ic, nm, r) in enumerate(langs):
        b.append(tile(p, 24 + i * (S + G), 284, S, bare_icon(ic, p), nm, i,
                      133 if len(nm) > 8 else None, lambda cx, ny, r=r: rank(cx, ny + 20, r)))
    b.append(f'<text class="{p}-m" x="24" y="471">DATABASES AND HOSTING</text>')
    for i, (ic, nm, r) in enumerate(infra):
        b.append(tile(p, 24 + i * (S + G), 483, S, bare_icon(ic, p), nm, i + 5,
                      133 if len(nm) > 8 else None, lambda cx, ny, r=r: rank(cx, ny + 20, r)))
    defs = f'<clipPath id="{p}-clip"><rect width="802" height="150" rx="12"/></clipPath>'
    return frame(p, 656, "Skills. Unique skill: Python. Languages: JavaScript, TypeScript, HTML5, CSS, PHP. Databases and hosting: MySQL, MariaDB, Pterodactyl.",
                 "Skills", "\n".join(b), defs)


def tools():
    p, S, G = "tl", 188, 16.67
    items = [("photoshop", "PHOTOSHOP", None), ("aftereffects", "AFTER EFFECTS", 166),
             ("premierepro", "PREMIERE PRO", 166), ("blockbench", "BLOCKBENCH", None)]
    b = [tile(p, round(24 + i * (S + G), 1), 84, S, bare_icon(ic, p), nm, i * 2, fit)
         for i, (ic, nm, fit) in enumerate(items)]
    return frame(p, 296, "Tools: Photoshop, After Effects, Premiere Pro and Blockbench.", "Tools", "\n".join(b))


def guilds():
    p, S, G = "gd", 188, 16.67
    items = [("fanth", "FANTH", "SP. Z O.O.", None, Image.LANCZOS),
             ("hodowlarp", "HODOWLARP", "DEVELOPER", None, Image.NEAREST),
             ("fantasium", "FANTASIUM", "BOARD MEMBER", 166, Image.LANCZOS),
             ("naszeanime", "NASZEANIME", "ADMINISTRATOR", 166, Image.LANCZOS)]
    b = []
    for i, (f, nm, role, fit, rs) in enumerate(items):
        data = b64png(SRC / "logos" / f"{f}.png", 160, rs)
        pix = ' style="image-rendering:pixelated"' if rs == Image.NEAREST else ""

        def logo(px, py, plate, data=data, pix=pix, i=i):
            return (f'<g class="{p}-pop" style="animation-delay:-{i * 1.2:.1f}s">'
                    f'<image x="{px}" y="{py}" width="{plate}" height="{plate}" preserveAspectRatio="xMidYMid meet"{pix} '
                    f'href="data:image/png;base64,{data}"/></g>')

        b.append(tile(p, round(24 + i * (S + G), 1), 84, S, logo, nm, i * 2, None,
                      lambda cx, ny, role=role, fit=fit: text(f"{p}-a", cx, ny + 28, role, fit)))
    return frame(p, 296, "Guilds: Fanth sp. z o.o., HodowlaRP (developer), Fantasium (board member), NaszeAnime (administrator).", "Guilds", "\n".join(b))


def bots():
    p = "bt"
    names = [("HACAL", "PRZYSTANEK MELANCHOLIA"), ("347", ""), ("VELDOA", ""), ("HODOWLARP", ""), ("KRUL TEPES", ""), ("PARROT", "")]
    b = [f'<text class="{p}-m" x="24" y="96">DISCORD BOTS I BUILT OR CO-CREATED</text>']
    for i, (n1, n2) in enumerate(names):
        x, y = 24 + (i % 2) * 409, 112 + (i // 2) * 106
        direction = "reverse" if i % 2 else "normal"
        robot = (
            f'<circle class="{p}-spin" style="animation-duration:{14 + i * 3}s;animation-direction:{direction}" cx="46" cy="46" r="34" fill="none" stroke="#9e6bff" stroke-width="1.5" stroke-dasharray="5 8" opacity=".8"/>'
            f'<g class="{p}-pop" style="animation-delay:-{i * 0.8:.1f}s">'
            '<line x1="46" y1="22" x2="46" y2="30" stroke="#ffffff" stroke-width="2"/><circle cx="46" cy="20" r="3" fill="#9e6bff"/>'
            '<rect x="28" y="30" width="36" height="28" rx="7" fill="#000000" stroke="#ffffff" stroke-width="2"/>'
            f'<g class="{p}-eye" style="animation-delay:-{i * 0.5}s"><circle cx="39" cy="43" r="4" fill="#9e6bff"/><circle cx="53" cy="43" r="4" fill="#9e6bff"/></g>'
            '<line x1="40" y1="52" x2="52" y2="52" stroke="#ffffff" stroke-width="2" stroke-opacity=".6"/></g>'
        )
        if n2:
            txt = text(f"{p}-t", 96, 40, n1, None, "start") + text(f"{p}-a", 96, 70, n2, 280, "start")
        else:
            txt = text(f"{p}-t", 96, 54, n1, None, "start")
        b.append(
            f'<g transform="translate({x} {y})"><g class="{p}-float" style="animation-delay:-{i}s">'
            + glass(p, x, y, 393, 92)
            + '<rect width="393" height="92" rx="12" fill="#ffffff" fill-opacity=".05" stroke="#9e6bff" stroke-opacity=".7" stroke-width="1.5"/>'
            f'<rect class="{p}-hl" style="animation-delay:-{i * 1.3:.1f}s" width="393" height="92" rx="12" fill="none" stroke="#9e6bff" stroke-width="3" opacity=".15"/>'
            + robot + txt + "</g></g>"
        )
    return frame(p, 440, "Discord bots I built or co-created: Hacal - Przystanek Melancholia, 347, Veldoa, HodowlaRP, Krul Tepes, Parrot.", "Summoned servants", "\n".join(b))


if __name__ == "__main__":
    for name, fn in (("skills", skills), ("tools", tools), ("guilds", guilds), ("bots", bots)):
        path = OUT / f"{name}.svg"
        path.write_text(fn(), encoding="utf-8", newline="\n")
        print(name, path.stat().st_size, "B")
