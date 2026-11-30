"""Składa README.md profilu. Napisy w {{...}} są zamieniane na kapitaliki Unicode.

Uruchomienie:  python tools/build_readme.py
Polskie znaki (ą ć ę ł ń ó ś ź ż) oraz q i x zostają zwykłymi literami,
bo nie mają kapitalików, które wyświetlają się wszędzie.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SC = dict(zip("abcdefghijklmnoprstuvwyz", "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘʀꜱᴛᴜᴠᴡʏᴢ"))
PL = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")


def small_caps(text: str) -> str:
    return "".join(SC.get(ch.lower(), ch) for ch in text.translate(PL))


TEMPLATE = """\
<p align="center">
  <img src="assets/header.svg" width="100%" alt="347Aza, Janek, age 21. Programmer, community manager, graphics and video editing, Minecraft models.">
</p>

<p align="center">
  <img src="assets/world-voice.svg" width="100%" alt="World Voice: Notice. New visitor detected. Programmer and community manager. Unique skill: Python.">
</p>


<p align="center"><img src="assets/divider.svg" width="100%" alt=""></p>

## {{Status}}

<p align="center">
  <img src="assets/status.svg" width="100%" alt="Status window. Name: 347Aza (Janek). Race: slime programmer. Class: programmer and community manager. Main skill: Python. Level: 21.">
</p>

<p align="center">
  <img src="assets/discord-card.svg" width="100%" alt="Discord: deadlyfists">
</p>

<p align="center">{{Discord}}: <code>deadlyfists</code></p>

<p align="center"><img src="assets/divider.svg" width="100%" alt=""></p>

## {{Skills}}

<p align="center">
  <img src="assets/skills.svg" width="100%" alt="Skills. Unique skill: Python. Languages: JavaScript, TypeScript, HTML5, CSS, PHP. Databases and hosting: MySQL, MariaDB, Pterodactyl.">
</p>

## {{Tools}}

<p align="center">
  <img src="assets/tools.svg" width="100%" alt="Tools: Photoshop, After Effects, Premiere Pro, Blockbench.">
</p>

<p align="center"><img src="assets/divider.svg" width="100%" alt=""></p>

## {{Summoned servants}}

<p align="center">
  <img src="assets/bots.svg" width="100%" alt="Discord bots I built or co-created: Hacal - Przystanek Melancholia, 347, Veldoa, HodowlaRP, Krul Tepes, Parrot.">
</p>

## {{Guilds}}

<p align="center">
  <img src="assets/guilds.svg" width="100%" alt="Fanth sp. z o.o., HodowlaRP (developer), Fantasium (board member), NaszeAnime (administrator).">
</p>

<p align="center">
  <a href="https://fanth.pl">{{Fanth}}</a> ·
  <a href="https://hodowlarp.pl">{{HodowlaRP}}</a> ·
  <a href="https://fantasium.pl">{{Fantasium}}</a> ·
  <a href="https://naszeanime.pl">{{NaszeAnime}}</a>
</p>

<p align="center">{{Contact}}: <a href="mailto:347aza@fanth.pl">347aza@fanth.pl</a></p>

<p align="center">
  <img src="assets/footer.svg" width="100%" alt="Thanks for visiting. 347Aza, Janek.">
</p>

<p align="center"><sub>{{Vibe inspired by}} That Time I Got Reincarnated as a Slime. {{A fan project, the panels and the slime are my own.}}<br>{{Technology and site logos are trademarks of their owners and only show what I use and where I work.}}</sub></p>
"""


def build() -> str:
    out = re.sub(r"\{\{(.*?)\}\}", lambda m: small_caps(m.group(1)), TEMPLATE)
    # kontrola: kapitaliki nie mogą trafić do alt, href ani src
    for attr in re.findall(r'(?:alt|href|src|srcset)="([^"]*)"', out):
        assert not any(ch in attr for ch in SC.values()), attr
    assert "ꞯ" not in out
    return out


if __name__ == "__main__":
    (ROOT / "README.md").write_text(build(), encoding="utf-8", newline="\n")
    print("README.md zapisany")
