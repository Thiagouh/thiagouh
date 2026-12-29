"""Draws assets/hero-dark.svg and assets/hero-light.svg.

Usage: python scripts/hero.py SpaceGrotesk-500.woff2 SpaceGrotesk-700.woff2
(files from the npm package @fontsource/space-grotesk; needs fonttools and brotli)

Text becomes outlines because GitHub does not load web fonts inside images.
To change the sentence, edit TOKENS and STEPS: each step is
(token that is looking, {token it looks at: strength from 0 to 1}).
"""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

NAME = "Thiago Lorhan"
ROLE = "Computer Engineering at UFPB, Brazil"
TOKENS = "I teach machines to see and people to look inside".split()
STEPS = [
    (1, {0: 1}),
    (4, {2: 1, 1: .5}),
    (6, {1: 1, 5: .4}),
    (9, {8: 1, 6: .7, 2: .45}),
]
STEP_S = 2.2
W, H = 1200, 440
THEMES = {
    "dark": dict(bg="#070B16", title="#EAF0FF", soft="#A9B4D6", chip="#0F1630",
                 line="#2A355C", look="#22D3EE", seen="#F472B6", ink="#070B16"),
    "light": dict(bg="#F4F6FB", title="#111830", soft="#4B567A", chip="#FFFFFF",
                  line="#C6CEE4", look="#0E7490", seen="#BE185D", ink="#FFFFFF"),
}


class Face:
    def __init__(self, path):
        self.font = TTFont(path)
        self.glyphs, self.cmap = self.font.getGlyphSet(), self.font.getBestCmap()
        self.upm = self.font["head"].unitsPerEm

    def width(self, text, size):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in text) * size / self.upm

    def path(self, text, x, y, size):
        k = size / self.upm
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for c in text:
            glyph = self.glyphs[self.cmap[ord(c)]]
            glyph.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
            x += glyph.width * k
        return pen.getCommands()


def keyframes(name, on, prop, active, rest):
    """Hold `active` during the steps in `on`, `rest` otherwise."""
    n, fade, out = len(STEPS), 2.5, []
    for i in range(n):
        a, b = 100 * i / n, 100 * (i + 1) / n
        v = active if i in on else rest
        out.append(f"{a + fade:.1f}%,{b:.1f}%{{{prop}:{v}}}")
    first = active if n - 1 in on else rest
    return f"@keyframes {name}{{0%{{{prop}:{first}}}{''.join(out)}}}"


def draw(theme, medium, bold):
    t, size, pad, gap, top, height = THEMES[theme], 36, 13, 9, 338, 62
    widths = [medium.width(w, size) + 2 * pad for w in TOKENS]
    x = (W - sum(widths) - gap * (len(TOKENS) - 1)) / 2
    assert x >= 24, "sentence is too wide"
    left, boxes = x, []
    for w in widths:
        boxes.append((x, w))
        x += w + gap
    total, last = STEP_S * len(STEPS), len(STEPS) - 1
    css, body = [], []

    for i, (word, (bx, bw)) in enumerate(zip(TOKENS, boxes)):
        looks = [s for s, (q, _) in enumerate(STEPS) if q == i]
        seen = {s: k[i] for s, (_, k) in enumerate(STEPS) if i in k}
        box = f'x="{bx:.1f}" y="{top}" width="{bw:.1f}" height="{height}" rx="10"'
        glyphs = medium.path(word, bx + pad, top + 43, size)
        body.append(f'<rect {box} fill="{t["chip"]}" stroke="{t["line"]}" stroke-width="1.5"/>')
        body.append(f'<path d="{glyphs}" fill="{t["title"]}"/>')
        for kind, steps, color in (("q", looks, t["look"]), ("k", list(seen), t["seen"])):
            if not steps:
                continue
            cls = f"{kind}{i}"
            css.append(keyframes(cls, steps, "opacity", 1, 0))
            css.append(f".{cls}{{opacity:{int(last in steps)};animation-name:{cls}}}")
            body.append(f'<g class="a {cls}"><rect {box} fill="{color}"/>'
                        f'<path d="{glyphs}" fill="{t["ink"]}"/></g>')

    mid = lambda i: boxes[i][0] + boxes[i][1] / 2
    arcs = []
    for s, (q, keys) in enumerate(STEPS):
        for k, strength in keys.items():
            a, b, cls = mid(q), mid(k), f"r{s}_{k}"
            rise = min(118, 40 + abs(a - b) * .17)
            css.append(keyframes(cls, [s], "stroke-dashoffset", 0, 100))
            css.append(f".{cls}{{stroke-dashoffset:{0 if s == last else 100};animation-name:{cls}}}")
            arcs.append(
                f'<path class="a {cls}" pathLength="100" stroke-dasharray="100 100" fill="none" '
                f'stroke="{t["seen"]}" stroke-width="{2 + 5 * strength:.1f}" '
                f'd="M{a:.1f} {top - 6}C{a:.1f} {top - 6 - rise * 1.33:.1f} {b:.1f} '
                f'{top - 6 - rise * 1.33:.1f} {b:.1f} {top - 6}"/>')

    style = (f".a{{animation-duration:{total:.1f}s;animation-iteration-count:infinite;"
             "animation-timing-function:cubic-bezier(.2,.7,.2,1)}" + "".join(css) +
             "@media(prefers-reduced-motion:reduce){.a{animation:none}}")
    label = f"{NAME}. {ROLE}. {' '.join(TOKENS)}."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
            f'role="img" aria-label="{label}"><style>{style}</style>'
            f'<rect width="{W}" height="{H}" rx="16" fill="{t["bg"]}"/>'
            f'<path d="{bold.path(NAME, left - 5, 128, 104)}" fill="{t["title"]}"/>'
            f'<path d="{medium.path(ROLE, left, 178, 30)}" fill="{t["soft"]}"/>'
            f'{"".join(arcs)}{"".join(body)}</svg>\n')


if __name__ == "__main__":
    medium, bold = Face(sys.argv[1]), Face(sys.argv[2])
    out = Path(__file__).resolve().parent.parent / "assets"
    for theme in THEMES:
        (out / f"hero-{theme}.svg").write_text(draw(theme, medium, bold), encoding="utf-8")
