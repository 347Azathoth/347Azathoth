"""Usuwa polskie znaki z widocznych napisów w panelach SVG (ł -> l itd.).

Uruchamiać po build_header.py i build_panels.py. Opisy aria-label zostają po polsku.
"""
import re
from pathlib import Path

PL = str.maketrans("ąćęłńóśźżĄĆĘŁŃÓŚŹŻ", "acelnoszzACELNOSZZ")


def strip_pl(s: str) -> str:
    return s.translate(PL)


if __name__ == "__main__":
    assets = Path(__file__).resolve().parent.parent / "assets"
    for path in sorted(assets.glob("*.svg")):
        raw = path.read_text(encoding="utf-8")
        new = re.sub(
            r"(<text\b[^>]*>)(.*?)(</text>)",
            lambda m: m.group(1) + strip_pl(m.group(2)) + m.group(3),
            raw,
            flags=re.S,
        )
        if new != raw:
            path.write_text(new, encoding="utf-8", newline="\n")
            print("bez polskich znaków:", path.name)
