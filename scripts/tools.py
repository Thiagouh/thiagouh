"""Draws assets/tools.svg, the tools as planets around a sun.

Usage: python scripts/tools.py BricolageGrotesque-800.woff2 path/to/simple-icons/icons
(font from the npm package @fontsource/bricolage-grotesque, icons from simple-icons, CC0;
needs fonttools and brotli)

To add a tool, put its name and icon file in ORBITS and run again. The script stops
if two planets, or a planet and the sun, would ever touch.
"""
import re
import sys
from math import cos, hypot, pi, sin
from pathlib import Path
from hero import FAINT, GREEN, PALE, THREAD, Face, shape

ORBITS = [  # x radius, y radius, centre y, seconds per turn, first angle, tools
    (230, 150, 358, 60, 20, [("Python", "python"), ("PyTorch", "pytorch"), ("OpenCV", "opencv"), ("Jupyter", "jupyter")]),
    (480, 310, 378, 120, 50, [("JavaScript", "javascript"), ("C", "c"), ("C++", "cplusplus"), ("Linux", "linux"), ("Git", "git")]),
]
W, H = 1200, 800
SUN, SUN_R = (600, 374), 66
R, SIZE, STEPS = 37, 38, 48


def place(orbit, angle):
    """Position and scale: planets grow a little as they come to the front (bottom)."""
    rx, ry, cy = orbit[:3]
    return 600 + rx * cos(angle), cy + ry * sin(angle), .96 + .12 * sin(angle)


def box(face, name, at):
    x, y, k = at
    half = max(R, face.width(name, SIZE) / 2) * k
    return x - half, y - R * k, x + half, y + (R + 43) * k


def check(face):
    turn = [2 * pi * i / 180 for i in range(180)]
    names = [[n for n, _ in o[5]] for o in ORBITS]
    for o, group in zip(ORBITS, names):
        for name in group:
            for a in turn:
                x0, y0, x1, y1 = box(face, name, place(o, a))
                assert x0 > 8 and x1 < W - 8 and y0 > 8 and y1 < H - 8, f"{name} leaves the frame"
                near = hypot(max(x0 - SUN[0], 0, SUN[0] - x1), max(y0 - SUN[1], 0, SUN[1] - y1))
                assert near > SUN_R + 8, f"{name} touches the sun"
    inner, outer = max(names[0], key=lambda n: face.width(n, SIZE)), max(names[1], key=lambda n: face.width(n, SIZE))
    for a in turn:
        for b in turn:
            p, q = box(face, inner, place(ORBITS[0], a)), box(face, outer, place(ORBITS[1], b))
            assert p[2] < q[0] or q[2] < p[0] or p[3] < q[1] or q[3] < p[1], f"orbits collide near {a:.2f} {b:.2f}"


def draw(face, icons):
    check(face)
    css, out = [], [f'<rect width="{W}" height="{H}" rx="16" fill="{GREEN}"/>']
    for rx, ry, cy, *_ in ORBITS:
        out.append(f'<ellipse cx="600" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{FAINT}" stroke-width="4"/>')

    # the sun is cut in two, like "break" on the cover
    x, y = SUN
    cut = f"M{x - 90} {y + 26}L{x - 45} {y + 6}L{x - 15} {y + 14}L{x + 20} {y - 8}L{x + 50} {y - 2}L{x + 90} {y - 24}"
    out.append(f'<defs><clipPath id="up"><path d="{cut}V{y - 90}H{x - 90}Z"/></clipPath>'
               f'<clipPath id="dn"><path d="{cut}V{y + 90}H{x - 90}Z"/></clipPath></defs>')
    for part, dx, dy in (("up", 5, -4), ("dn", -5, 4)):
        out.append(f'<g transform="translate({dx} {dy})"><circle cx="{x}" cy="{y}" r="{SUN_R}" fill="{THREAD}" clip-path="url(#{part})"/></g>')

    for i, orbit in enumerate(ORBITS):
        seconds, first, tools = orbit[3:]
        steps = []
        for n in range(STEPS + 1):
            px, py, k = place(orbit, 2 * pi * n / STEPS)
            steps.append(f"{100 * n / STEPS:.4g}%{{transform:translate({px:.1f}px,{py:.1f}px) scale({k:.3f})}}")
        css.append(f"@keyframes o{i}{{{''.join(steps)}}}.o{i}{{animation:o{i} {seconds}s linear infinite}}")
        for j, (name, icon) in enumerate(tools):
            turn = (first / 360 + j / len(tools)) % 1
            px, py, k = place(orbit, 2 * pi * turn)
            logo = re.search(r'<path d="([^"]+)"', (icons / f"{icon}.svg").read_text())[1]
            label = face.path(name, -face.width(name, SIZE) / 2, R + 35, SIZE)
            out.append(f'<g class="o{i}" style="transform:translate({px:.1f}px,{py:.1f}px) scale({k:.3f});animation-delay:-{turn * seconds:.2f}s">'
                       f'<circle r="{R}" fill="{PALE}"/><path d="{logo}" fill="{GREEN}" transform="translate(-21 -21) scale(1.75)"/>'
                       + shape(label, PALE, f' stroke="{GREEN}" stroke-width="12" stroke-linejoin="round" paint-order="stroke"') + "</g>")
    css.append("@media(prefers-reduced-motion:reduce){[class]{animation:none}}")
    names = ", ".join(n for o in ORBITS for n, _ in o[5])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="Tools: {names}"><style>{"".join(css)}</style>{"".join(out)}</svg>\n')


if __name__ == "__main__":
    target = Path(__file__).resolve().parent.parent / "assets" / "tools.svg"
    target.write_text(draw(Face(sys.argv[1]), Path(sys.argv[2])), encoding="utf-8")
