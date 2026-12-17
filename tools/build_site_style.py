"""Profil w stylu 347aza.pl: hero z warstw bannera + panele w palecie strony.
Uruchom: python tools/build_site_style.py <ścieżka do static/img strony>"""
import base64, io, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMG = Path(sys.argv[1])
OUT = ROOT / "assets"
BG, DEEP, LINE, T1, T2, T3, ACC = "#0c0c10", "#08080b", "rgba(245,244,241,.08)", "#f5f4f1", "#a8a7a3", "#6c6b68", "#9e6bff"
SANS = "'Segoe UI',system-ui,-apple-system,'Noto Sans',Arial,sans-serif"
MONO = "'Geist Mono','JetBrains Mono',ui-monospace,Consolas,monospace"
W = 850


def b64(path, size=None, q=82):
    im = Image.open(path).convert("RGBA")
    if size:
        im = im.resize(size, Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=q)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def frame(h, body, label, extra_css=""):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" role="img" aria-label="{label}">
<style>
.s{{font-family:{SANS}}}.m{{font-family:{MONO}}}
.t1{{fill:{T1}}}.t2{{fill:{T2}}}.t3{{fill:{T3}}}.ac{{fill:{ACC}}}
@keyframes blink{{50%{{opacity:0}}}}.caret{{animation:blink 1.1s steps(1) infinite}}
@keyframes sweep{{0%{{transform:translateX(-{W}px)}}60%,100%{{transform:translateX({W}px)}}}}
.sw{{animation:sweep 7s cubic-bezier(.45,0,.25,1) infinite}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
{extra_css}
</style>
<defs><linearGradient id="g" x1="0" x2="1"><stop offset=".3" stop-color="{ACC}" stop-opacity="0"/><stop offset=".5" stop-color="#c9b0ff"/><stop offset=".7" stop-color="{ACC}" stop-opacity="0"/></linearGradient>
<clipPath id="c"><rect width="{W}" height="{h}" rx="14"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{h}" fill="{BG}"/>{body}
<rect class="sw" x="0" y="0" width="{W}" height="1" fill="url(#g)"/></g>
<rect x=".5" y=".5" width="{W-1}" height="{h-1}" rx="14" fill="none" stroke="{LINE}"/>
</svg>'''


def eyebrow(x, y, txt):
    return f'<text x="{x}" y="{y}" class="m t3" font-size="13"><tspan class="ac">// </tspan>{txt}</text>'


# ---------- hero: warstwy bannera, delikatny dryf jak paralaksa na stronie ----------
H = 340
bn = IMG / "banner"
layers = [  # nazwa, x%, y%, w%, h%, animacja
    ("background", 0, -4, 100, 108, "drift 22s"),
    ("character", 0, 0, 61, 100, "fl1 9s"),
    ("ink", 49, 21.25, 26.9, 34.5, "fl2 11s"),
    ("347aza", 48.5, 21, 51.5, 70, "fl2 10s"),
    ("star", 71, 60, 11.6, 33, "sp1 14s"),
    ("star-small", 85.3, 22, 8.4, 23, "sp2 12s"),
]
imgs = []
for n, x, y, w, h, anim in layers:
    src = bn / ("background-960.webp" if n == "background" else f"{n}.webp")
    pw, ph = W * w / 100, H * h / 100
    data = b64(src, (int(pw), int(ph)), 62 if n == "background" else 72)
    box = f'transform-box:fill-box;transform-origin:center'
    imgs.append(f'<image href="{data}" x="{W*x/100:.1f}" y="{H*y/100:.1f}" width="{pw:.1f}" height="{ph:.1f}" preserveAspectRatio="none" style="animation:{anim} ease-in-out infinite alternate;{box}"/>')
hero_css = """
@keyframes drift{to{transform:translate(-8px,3px) scale(1.02)}}
@keyframes fl1{to{transform:translate(-6px,2px)}}
@keyframes fl2{to{transform:translate(7px,-3px)}}
@keyframes sp1{to{transform:rotate(-14deg)}}
@keyframes sp2{to{transform:rotate(12deg)}}"""
shade = f'''<defs><linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#0c0c10" stop-opacity=".55"/><stop offset=".5" stop-color="#0c0c10" stop-opacity=".1"/><stop offset="1" stop-color="#0c0c10" stop-opacity="0"/></linearGradient>
<linearGradient id="sv" x1="0" y1="0" x2="0" y2="1"><stop offset=".6" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#sh)"/><rect width="{W}" height="{H}" fill="url(#sv)"/>'''
hero_body = "".join(imgs) + shade + f'''
<text x="32" y="300" class="m t2" font-size="15"><tspan class="ac">$ </tspan>developer · community architect · gfx &amp; video · minecraft models<tspan class="caret t2">▍</tspan></text>'''
(OUT / "hero.svg").write_text(frame(H, hero_body, "347Aza banner. Programmer, community manager, graphics and video editing, Minecraft models.", hero_css), encoding="utf-8")

# ---------- about / status ----------
rows = [("name", "347Aza · Janek"), ("age", "21"), ("role", "developer · admin team lead · community architect"),
        ("main skill", "Python"), ("works at", "Fanth sp. z o.o."), ("also", "RAID infrastructure, graphics, video, MC models"),
        ("status", "open to projects")]
body = eyebrow(32, 44, "about") + f'<text x="32" y="80" class="s t1" font-size="26" font-weight="500">Builds bots, panels and sites for communities</text>'
for i, (k, v) in enumerate(rows):
    y = 124 + i * 28
    body += f'<text x="32" y="{y}" class="m t3" font-size="13">{k}</text><text x="180" y="{y}" class="m t1" font-size="14">{v}</text>'
body += f'<circle cx="171" cy="{124+6*28-5}" r="3.5" fill="#3ddc84"><animate attributeName="opacity" values="1;.35;1" dur="2.4s" repeatCount="indefinite"/></circle>'
(OUT / "about.svg").write_text(frame(328, body, "About: 347Aza, Janek, 21. Programmer and community manager. Main skill Python. Open to projects."), encoding="utf-8")

# ---------- skills: kafelki jak na stronie ----------
ICONS = ROOT / "tools" / "icons"
groups = [("languages", ["python", "javascript", "typescript", "html5", "css3", "php"]),
          ("data &amp; hosting", ["mysql", "mariadb", "pterodactyl", "discord", "raid"]),
          ("tools", ["photoshop", "aftereffects", "premierepro", "blockbench"])]
NAMES = {"python": "Python", "javascript": "JavaScript", "typescript": "TypeScript", "html5": "HTML5", "css3": "CSS",
         "php": "PHP", "mysql": "MySQL", "mariadb": "MariaDB", "pterodactyl": "Pterodactyl", "discord": "discord.js", "raid": "RAID infra",
         "photoshop": "Photoshop", "aftereffects": "After Effects", "premierepro": "Premiere Pro", "blockbench": "Blockbench"}
body, y = eyebrow(32, 44, "skills"), 72
for gname, items in groups:
    body += f'<text x="32" y="{y+4}" class="m t3" font-size="12">{gname}</text>'
    y += 16
    for i, k in enumerate(items):
        x = 32 + i * 132
        raw = (ICONS / f"{k}.svg").read_text(encoding="utf-8") if (ICONS / f"{k}.svg").exists() else '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="#f5f4f1" stroke-width="1.6"><rect x="3" y="4" width="18" height="5" rx="1"/><rect x="3" y="10" width="18" height="5" rx="1"/><rect x="3" y="16" width="18" height="5" rx="1"/><circle cx="7" cy="6.5" r=".8" fill="#9e6bff"/><circle cx="7" cy="12.5" r=".8" fill="#9e6bff"/><circle cx="7" cy="18.5" r=".8" fill="#9e6bff"/></svg>'
        raw = raw.replace("#00618A", "#4fa3d1").replace("#003545", "#c49a6c")
        if "fill=" not in raw and "fill:" not in raw:
            raw = raw.replace("<svg", f'<svg fill="{T1}"', 1)
        ic = base64.b64encode(raw.encode()).decode()
        hl = ' stroke="' + ACC + '" stroke-opacity=".6"' if k == "python" else f' stroke="{LINE}"'
        body += (f'<rect x="{x}" y="{y}" width="124" height="40" rx="10" fill="{DEEP}"{hl}/>'
                 f'<image href="data:image/svg+xml;base64,{ic}" x="{x+12}" y="{y+11}" width="18" height="18"/>'
                 f'<text x="{x+38}" y="{y+25}" class="s t1" font-size="13">{NAMES[k]}</text>')
    y += 64
(OUT / "skills.svg").write_text(frame(y - 8, body, "Skills. Main: Python. JavaScript, TypeScript, HTML5, CSS, PHP. MySQL, MariaDB, Pterodactyl, discord.js. Photoshop, After Effects, Premiere Pro, Blockbench."), encoding="utf-8")

# ---------- work: boty i społeczności ----------
bots = ["Hacal · Przystanek Melancholia", "347", "Veldoa", "HodowlaRP", "HodowlaRP Ticket Bot", "Krul Tepes", "Parrot"]
guilds = [("Fanth sp. z o.o.", "employer"), ("HodowlaRP", "developer"), ("Fantasium", "board member"), ("NaszeAnime", "administrator")]
body = eyebrow(32, 44, "discord bots") + eyebrow(450, 44, "communities")
for i, b in enumerate(bots):
    body += f'<text x="32" y="{80+i*28}" class="m t3" font-size="13">{i+1:02d}</text><text x="64" y="{80+i*28}" class="s t1" font-size="15">{b}</text>'
for i, (g, r) in enumerate(guilds):
    body += f'<text x="450" y="{80+i*28}" class="s t1" font-size="15">{g}</text><text x="818" y="{80+i*28}" class="m t3" font-size="13" text-anchor="end">{r}</text>'
body += f'<rect x="425" y="60" width="1" height="192" fill="{LINE}"/>'
(OUT / "work.svg").write_text(frame(278, body, "Discord bots: Hacal, 347, Veldoa, HodowlaRP, Krul Tepes, Parrot. Communities: Fanth, HodowlaRP developer, Fantasium board member, NaszeAnime administrator."), encoding="utf-8")

# ---------- footer ----------
body = f'<text x="425" y="48" class="m t3" font-size="13" text-anchor="middle"><tspan class="ac">347Aza</tspan> © 2026 · 347aza.pl</text>'
(OUT / "footer.svg").write_text(frame(80, body, "347Aza, 2026, 347aza.pl"), encoding="utf-8")

for f in ["hero", "about", "skills", "work", "footer"]:
    print(f, (OUT / f"{f}.svg").stat().st_size // 1024, "KB")
# ---------- paczka grafik: narożniki, kruk, pióro, divider, scanlines + przycisk portfolio ----------
UI = IMG / "ui"
def ui(n, size, q=80): return b64(UI / n, size, q)
txt = (OUT / "hero.svg").read_text(encoding="utf-8")
extra = (f'<image href="{ui("scanlines.svg",None) if False else ""}" />' if False else "")
deco = (f'<image href="{ui("corner-top-left.webp",(120,120))}" x="0" y="0" width="90" height="90" opacity=".5"/>'
        f'<image href="{ui("corner-top-right.webp",(120,120))}" x="{W-90}" y="0" width="90" height="90" opacity=".5"/>'
        f'<image href="{ui("raven.webp",(90,90))}" x="-90" y="40" width="60" height="60" style="animation:fly 16s cubic-bezier(.45,0,.25,1) infinite"/>')
txt = txt.replace("@keyframes drift", "@keyframes fly{0%,70%{transform:translate(0,0)}100%{transform:translate(1050px,-60px)}}\n@keyframes drift")
txt = txt.replace('<text x="32" y="300"', deco + '<text x="32" y="300"', 1)
(OUT / "hero.svg").write_text(txt, encoding="utf-8")

div = (UI / "divider.svg").read_bytes()
(OUT / "divider.svg").write_bytes(div)

body = (f'<image href="{ui("feather.webp",(60,60))}" x="760" y="-40" width="40" height="40" style="animation:fall 9s ease-in infinite"/>'
        f'<text x="32" y="58" class="m t3" font-size="13"><tspan class="ac">// </tspan>portfolio</text>'
        f'<text x="32" y="92" class="s t1" font-size="24" font-weight="500">347aza.pl</text>'
        f'<rect x="640" y="44" width="178" height="44" rx="10" fill="{T1}"/>'
        f'<text x="729" y="72" class="s" font-size="15" font-weight="500" fill="{BG}" text-anchor="middle">Open portfolio →</text>')
(OUT / "portfolio.svg").write_text(frame(130, body, "Portfolio: 347aza.pl", "@keyframes fall{to{transform:translate(-60px,220px) rotate(80deg)}}"), encoding="utf-8")
for f in ["hero", "portfolio", "divider"]:
    print(f, (OUT / f"{f}.svg").stat().st_size // 1024, "KB")

# ---------- karty Discord + Spotify w ramce player-frame z paczki ----------
def uisvg(n): return "data:image/svg+xml;base64," + base64.b64encode((UI / n).read_bytes()).decode()
def tint(n, col):
    raw = (UI / n).read_text(encoding="utf-8")
    for c in ("#c7c7ce", "#ffffff", "#eee", "#fafafa"): raw = raw.replace(c, col)
    return "data:image/svg+xml;base64," + base64.b64encode(raw.encode()).decode()
def card(h, inner, label, css="", col=None):
    glow = (f'<defs><linearGradient id="tg" x1="0" x2="1"><stop offset="0" stop-color="{col}" stop-opacity=".22"/><stop offset=".6" stop-color="{col}" stop-opacity=".04"/></linearGradient></defs>'
            f'<rect width="{W}" height="{h}" fill="url(#tg)"/>') if col else ""
    body = (glow + f'<image href="{tint("player-frame.svg", col) if col else uisvg("player-frame.svg")}" x="8" y="8" width="{W-16}" height="{h-16}" preserveAspectRatio="none" opacity=".8"/>'
            f'<image href="{tint("card-corner.svg", col) if col else uisvg("card-corner.svg")}" x="{W-58}" y="14" width="40" height="40" opacity=".7"/>' + inner)
    return frame(h, body, label, css)
AV = IMG / "avatar.webp"
inner = (f'<defs><clipPath id="av"><rect x="40" y="40" width="80" height="80" rx="16"/></clipPath></defs>'
         f'<image href="{b64(AV,(160,160))}" x="40" y="40" width="80" height="80" clip-path="url(#av)"/>'
         f'<circle cx="116" cy="116" r="9" fill="{BG}"/><circle cx="116" cy="116" r="6" fill="#23A55A"/>'
         f'<image href="{tint("discord.svg","#5865F2")}" x="148" y="44" width="16" height="16"/>'
         f'<text x="172" y="57" class="m" font-size="12" fill="#8b95f7">discord · online</text>'
         f'<text x="148" y="92" class="s t1" font-size="24" font-weight="500">347Aza</text>'
         f'<text x="148" y="116" class="m t2" font-size="14">@deadlyfists</text>'
         f'<rect x="148" y="132" width="640" height="1" fill="#5865F2" opacity=".35"/>'
         f'<text x="148" y="160" class="s t1" font-size="14">Developer · admin team lead · community architect at Fanth.</text>'
         f'<text x="148" y="182" class="s t2" font-size="14">Builds bots, panels and sites for communities. Main skill: Python.</text>')
(OUT / "discord.svg").write_text(card(220, inner, "Discord: 347Aza, @deadlyfists, online. Developer, admin team lead, community architect at Fanth.", col="#5865F2"), encoding="utf-8")
inner = (f'<image href="{uisvg("vinyl.svg")}" x="40" y="30" width="96" height="96" style="animation:spin 8s linear infinite;transform-box:fill-box;transform-origin:center"/>'
         f'<image href="{tint("spotify.svg","#1DB954")}" x="160" y="40" width="16" height="16"/>'
         f'<text x="184" y="53" class="m" font-size="12" fill="#1db954">spotify</text>'
         f'<text x="160" y="86" class="s t1" font-size="20" font-weight="500">Now playing on 347aza.pl</text>'
         f'<text x="160" y="108" class="m t2" font-size="13">live track on the portfolio</text>'
         f'<rect x="160" y="122" width="400" height="3" rx="2" fill="{DEEP}"/>'
         f'<rect x="160" y="122" width="400" height="3" rx="2" fill="#1db954" style="animation:bar 6s linear infinite;transform-origin:160px 0"/>')
(OUT / "spotify.svg").write_text(card(156, inner, "Spotify: now playing on 347aza.pl",
    "@keyframes spin{to{transform:rotate(360deg)}}@keyframes bar{from{transform:scaleX(0)}to{transform:scaleX(1)}}", col="#1DB954"), encoding="utf-8")
print("cards ok")
