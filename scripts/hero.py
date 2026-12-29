"""Draws assets/hero.svg, the profile cover.

Usage: python scripts/hero.py BricolageGrotesque-500.woff2 BricolageGrotesque-800.woff2
(files from the npm package @fontsource/bricolage-grotesque; needs fonttools and brotli)

Text becomes outlines because GitHub does not load web fonts inside images.
One thread leaves "machines" and visits three verbs. Each verb acts out its
meaning: "see" is framed, "learn" settles into line, "break" splits in two.
"""
import sys
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

import space

NAME, ROLE = "Thiago Lorhan", "Computer Engineering at UFPB, Brazil"
LINES = ["I want to know", "how machines"]
W, H = 1200, 500
PALE, SOFT, FAINT, THREAD = "#FFFFFF", "#C9C8F5", "#514C9E", "#FFB82E"
CLOUDS = ((1130, 20, 120, ("#2b2468", "#45307f", "#633b90")), (40, 520, 130, ("#1f2f6c", "#1f4a80", "#23678c")))
LEFT, VERB_X, VERB = 56, 742, 136
TEXT = ((40, 40, 590, 165), (40, 285, 540, 455), (710, 30, 1160, 470))
BASE = {"see": 146, "learn": 288, "break": 430}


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


def shape(d, fill, extra=""):
    return f'<path d="{d}" fill="{fill}"{extra}/>'


def draw(medium, bold):
    css = [
        "@keyframes tw{50%{transform:scale(.35)}}.tw{animation:tw 4s ease-in-out infinite}",
        ".a{animation:9s cubic-bezier(.3,.7,.2,1) infinite}",
        # the thread reaches each verb at the start of its third of the loop
        "@keyframes t0{0%{stroke-dashoffset:100}8%,30%{stroke-dashoffset:0;opacity:1}34%,99.9%{stroke-dashoffset:0;opacity:0}100%{stroke-dashoffset:100;opacity:0}}",
        "@keyframes t1{0%,33%{stroke-dashoffset:100}41%,63%{stroke-dashoffset:0;opacity:1}67%,100%{stroke-dashoffset:0;opacity:0}}",
        "@keyframes t2{0%,66%{stroke-dashoffset:100;opacity:1}74%,96%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}}",
        f"@keyframes c0{{0%,5%{{fill:{PALE}}}9%,30%{{fill:{THREAD}}}34%,100%{{fill:{PALE}}}}}",
        f"@keyframes c1{{0%,38%{{fill:{PALE}}}42%,63%{{fill:{THREAD}}}67%,100%{{fill:{PALE}}}}}",
        f"@keyframes c2{{0%,71%{{fill:{PALE}}}75%,96%{{fill:{THREAD}}}100%{{fill:{PALE}}}}}",
    ]
    css += [f".t{i}{{animation-name:t{i}}}.c{i}{{animation-name:c{i}}}" for i in range(3)]
    size = 66
    out = [f'<defs><clipPath id="f"><rect width="{W}" height="{H}" rx="16"/></clipPath></defs>'
           f'<g clip-path="url(#f)">{space.sky(W, H, CLOUDS, 130, 12, False, clear=TEXT)}</g>',
           shape(bold.path(NAME, LEFT - 2, 98, 54), PALE),
           shape(medium.path(ROLE, LEFT, 142, 29), SOFT)]
    out += [shape(medium.path(s, LEFT - 3, 352 + 76 * i, size), PALE) for i, s in enumerate(LINES)]

    start = LEFT + medium.width(LINES[1], size) + 14, 352 + 76 - 17
    ends = [(VERB_X - 34, BASE[v] - 34) for v in BASE]
    routes = []
    for x, y in ends:
        mid = (start[0] + x) / 2
        routes.append(f"M{start[0]:.1f} {start[1]}C{mid + 40:.1f} {start[1]} {mid - 60:.1f} {y} {x} {y}")
    out += [f'<path d="{d}" fill="none" stroke="{FAINT}" stroke-width="5" stroke-linecap="round"/>' for d in routes]
    out += [f'<path class="a t{i}" d="{d}" pathLength="100" stroke-dasharray="100 100" fill="none" '
            f'stroke="{THREAD}" stroke-width="7"/>' for i, d in enumerate(routes)]
    out.append(f'<circle cx="{start[0]:.1f}" cy="{start[1]}" r="9" fill="{THREAD}"/>')

    # see: a viewfinder closes in on the word
    y, w = BASE["see"], bold.width("see", VERB)
    out.append(shape(bold.path("see", VERB_X, y, VERB), PALE, ' class="a c0"'))
    x0, x1, y0, y1, arm = VERB_X - 14, VERB_X + w + 14, y - 92, y + 20, 26
    css.append("@keyframes q{0%,5%{opacity:0}9%,100%{opacity:1}}.q{animation-name:q}")
    for i, (cx, cy, sx, sy) in enumerate([(x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)]):
        css.append(f"@keyframes v{i}{{0%,5%{{transform:translate({-34 * sx}px,{-20 * sy}px)}}14%,100%{{transform:none}}}}.v{i}{{animation-name:v{i}}}")
        out.append(f'<g class="a q"><path class="a v{i}" d="M{cx:.1f} {cy + arm * sy}V{cy}H{cx + arm * sx:.1f}" '
                   f'fill="none" stroke="{THREAD}" stroke-width="6"/></g>')

    # learn: each letter corrects its error a little less every step
    x, y = VERB_X, BASE["learn"]
    for i, (letter, err) in enumerate(zip("learn", (-30, 24, -20, 28, -26))):
        steps = "".join(f"{42 + 4 * n}%{{transform:translateY({err * (-.55) ** n:.1f}px)}}" for n in range(5))
        css.append(f"@keyframes l{i}{{0%,38%{{transform:none}}{steps}62%,100%{{transform:none}}}}.l{i}{{animation-name:l{i}}}")
        out.append(f'<g class="a l{i}">{shape(bold.path(letter, x, y, VERB), PALE, " class=" + chr(34) + "a c1" + chr(34))}</g>')
        x += bold.width(letter, VERB)

    # break: the word is cut along a jagged line and the halves slip apart
    y, w = BASE["break"], bold.width("break", VERB)
    n, a, b = 7, VERB_X - 40, VERB_X + w + 40
    cut = [(a + (b - a) * i / n, y - 26 - 34 * i / n + (5 if i % 2 else -5)) for i in range(n + 1)]
    line = "L".join(f"{px:.1f} {py:.1f}" for px, py in cut)
    word = bold.path("break", VERB_X, y, VERB)
    out.append(f'<defs><clipPath id="up"><path d="M{line}V{y - 160}H{a}Z"/></clipPath>'
               f'<clipPath id="dn"><path d="M{line}V{y + 60}H{a}Z"/></clipPath></defs>')
    for part, (dx, dy) in (("up", (10, -5)), ("dn", (-4, 4))):
        css.append(f"@keyframes {part}{{0%,66%{{transform:translate({dx}px,{dy}px)}}69%,75%{{transform:none}}79%,100%{{transform:translate({dx}px,{dy}px)}}}}"
                   f".{part}{{transform:translate({dx}px,{dy}px);animation-name:{part}}}")
        out.append(f'<g class="a {part}"><g clip-path="url(#{part})">{shape(word, PALE, " class=" + chr(34) + "a c2" + chr(34))}</g></g>')

    css.append("@media(prefers-reduced-motion:reduce){.a,.tw{animation:none}}")
    label = f"{NAME}. {ROLE}. {' '.join(LINES)} see, learn and break."
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="{label}"><style>{"".join(css)}</style>{"".join(out)}</svg>\n')


if __name__ == "__main__":
    target = Path(__file__).resolve().parent.parent / "assets" / "hero.svg"
    target.write_text(draw(Face(sys.argv[1]), Face(sys.argv[2])), encoding="utf-8")
