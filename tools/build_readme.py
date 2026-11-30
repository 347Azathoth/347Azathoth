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
  <img src="assets/header.svg" width="100%" alt="347Aza, Janek, 21 lat. Programista, community manager, grafika i montaż, modele do Minecrafta.">
</p>

<p align="center">
  <img src="assets/world-voice.svg" width="100%" alt="Głos Świata: Uwaga. Wykryto nowego odwiedzającego. Programista i community manager. Unikalna umiejętność: Python.">
</p>


<p align="center"><img src="assets/divider.svg" width="100%" alt=""></p>

## {{Status}}

<p align="center">
  <img src="assets/status.svg" width="100%" alt="Okno statusu. Imię: 347Aza (Janek). Rasa: slime-programista. Programista i community manager. Główna umiejętność: Python. Poziom: 21.">
</p>

<p align="center">
  <img src="assets/discord-card.svg" width="100%" alt="Discord: deadlyfists">
</p>

<p align="center">{{Discord}}: <code>deadlyfists</code></p>

<p align="center"><img src="assets/divider.svg" width="100%" alt=""></p>

## {{Umiejętności}}

<p align="center">
  <img src="assets/skills.svg" width="100%" alt="Umiejętności. Unikalna umiejętność: Python. Języki: JavaScript, TypeScript, HTML5, CSS, PHP. Bazy i hosting: MySQL, MariaDB, Pterodactyl.">
</p>

## {{Narzędzia}}

<p align="center">
  <img src="assets/tools.svg" width="100%" alt="Narzędzia: Photoshop, After Effects, Premiere Pro, Blockbench.">
</p>

<p align="center"><img src="assets/divider.svg" width="100%" alt=""></p>

## {{Przywołane sługi}}

<p align="center">
  <img src="assets/bots.svg" width="100%" alt="Boty Discord, które stworzyłem lub współtworzyłem: Hacal - Przystanek Melancholia, 347, Veldoa, HodowlaRP, Krul Tepes, Parrot.">
</p>

## {{Gildie}}

<p align="center">
  <img src="assets/guilds.svg" width="100%" alt="Fanth sp. z o.o., HodowlaRP (developer), Fantasium (zarząd), NaszeAnime (administrator).">
</p>

<p align="center">
  <a href="https://fanth.pl">{{Fanth}}</a> ·
  <a href="https://hodowlarp.pl">{{HodowlaRP}}</a> ·
  <a href="https://fantasium.pl">{{Fantasium}}</a> ·
  <a href="https://naszeanime.pl">{{NaszeAnime}}</a>
</p>

<p align="center">{{Kontakt}}: <a href="mailto:347aza@fanth.pl">347aza@fanth.pl</a></p>

<p align="center">
  <img src="assets/footer.svg" width="100%" alt="Dzięki za odwiedziny. 347Aza, Janek.">
</p>

<p align="center"><sub>{{Klimat inspirowany serią}} That Time I Got Reincarnated as a Slime. {{Projekt fanowski, panele i slime są własne.}}<br>{{Loga technologii i stron są znakami towarowymi swoich właścicieli i pokazują tylko to, czego używam i gdzie działam.}}</sub></p>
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
