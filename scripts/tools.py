"""Draws assets/tools.svg, the tools as planets around a star.

Usage: python scripts/tools.py BricolageGrotesque-500.woff2
(from the npm package @fontsource/bricolage-grotesque; needs fonttools, brotli, numpy and Pillow)

To add a tool, put it in ORBITS with a radius and a planet from space.py, and run again.
The script stops if two planets, or a planet and the star, would ever touch.
"""
import sys
from math import atan2, cos, degrees, hypot, pi, sin
from pathlib import Path

import space
from hero import Face, shape

ORBITS = [  # x radius, y radius, centre y, seconds per turn, first angle, (tool, radius, planet)
    (235, 150, 358, 60, 20, [("Python", 36, "ocean"), ("PyTorch", 33, "lava"), ("OpenCV", 32, "forest"), ("Jupyter", 41, "jupiter")]),
    (480, 310, 378, 120, 50, [("JavaScript", 37, "venus"), ("C", 38, "neptune"), ("C++", 34, "saturn"), ("Linux", 30, "moon"), ("Git", 33, "mars")]),
]
W, H = 1200, 800
SUN, SUN_R = (600, 374), 62
SIZE, STEPS = 36, 48
LABEL = "#F3F6FF"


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


def picture(href, r, extra=""):
    return f'<image href="{href}" x="{-r:g}" y="{-r:g}" width="{2 * r:g}" height="{2 * r:g}"{extra}/>'


def draw(face):
    check(face)
    css = ["@keyframes tw{50%{opacity:.15}}.tw{animation:tw 5s ease-in-out infinite}",
           "@keyframes co{50%{transform:scale(1.07)}}.co{animation:co 9s ease-in-out infinite}"]
    out = ['<defs><clipPath id="f"><rect width="1200" height="800" rx="16"/></clipPath>'
           # night side: clear towards the star, dark away from it
           '<linearGradient id="n" x1="0" x2="1"><stop offset=".3" stop-color="#02040a" stop-opacity="0"/>'
           '<stop offset=".58" stop-color="#02040a" stop-opacity=".72"/><stop offset=".82" stop-color="#02040a" stop-opacity=".96"/></linearGradient></defs>',
           f'<g clip-path="url(#f)"><image href="{space.sky(W, H, SUN)}" width="{W}" height="{H}"/>']
    for i in range(16):  # a few stars twinkle
        x, y = (97 + i * 331) % 1160 + 20, (61 + i * 197) % 760 + 20
        out.append(f'<circle class="tw" cx="{x}" cy="{y}" r="{.8 + i % 3 * .3:.1f}" fill="#fff" style="animation-delay:-{i * 1.7 % 5:.1f}s"/>')
    for rx, ry, cy, *_ in ORBITS:
        out.append(f'<ellipse cx="600" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="#c9d6ff" stroke-opacity=".2" stroke-width="1.5"/>')
    out.append(f'<g transform="translate({SUN[0]} {SUN[1]})"><g class="co">{picture(space.sun(), SUN_R * 2)}</g></g>')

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
            body = picture(space.planet(kind), r)
            night = f'<circle class="n{i}" r="{r + .4}" fill="url(#n)" style="transform:rotate({angle:.1f}deg);{delay}"/>'
            if kind == "saturn":
                body = picture(space.ring(False), r * 2.2) + body + night + picture(space.ring(True), r * 2.2)
            else:
                body += night
            label = face.path(name, -face.width(name, SIZE) / 2, r + 35, SIZE)
            out.append(f'<g class="o{i}" style="transform:translate({px:.1f}px,{py:.1f}px) scale({k:.3f});{delay}">{body}'
                       + shape(label, LABEL, ' stroke="#04060e" stroke-opacity=".55" stroke-width="5" stroke-linejoin="round" paint-order="stroke"') + "</g>")
    css.append("@media(prefers-reduced-motion:reduce){[class]{animation:none}}")
    names = ", ".join(t[0] for o in ORBITS for t in o[5])
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
            f'aria-label="Tools: {names}"><style>{"".join(css)}</style>{"".join(out)}</g></svg>\n')


if __name__ == "__main__":
    target = Path(__file__).resolve().parent.parent / "assets" / "tools.svg"
    target.write_text(draw(Face(sys.argv[1])), encoding="utf-8")
