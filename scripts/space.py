"""Cartoon sky, star and planets used by tools.py, all as plain SVG shapes.

Planets are drawn with radius 100. Their surface is a strip 400 wide, repeated,
that slides behind a round window, so each planet seems to spin.
"""
from math import cos, pi, sin
from random import Random

INK, NIGHT = "#0c0a26", "#1c1a52"


def loop(points):
    """Smooth closed curve through the points."""
    n, d = len(points), f"M{points[0][0]:.0f} {points[0][1]:.0f}"
    for i in range(n):
        a, b, c, e = (points[(i + k) % n] for k in (-1, 0, 1, 2))
        d += "C" + " ".join(f"{v:.0f}" for v in (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6,
                                                 c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6, *c))
    return d + "Z"


def blob(rng, x, y, w, h, rough=.28, n=9):
    out = []
    for i in range(n):
        k = 1 + rng.uniform(-rough, rough)
        out.append((x + w * k * cos(2 * pi * i / n), y + h * k * sin(2 * pi * i / n)))
    return loop(out)


def fill(d, color, extra=""):
    return f'<path d="{d}" fill="{color}"{extra}/>'


def patches(rng, spots, color, edge=None):
    line = f' stroke="{edge}" stroke-width="7" stroke-linejoin="round"' if edge else ""
    return fill("".join(blob(rng, *s) for s in spots), color, line)


def band(rng, top, bottom, color, wave=6):
    """Wavy stripe that repeats every 400 units."""
    a, b = rng.uniform(0, 6), rng.uniform(0, 6)
    xs = range(0, 401, 20)
    up = [f"{x} {top + wave * sin(2 * pi * x / 200 + a) + wave * .6 * sin(2 * pi * x / 100 + b):.0f}" for x in xs]
    low = [f"{x} {bottom + wave * sin(2 * pi * x / 200 + b) + wave * .6 * sin(2 * pi * x / 133.34 + a):.0f}" for x in reversed(xs)]
    return fill("M" + "L".join(up + low) + "Z", color)


def crater(x, y, r, dark, light):
    return (f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r * .9:.0f}" fill="{dark}"/>'
            f'<path d="M{x - r} {y + r * .2:.0f}A{r} {r * .9:.0f} 0 0 0 {x + r} {y + r * .2:.0f}" fill="none" stroke="{light}" stroke-width="6" stroke-linecap="round"/>')


def surface(kind):
    """Base colour, sliding layer, optional second layer (clouds), fixed layer (poles)."""
    rng = Random(kind)
    clouds = fixed = ""
    if kind == "ocean":
        base = "#2c86ea"
        art = patches(rng, [(70, -25, 52, 40), (120, 45, 26, 34), (235, 5, 40, 52), (320, -50, 34, 22), (330, 50, 38, 22)], "#ffcf4a", "#5fb4ff")
        art += patches(rng, [(62, -32, 22, 15), (238, -8, 16, 22), (326, 52, 15, 8)], "#e79c2c")
        clouds = patches(rng, [(60, -52, 40, 9), (92, -44, 30, 8), (190, 34, 46, 10), (222, 44, 26, 8), (320, -12, 42, 9)], "#fff")
    elif kind == "lava":
        base = "#4a2130"
        art = patches(rng, [(50, -40, 36, 18, .4), (120, 25, 44, 24, .4), (215, -30, 34, 30, .4), (290, 45, 46, 18, .4), (350, -35, 30, 20, .4), (30, 62, 34, 12, .4)], "#ff5a26", "#2b0f1f")
        art += patches(rng, [(50, -40, 20, 8, .3), (120, 25, 27, 12, .3), (215, -30, 18, 16, .3), (290, 45, 28, 8, .3), (350, -35, 15, 9, .3)], "#ffd34d")
        art += '<path d="M80 -28L98 -8L112 2M160 12L182 -8L190 -20M240 -6L262 20L268 34M322 32L340 6L346 -14" fill="none" stroke="#ff7a35" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
    elif kind == "forest":
        base = "#17a07c"
        art = patches(rng, [(60, -30, 56, 26), (150, 40, 48, 22), (250, -25, 50, 34), (345, 35, 46, 24)], "#7be08d", "#0f7f68")
        art += patches(rng, [(65, -32, 22, 9), (250, -26, 20, 13), (345, 36, 18, 8)], "#c9f59b")
        art += patches(rng, [(120, -62, 18, 10), (200, 62, 24, 10), (15, 45, 16, 12)], "#8a6be0")
    elif kind == "shark":
        base = "#22b8d6"
        art = band(rng, -78, -56, "#7fe3ee") + band(rng, -20, 6, "#1597bd", 8) + band(rng, 44, 120, "#0f7fae", 8)
        for x, y, k in ((60, 18, 1), (255, 30, 1.1), (160, -32, .7), (355, -30, .75)):
            art += (f'<g transform="translate({x} {y}) scale({k})"><path d="M-36 14Q-14 -10 12 -50Q14 -14 36 14Z" fill="#5a6b8c" stroke="{INK}" stroke-width="8" stroke-linejoin="round"/>'
                    '<path d="M-16 4Q-2 -12 5 -28" fill="none" stroke="#a9b8d4" stroke-width="7" stroke-linecap="round"/>'
                    '<path d="M-54 18q13 -13 27 0t27 0t27 0t27 0" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round"/></g>')
    elif kind == "venus":
        base = "#ffcf33"
        art = band(rng, -80, -58, "#ffe58a", 9) + band(rng, -34, -12, "#f2a51f", 10) + band(rng, 8, 26, "#ffe58a", 10) + band(rng, 46, 70, "#f2a51f", 9)
        art += '<path d="M60 -2q30 -26 52 0t-34 8M250 36q30 -26 52 0t-34 8" fill="none" stroke="#fff6cc" stroke-width="7" stroke-linecap="round"/>'
    elif kind == "neptune":
        base = "#3b6cf0"
        art = band(rng, -70, -46, "#6fa6ff") + band(rng, -14, 10, "#2a4fcb", 8) + band(rng, 40, 60, "#6fa6ff")
        art += patches(rng, [(110, 0, 30, 14, .1), (300, 28, 18, 9, .1)], "#1c358f")
        art += '<path d="M60 -30h54M84 -18h26M230 -34h44M210 74h60M330 22h34" stroke="#e6f1ff" stroke-width="8" stroke-linecap="round"/>'
    elif kind == "saturn":
        base = "#c9b8ff"
        art = band(rng, -76, -52, "#a48cf2") + band(rng, -22, 0, "#e9e0ff", 4) + band(rng, 22, 44, "#a48cf2") + band(rng, 66, 82, "#8a70e0")
    elif kind == "moon":
        base = "#d4d9e6"
        art = patches(rng, [(90, -30, 50, 24), (280, 35, 56, 24)], "#bcc3d6")
        for c in ((45, 20, 24), (110, -38, 17), (140, 48, 13), (185, -5, 27), (250, -48, 14), (262, 40, 20), (330, 5, 24), (375, -50, 13), (90, 66, 10)):
            art += crater(*c, "#959eb8", "#f6f8ff")
    else:  # mars
        base = "#ee6a3b"
        art = patches(rng, [(70, 15, 60, 24), (210, -25, 50, 26), (320, 35, 56, 20)], "#c4472a")
        art += '<path d="M150 22l26 -8l22 10l30 -6l24 10" fill="none" stroke="#7d2420" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
        art += crater(60, -42, 13, "#a83a26", "#ffa274") + crater(285, -20, 16, "#a83a26", "#ffa274") + crater(130, 56, 11, "#a83a26", "#ffa274")
        fixed = fill("M-70 -110H70L52 -78Q34 -66 16 -76T-20 -72T-56 -80Z", "#fff4ea")
    return base, art, clouds, fixed


def planet(kind, seconds):
    base, art, clouds, fixed = surface(kind)

    def strip(content, time):
        return f'<g class="sp" style="animation-duration:{time}s">{content}<g transform="translate(400)">{content}</g></g>'

    body = f'<circle r="101" fill="{base}"/>{strip(art, seconds)}{strip(clouds, seconds * .7) if clouds else ""}{fixed}'
    return f'<g clip-path="url(#c)"><g transform="rotate(-14)">{body}</g></g>'


def light():
    """Drawn for a star at the left: two flat shadows, a glint, and the ink outline."""
    return ('<path d="M-12.5 -99A100 100 0 1 1 -12.5 99A110 110 0 0 0 -12.5 -99Z" fill="#150f45" fill-opacity=".42"/>'
            '<path d="M18.8 -98A100 100 0 0 1 18.8 98A112 112 0 0 0 18.8 -98Z" fill="#150f45" fill-opacity=".5"/>'
            '<path d="M-78 -26A82 82 0 0 1 -48 -66" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="10" stroke-linecap="round"/>'
            '<circle cx="-82" cy="-4" r="5.5" fill="#fff" fill-opacity=".9"/>')


OUTLINE = f'<circle r="100" fill="none" stroke="{INK}" stroke-width="10"/>'


def ring(front):
    s = 0 if front else 1

    def half(a, b, c, d, color):
        return fill(f"M{-a} 0A{a} {b} 0 0 {s} {a} 0H{c}A{c} {d} 0 0 {1 - s} {-c} 0Z", color)

    # only the arcs are inked, so the two halves meet without a seam
    ink = f'<path d="M-200 0A200 62 0 0 {s} 200 0M-130 0A130 34 0 0 {s} 130 0" fill="none" stroke="{INK}" stroke-width="10"/>'
    return ('<g transform="rotate(-16)">' + half(200, 62, 130, 34, "#ffb86b")
            + half(186, 56, 166, 48, "#ffe0ae") + half(150, 41.5, 141, 38, "#d97b45") + ink + "</g>")


def flames(radius, height, count, seed):
    rng = Random(seed)
    points = []
    for i in range(count):
        a, step = 2 * pi * i / count, 2 * pi / count
        tall = radius + height * rng.uniform(.6, 1)
        points += [(radius * cos(a), radius * sin(a)), (tall * cos(a + step * .62), tall * sin(a + step * .62))]
    return loop(points)


def sun(r):
    rng = Random(4)
    out = "".join(f'<circle r="{r * k:.0f}" fill="#ff9a3d" fill-opacity=".1"/>' for k in (2.1, 1.65))
    out += f'<g class="fl">{fill(flames(r, 17, 13, 1), "#ff6a35", f" stroke={chr(34)}{INK}{chr(34)} stroke-width={chr(34)}4{chr(34)}")}</g>'
    out += f'<g class="fl r">{fill(flames(r * .93, 11, 11, 2), "#ffa02e")}</g><circle r="{r * .87:.0f}" fill="#ffd24a"/>'
    out += patches(rng, [(-18, -20, 15, 8), (20, 8, 17, 9), (-14, 26, 13, 6), (24, -26, 8, 5)], "#ffb02e")
    return out + f'<path d="M{-r * .66:.0f} -8A{r * .67:.0f} {r * .67:.0f} 0 0 1 -18 {-r * .62:.0f}" fill="none" stroke="#fff6c8" stroke-width="6" stroke-linecap="round"/>'


def sparkle(x, y, r, color, delay):
    q = r * .16
    return (f'<g transform="translate({x} {y})"><path class="tw" style="animation-delay:-{delay:.1f}s" fill="{color}" '
            f'd="M0 {-r}Q{q:.1f} {-q:.1f} {r} 0Q{q:.1f} {q:.1f} 0 {r}Q{-q:.1f} {q:.1f} {-r} 0Q{-q:.1f} {-q:.1f} 0 {-r}Z"/></g>')


CLOUDS = ((1090, 70, 150, ("#2b2468", "#45307f", "#633b90")), (90, 760, 170, ("#1f2f6c", "#1f4a80", "#23678c")))


def sky(w, h, clouds=CLOUDS, stars=150, sparkles=15, comet=True, seed=12, clear=()):
    """clear lists the boxes (x0, y0, x1, y1) where text sits, so no star lands on it."""
    def free(x, y):
        return not any(a < x < c and b < y < d for a, b, c, d in clear)

    rng = Random(seed)
    out = [f'<rect width="{w}" height="{h}" fill="{NIGHT}"/>']

    def cloud(cx, cy, scale, color):
        """A bank of round puffs."""
        puffs = "".join(f'<circle cx="{cx + scale * dx:.0f}" cy="{cy + scale * dy:.0f}" r="{scale * r:.0f}"/>'
                        for dx, dy, r in ((-1.9, .25, .55), (-1.1, -.1, .8), (0, -.3, 1), (1.05, 0, .8), (1.9, .3, .5), (.3, .5, .9)))
        out.append(f'<g fill="{color}">{puffs}</g>')

    for x, y, s, colors in clouds:
        side = 1 if x > w / 2 else -1
        for i, color in enumerate(colors):
            cloud(x + side * i * 62, y - side * i * 52, s * (1 - .13 * i), color)
    for _ in range(stars):
        x, y = rng.randrange(w), rng.randrange(h)
        r, color, dim = rng.choice((1.4, 1.8, 2.4)), rng.choice(("#fff", "#bcd0ff", "#ffe3b0")), rng.choice((.45, .7, .95))
        if free(x, y):
            out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" fill-opacity="{dim}"/>')
    for i in range(sparkles):
        x, y = (90 + i * 347) % 1140 + 30, (70 + i * 211) % (h - 60) + 30
        if free(x, y):
            out.append(sparkle(x, y, 8 + i * 5 % 9, ("#fff", "#ffe08a", "#a9d8ff")[i % 3], i * 1.3 % 4))
    if not comet:
        return "".join(out)
    # a comet crosses now and then
    out.append(f'<g class="cm"><g transform="rotate(24)"><path d="M0 -13Q-90 -16 -190 -4Q-120 -3 -150 5Q-80 3 -110 13Q-50 10 0 13Z" fill="#8fd6ff" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
               f'<path d="M0 -6Q-60 -7 -110 -1Q-60 4 0 7Z" fill="#e2f6ff"/><circle r="15" fill="#fff" stroke="{INK}" stroke-width="4"/><path d="M-6 6A9 9 0 0 0 9 -3" fill="none" stroke="#8fd6ff" stroke-width="4" stroke-linecap="round"/></g></g>')
    return "".join(out)
