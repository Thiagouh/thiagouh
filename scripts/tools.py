"""Draws assets/tools.svg, the tools as planets around a star.

Usage: python scripts/tools.py BricolageGrotesque-800.woff2
(from the npm package @fontsource/bricolage-grotesque; needs fonttools and brotli)

To add a tool, put it in ORBITS with a radius and a planet from space.py, and run again.
The script stops if two planets, or a planet and the star, would ever touch.
"""
import sys
from math import atan2, cos, degrees, hypot, pi, sin
from pathlib import Path

import space
from hero import Face, shape

ORBITS = [  # x radius, y radius, centre y, seconds per turn, first angle, (tool, radius, planet)
    (235, 150, 358, 60, 20, [("Python", 36, "ocean"), ("PyTorch", 33, "lava"), ("OpenCV", 32, "forest"), ("Linux", 31, "moon")]),
    (480, 310, 378, 120, 50, [("JavaScript", 37, "venus"), ("C", 38, "neptune"), ("C++", 34, "saturn"), ("Wireshark", 41, "shark"), ("Git", 33, "mars")]),
]
W, H = 1200, 800
SUN, SUN_R = (600, 374), 70
SIZE, STEPS = 36, 48
LABEL = "#FFFFFF"


def place(orbit, angle):
    """Position and scale: planets grow as they come to the front (bottom)."""
    rx, ry, cy = orbit[:3]
    return 600 + rx * cos(angle), cy + ry * sin(angle), .95 + .13 * sin(angle)


def boxes(face, orbit, tool):
    name, r, kind = tool
    half = max(r * (2.05 if kind == "saturn" else 1), face.width(name, SIZE) / 2)
    out = []
    for i in range(180):
        x, y, k = place(orbit, 2 * pi * i / 180)
        out.append((x - half * k, y - r * k, x + half * k, y + (r + 41) * k))
    return out


def check(face):
    every = [[(t[0], boxes(face, o, t)) for t in o[5]] for o in ORBITS]
    for name, path in every[0] + every[1]:
        for x0, y0, x1, y1 in path:
            assert x0 > 8 and x1 < W - 8 and y0 > 8 and y1 < H - 8, f"{name} leaves the frame"
            near = hypot(max(x0 - SUN[0], 0, SUN[0] - x1), max(y0 - SUN[1], 0, SUN[1] - y1))
            assert near > SUN_R + 4, f"{name} touches the star"
    for a, inner in every[0]:
        for b, outer in every[1]:
            assert not any(p[0] < q[2] and q[0] < p[2] and p[1] < q[3] and q[1] < p[3]
                           for p in inner for q in outer), f"{a} and {b} would collide"


def draw(face):
    check(face)
    css = ["@keyframes tw{50%{transform:scale(.35)}}.tw{animation:tw 4s ease-in-out infinite}",
           "@keyframes sp{to{transform:translateX(-400px)}}.sp{transform:translateX(-100px);animation:sp linear infinite}",
           "@keyframes fl{to{transform:rotate(360deg)}}.fl{animation:fl 40s linear infinite}.r{animation-duration:28s;animation-direction:reverse}",
           "@keyframes cm{0%{transform:translate(640px,-60px)}9%,100%{transform:translate(1480px,314px)}}"
           ".cm{transform:translate(640px,-60px);animation:cm 22s 3s linear infinite}"]
    out = [f'<defs><clipPath id="f"><rect width="{W}" height="{H}" rx="16"/></clipPath><clipPath id="c"><circle r="100"/></clipPath></defs>',
           f'<g clip-path="url(#f)">{space.sky(W, H)}']
    for rx, ry, cy, *_ in ORBITS:
        out.append(f'<ellipse cx="600" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="#aeb4ff" stroke-opacity=".5" '
                   'stroke-width="3.5" stroke-dasharray="14 13" stroke-linecap="round"/>')
    out.append(f'<g transform="translate({SUN[0]} {SUN[1]})">{space.sun(SUN_R - 14)}</g>')

    for i, orbit in enumerate(ORBITS):
        seconds, first, tools = orbit[3:]
        move, spin, last = [], [], None
        lights = []
        for n in range(STEPS + 1):
            px, py, k = place(orbit, 2 * pi * n / STEPS)
            angle = degrees(atan2(py - SUN[1], px - SUN[0]))
            while last is not None and angle < last - 180:
                angle += 360
            last = angle
            lights.append(angle)
            move.append(f"{100 * n / STEPS:.4g}%{{transform:translate({px:.1f}px,{py:.1f}px) scale({k:.3f})}}")
            spin.append(f"{100 * n / STEPS:.4g}%{{transform:rotate({angle:.1f}deg)}}")
        css.append(f"@keyframes o{i}{{{''.join(move)}}}@keyframes n{i}{{{''.join(spin)}}}"
                   f".o{i}{{animation:o{i} {seconds}s linear infinite}}.n{i}{{animation:n{i} {seconds}s linear infinite}}")
        for j, (name, r, kind) in enumerate(tools):
            turn = (first / 360 + j / len(tools)) % 1
            px, py, k = place(orbit, 2 * pi * turn)
            delay = f"animation-delay:-{turn * seconds:.2f}s"
            angle = degrees(atan2(py - SUN[1], px - SUN[0]))
            shade = f'<g class="n{i}" style="transform:rotate({angle:.1f}deg);{delay}">{space.light()}</g>'
            body = space.planet(kind, 14 + 3 * j + 5 * i) + shade + space.OUTLINE
            if kind == "saturn":
                body = space.ring(False) + body + space.ring(True)
            body = f'<g transform="scale({r / 100})">{body}</g>'
            label = face.path(name, -face.width(name, SIZE) / 2, r + 35, SIZE)
            out.append(f'<g class="o{i}" style="transform:translate({px:.1f}px,{py:.1f}px) scale({k:.3f});{delay}">{body}'
                       + shape(label, LABEL, f' stroke="{space.INK}" stroke-width="9" stroke-linejoin="round" paint-order="stroke"') + "</g>")
    css.append("@media(prefers-reduced-motion:reduce){[class]{animation:none}}")
    names = ", ".join(t[0] for o in ORBITS for t in o[5])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="Tools: {names}"><style>{"".join(css)}</style>{"".join(out)}</g></svg>\n')


if __name__ == "__main__":
    target = Path(__file__).resolve().parent.parent / "assets" / "tools.svg"
    target.write_text(draw(Face(sys.argv[1])), encoding="utf-8")
