"""Draws assets/tail.svg and assets/embrapii.svg, the two affiliations in the README sky.

Usage: python scripts/logos.py BricolageGrotesque-500.woff2
The marks in scripts/logos belong to TAIL and Embrapii; both are used in their white version.
"""
import re
import sys
from pathlib import Path

import space
from hero import Face, SOFT, shape

W, H = 590, 250
HERE = Path(__file__).resolve().parent
CARDS = {  # caption, logo height, clouds, seed for the stars
    "tail": ("Member of TAIL, UFPB", 118, ((20, 262, 74, ("#1f2f6c", "#1f4a80", "#23678c")),), 5),
    "embrapii": ("Embrapii-supported research", 130, ((560, 4, 74, ("#2b2468", "#45307f", "#633b90")),), 8),
}


def card(name, face):
    caption, tall, clouds, seed = CARDS[name]
    logo = (HERE / "logos" / f"{name}.svg").read_text()
    _, _, w, h = map(float, re.search(r'viewBox="([^"]+)"', logo)[1].split())
    wide = w * tall / h
    size = 34
    mark = logo.replace("<svg ", f'<svg x="{(W - wide) / 2:.1f}" y="30" width="{wide:.1f}" height="{tall}" fill="#fff" ', 1).strip()
    text = shape(face.path(caption, (W - face.width(caption, size)) / 2, 214, size), SOFT)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{caption}">'
            f'<defs><clipPath id="f"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>'
            f'<g clip-path="url(#f)">{space.sky(W, H, clouds, 60, 0, False, seed, ((50, 175, 540, 232), (180, 22, 410, 168)))}</g>{mark}{text}</svg>\n')


if __name__ == "__main__":
    for name in CARDS:
        (HERE.parent / "assets" / f"{name}.svg").write_text(card(name, Face(sys.argv[1])), encoding="utf-8")
