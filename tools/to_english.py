"""One-off: switch the hand-edited panels, the header builder and the README template to English,
add the banner texture to the hand-edited panels and align their left margin to 24 px.

Safe to run more than once.
"""
import re
from pathlib import Path

from build_panels import texture_bg, texture_defs

ROOT = Path(__file__).resolve().parent.parent
A = ROOT / "assets"
T = ROOT / "tools"

PANEL = re.compile(r'<rect x="2" y="2" width="846" height="(\d+)" rx="14" fill="#000000"( stroke="#9e6bff" stroke-width="2")?/>')
INNER = re.compile(r'\s*<rect x="[78]" y="[78]" width="83[46]" height="\d+" rx="10" fill="none" stroke="#ffffff"[^>]*/>')


def add_texture(svg, p):
    if f'id="{p}-pc"' in svg:
        return svg
    m = PANEL.search(svg)
    h = int(m.group(1)) + 4
    new = (f'<defs>{texture_defs(p, h)}</defs>\n'
           f'<rect x="2" y="2" width="846" height="{h - 4}" rx="14" fill="#000000"/>\n'
           + texture_bg(p, h))
    if m.group(2):
        new += f'\n<rect x="2" y="2" width="846" height="{h - 4}" rx="14" fill="none" stroke="#9e6bff" stroke-width="2"/>'
    return svg[:m.start()] + new + svg[m.end():]


def swap(svg, pairs):
    for a, b in pairs:
        svg = svg.replace(a, b)
    return svg


def line_edit(svg, rules):
    """rules: list of (marker, [(old, new), ...]) applied only to lines containing marker."""
    out = []
    for line in svg.split("\n"):
        for marker, pairs in rules:
            if marker in line:
                for a, b in pairs:
                    line = line.replace(a, b)
        out.append(line)
    return "\n".join(out)


def status(svg):
    svg = re.sub(r'aria-label="[^"]*"', 'aria-label="Status window: name 347Aza (Janek), race slime programmer, class programmer and community manager, main skill Python, level 21, HP and MP bars"', svg, 1)
    svg = swap(svg, [
        ("<title>Okno statusu</title>", "<title>Status window</title>"),
        (">OKNO STATUSU<", ">STATUS WINDOW<"), (">IMIE<", ">NAME<"), (">RASA<", ">RACE<"),
        (">SLIME-PROGRAMISTA<", ">SLIME PROGRAMMER<"), (">KLASA<", ">CLASS<"),
        (">PROGRAMISTA · COMMUNITY MANAGER<", ">PROGRAMMER · COMMUNITY MANAGER<"),
        (">GLOWNA UMIEJETNOSC<", ">MAIN SKILL<"), (">POZIOM<", ">LEVEL<"),
        ('x="32" y=', 'x="24" y='),
        ('translate(44 42) scale(1.4)', 'translate(38 42) scale(1.4)'),
        ('class="st-t st-h" x="70"', 'class="st-t st-h" x="64"'),
        ('x="84" y="276" width="326"', 'x="76" y="276" width="334"'),
        ('x="492" y="276" width="326"', 'x="492" y="276" width="334"'),
        ('x="84" y="276" width="277"', 'x="76" y="276" width="285"'),
    ])
    return svg


def world_voice(svg):
    svg = re.sub(r'aria-label="[^"]*"', 'aria-label="World Voice: Notice. New visitor detected. Programmer and community manager. Unique skill: Python."', svg, 1)
    svg = re.sub(r"<title>[^<]*</title>", "<title>World Voice - system message</title>", svg, 1)
    svg = svg.replace(">GLOS SWIATA<", ">WORLD VOICE<")
    svg = line_edit(svg, [
        ("UWAGA. WYKRYTO", [('textLength="676"', 'textLength="544"'),
                            ("UWAGA. WYKRYTO NOWEGO ODWIEDZAJACEGO.", "NOTICE. NEW VISITOR DETECTED.")]),
        ('id="wv-c1"', [('width="692"', 'width="560"')]),
        (".wv-clip1 {", [("steps(41, end)", "steps(33, end)")]),
        (".wv-cur1 {", [("steps(41, end)", "steps(33, end)")]),
        ("@keyframes wv-cur1", [("-676px", "-544px")]),
        ("wv-cur wv-cur1", [('x="776"', 'x="644"')]),
        ("PROGRAMISTA", [("PROGRAMISTA", "PROGRAMMER")]),
        ("UNIKALNA UMIEJETNOSC", [('textLength="544"', 'textLength="412"'),
                                  ("UNIKALNA UMIEJETNOSC: PYTHON.", "UNIQUE SKILL: PYTHON.")]),
        ('id="wv-c3"', [('width="560"', 'width="428"')]),
        (".wv-clip3 {", [("steps(33, end)", "steps(25, end)")]),
        (".wv-cur3 {", [("steps(33, end)", "steps(25, end)")]),
        ("@keyframes wv-cur3", [("-544px", "-412px")]),
        ("wv-cur wv-cur3", [('x="644"', 'x="512"')]),
    ])
    return svg


def discord(svg):
    svg = re.sub(r'aria-label="[^"]*"', 'aria-label="Thought communication: Discord, username deadlyfists"', svg, 1)
    svg = re.sub(r"<title>[^<]*</title>", "<title>Contact on Discord: deadlyfists</title>", svg, 1)
    return svg.replace(">KOMUNIKACJA MYSLOWA<", ">THOUGHT COMMUNICATION<")


def footer(svg):
    svg = re.sub(r'aria-label="[^"]*"', 'aria-label="Profile footer: sleeping slime, Thanks for visiting, 347Aza Janek"', svg, 1)
    svg = re.sub(r"<title>[^<]*</title>", "<title>Thanks for visiting</title>", svg, 1)
    return svg.replace(">DZIEKI ZA ODWIEDZINY<", ">THANKS FOR VISITING<")


def header_builder(src):
    src = re.sub(r'aria-label="347Aza, Janek[^"]*"', 'aria-label="347Aza, Janek, age 21. Programmer, community manager, graphics and video editing, Minecraft models."', src, 1)
    return swap(src, [
        ("<title>347Aza - nagłówek profilu</title>", "<title>347Aza - profile header</title>"),
        (">JANEK · 21 LAT<", ">JANEK · AGE 21<"),
        ('textLength="480" lengthAdjust="spacingAndGlyphs">PROGRAMISTA · COMMUNITY MANAGER',
         'textLength="470" lengthAdjust="spacingAndGlyphs">PROGRAMMER · COMMUNITY MANAGER'),
        (">GRAFIKA I MONTAŻ<", ">GRAPHICS AND VIDEO EDITING<"),
        (">MODELE DO MINECRAFTA<", ">MINECRAFT MODELS<"),
    ])


ALTS = {
    "header": "347Aza, Janek, age 21. Programmer, community manager, graphics and video editing, Minecraft models.",
    "world-voice": "World Voice: Notice. New visitor detected. Programmer and community manager. Unique skill: Python.",
    "status": "Status window. Name: 347Aza (Janek). Race: slime programmer. Class: programmer and community manager. Main skill: Python. Level: 21.",
    "skills": "Skills. Unique skill: Python. Languages: JavaScript, TypeScript, HTML5, CSS, PHP. Databases and hosting: MySQL, MariaDB, Pterodactyl.",
    "tools": "Tools: Photoshop, After Effects, Premiere Pro, Blockbench.",
    "bots": "Discord bots I built or co-created: Hacal - Przystanek Melancholia, 347, Veldoa, HodowlaRP, Krul Tepes, Parrot.",
    "guilds": "Fanth sp. z o.o., HodowlaRP (developer), Fantasium (board member), NaszeAnime (administrator).",
    "footer": "Thanks for visiting. 347Aza, Janek.",
}


def readme_builder(src):
    for name, alt in ALTS.items():
        src = re.sub(rf'(src="assets/{name}\.svg" width="100%" alt=")[^"]*"', lambda m, alt=alt: m.group(1) + alt + '"', src)
    src = swap(src, [
        ("{{Umiejętności}}", "{{Skills}}"), ("{{Narzędzia}}", "{{Tools}}"),
        ("{{Przywołane sługi}}", "{{Summoned servants}}"), ("{{Gildie}}", "{{Guilds}}"),
        ("{{Kontakt}}", "{{Contact}}"),
    ])
    src = re.sub(
        r"<sub>.*?</sub>",
        "<sub>{{Vibe inspired by}} That Time I Got Reincarnated as a Slime. {{A fan project, the panels and the slime are my own.}}"
        "<br>{{Technology and site logos are trademarks of their owners and only show what I use and where I work.}}</sub>",
        src, flags=re.S)
    return src


if __name__ == "__main__":
    for name, p, fn in (("status", "st", status), ("world-voice", "wv", world_voice),
                        ("discord-card", "dc", discord), ("footer", "ft", footer)):
        path = A / f"{name}.svg"
        svg = fn(path.read_text(encoding="utf-8"))
        svg = INNER.sub("", svg)
        svg = add_texture(svg, p)
        path.write_text(svg, encoding="utf-8", newline="\n")
        print("panel:", path.name, path.stat().st_size, "B")
    for fname, fn in (("build_header.py", header_builder), ("build_readme.py", readme_builder)):
        path = T / fname
        path.write_text(fn(path.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
        print("source:", fname)
