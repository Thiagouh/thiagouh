"""Paints the sky, the sun and the planets used by tools.py. Needs numpy and Pillow."""
import base64
from io import BytesIO

import numpy as np
from PIL import Image

D = 220  # planet texture diameter in pixels


def noise(p, seed):
    """Smooth value noise at points p (..., 3), between 0 and 1."""
    table = np.random.default_rng(seed).random((32, 32, 32))
    i = np.floor(p).astype(int)
    f = p - i
    f = f * f * (3 - 2 * f)
    total = 0
    for corner in np.ndindex(2, 2, 2):
        weight = np.prod([f[..., k] if c else 1 - f[..., k] for k, c in enumerate(corner)], axis=0)
        total = total + weight * table[tuple((i[..., k] + c) % 32 for k, c in enumerate(corner))]
    return total


def fbm(p, seed, octaves=6):
    total = sum(noise(p * 2 ** o + 7.3 * o, seed + o) / 2 ** o for o in range(octaves))
    return total / (2 - 2 ** (1 - octaves))


def ramp(t, *stops):
    """Colour gradient; stops are (position, "#rrggbb")."""
    at = [s[0] for s in stops]
    rgb = np.array([[int(s[1][k:k + 2], 16) for k in (1, 3, 5)] for s in stops], float)
    return np.stack([np.interp(t, at, rgb[:, k]) for k in range(3)], -1)


def smooth(t, a, b):
    t = np.clip((t - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def uri(rgb, alpha=None, quality=82):
    data = np.clip(rgb, 0, 255)
    if alpha is not None:
        data = np.dstack([data, np.clip(alpha, 0, 1) * 255])
    buffer = BytesIO()
    Image.fromarray(data.astype("uint8")).save(buffer, "WEBP", quality=quality, method=6)
    return "data:image/webp;base64," + base64.b64encode(buffer.getvalue()).decode()


def ball(tilt=.35):
    """Points on the visible face of a sphere, tilted, plus the disc edge."""
    v, u = np.mgrid[-1:1:D * 1j, -1:1:D * 1j]
    r = np.hypot(u, v)
    z = np.sqrt(np.clip(1 - r * r, 0, 1))
    c, s = np.cos(tilt), np.sin(tilt)
    return np.stack([u * c - v * s, u * s + v * c, z], -1), z, np.clip((1 - r) * D / 2, 0, 1)


def bands(p, seed, wobble, count):
    warp = fbm(p * np.array([2, 5, 2]) + 9, seed) - .5
    lat = p[..., 1] + wobble * warp
    return noise(np.stack([lat * count + 40, lat * 0 + 3.5, lat * 0 + 1.5], -1), seed + 50) * .75 + .25 * fbm(p * np.array([2, 14, 2]) + 5, seed + 9)


def planet(kind):
    p, z, edge = ball()
    q = p + 11
    if kind == "ocean":
        h = fbm(q * 1.7, 3)
        rgb = ramp(h, (.3, "#0b2f6b"), (.5, "#1f6fc0"), (.525, "#4fb0d8"), (.535, "#e0b955"), (.62, "#b98a35"), (.75, "#6f7a3a"))
        cloud = smooth(fbm(q * np.array([2, 4, 2]) + 30, 14), .52, .7)[..., None]
        rgb = rgb * (1 - cloud * .85) + 250 * cloud * .85
    elif kind == "lava":
        crack = 1 - np.abs(fbm(q * 2.2, 21) * 2 - 1) * 5.5
        rock = 26 + 50 * fbm(q * 5, 33)[..., None] * np.array([1.2, .85, .8])
        rgb = np.maximum(rock, ramp(crack, (.15, "#1a0a08"), (.5, "#a52410"), (.8, "#ff6a1f"), (1, "#ffe08a")))
    elif kind == "forest":
        h = fbm(q * 2 + 2.2 * fbm(q * 1.5, 71)[..., None], 61)
        rgb = ramp(h, (.3, "#0d3a3f"), (.45, "#1f7a62"), (.55, "#63c08a"), (.66, "#cfe8a6"), (.75, "#8d6cc0"))
    elif kind == "jupiter":
        rgb = ramp(bands(p, 81, .12, 7), (.2, "#8a4a26"), (.38, "#c98a55"), (.52, "#ecd3ac"), (.68, "#fbf0dc"), (.8, "#b7673a"))
        spot = np.hypot((p[..., 0] - .28) / .26, (p[..., 1] - .36) / .13)
        mix = (1 - smooth(spot, .75, 1.1))[..., None]
        rgb = rgb * (1 - mix) + np.array([196, 74, 40]) * mix
    elif kind == "venus":
        rgb = ramp(bands(p, 101, .5, 4), (.2, "#b87a12"), (.42, "#eeb92c"), (.6, "#fbe07a"), (.8, "#fff6cf"))
    elif kind == "neptune":
        rgb = ramp(bands(p, 121, .1, 5), (.2, "#1b3fa8"), (.5, "#3f7fe6"), (.7, "#86bdf7"), (.82, "#e4f3ff"))
    elif kind == "saturn":
        rgb = ramp(bands(p, 141, .05, 8), (.2, "#5b6fa8"), (.5, "#93a9d6"), (.8, "#dce6f7"))
    elif kind == "moon":
        rgb = 105 + 125 * fbm(q * 2.4, 161)[..., None] * np.array([1, 1, 1.03])
        rng = np.random.default_rng(5)
        for _ in range(46):
            centre = rng.normal(size=3)
            centre /= np.linalg.norm(centre)
            centre[2] = abs(centre[2])
            size = .05 + .2 * rng.random() ** 3
            d = np.linalg.norm(p - centre, axis=-1) / size
            rgb *= (1 - .3 * (1 - smooth(d, .6, .95)) + .28 * np.exp(-((d - 1) / .14) ** 2))[..., None]
    else:  # mars
        rgb = ramp(fbm(q * 2.1, 181), (.3, "#5a1d10"), (.48, "#b5441f"), (.6, "#e27a45"), (.75, "#f4b98a"))
        cap = smooth(-p[..., 1] + .12 * fbm(q * 5, 190), .93, .99)[..., None]
        rgb = rgb * (1 - cap) + 245 * cap
    limb = (.45 + .55 * z ** .5)[..., None]
    return uri(rgb * limb * 1.08, edge)


def ring(front):
    """Half of a tilted ring, 2.2 planet radii wide on each side."""
    n = D * 2
    v, u = np.mgrid[-2.2:2.2:n * 1j, -2.2:2.2:n * 1j]
    c, s = np.cos(-.3), np.sin(-.3)
    x, y = u * c + v * s, -u * s + v * c
    r = np.hypot(x, y / .3)
    grain = noise(np.stack([r * 16, r * 0 + 2.5, r * 0 + .5], -1), 7)
    alpha = smooth(r, 1.28, 1.36) * (1 - smooth(r, 2.0, 2.08)) * (.35 + .65 * grain) * (1 - .85 * np.exp(-((r - 1.76) / .03) ** 2))
    alpha = alpha * ((y > 0) if front else (y <= 0))
    return uri(ramp(grain, (0, "#8fa0c4"), (1, "#f0e6d2")), alpha)


def sun():
    """The star with its corona; the disc radius is a quarter of the image."""
    n = 560
    v, u = np.mgrid[-2:2:n * 1j, -2:2:n * 1j]
    r, a = np.hypot(u, v), np.arctan2(v, u)
    z = np.sqrt(np.clip(1 - r * r, 0, 1))
    p = np.stack([u, v, z], -1) + 13
    heat = .55 * fbm(p * 3 + 1.5 * fbm(p * 2, 210)[..., None], 201) + .45 * (1 - np.abs(2 * fbm(p * 7, 221) - 1))
    disc = ramp(heat * .8 + .28 * z, (.36, "#f0660f"), (.52, "#ffa030"), (.68, "#ffdc80"), (.84, "#fffbe8"))
    rays = fbm(np.stack([np.cos(a) * 3 + 9, np.sin(a) * 3 + 9, r * .7], -1), 231)
    glow = np.exp(-(np.clip(r - 1, 0, None)) * (5 - 4.4 * rays)) * smooth(2 - r, 0, .8)
    inside = smooth(1 - r, -.012, .012)
    rgb = disc * inside[..., None] + ramp(glow, (0, "#ff5a10"), (.55, "#ff9a3c"), (1, "#fff0c4")) * (1 - inside)[..., None]
    return uri(rgb, np.maximum(inside, glow * .95))


def sky(w, h, centre):
    y, x = np.mgrid[0:h, 0:w].astype(float)
    p = np.stack([x / 260, y / 260, x * 0 + .5], -1)
    rng = np.random.default_rng(42)
    # a band of distant stars and dust crosses the frame
    warp = fbm(p * 1.3, 301) - .5
    band = np.exp(-(((y - h * .5) + (x - w * .5) * .5 + 230 * warp) / 170) ** 2)
    cloud = fbm(p * 2 + 1.6 * fbm(p * 1.7, 311)[..., None], 321)
    dust = smooth(fbm(p * 3.2 + 4, 331), .42, .66)
    light = band * smooth(cloud, .3, .75)
    rgb = np.array([4, 6, 14]) + light[..., None] * ramp(fbm(p * .9 + 8, 341), (.35, "#1d6b62"), (.5, "#3b4f96"), (.65, "#8a3f63")) * .85
    rgb = rgb * (1 - .72 * (dust * band)[..., None])
    glow = np.exp(-np.hypot(x - centre[0], y - centre[1]) / 135)
    rgb += glow[..., None] * np.array([150, 74, 28])
    # stars: many faint, few bright, in the colours real ones have
    tints = np.array([[170, 195, 255], [225, 232, 255], [255, 246, 230], [255, 214, 165]], float)
    stars = np.zeros((h, w, 3))
    for _ in range(3600):
        sx, sy = rng.integers(2, w - 2), rng.integers(2, h - 2)
        if rng.random() > .3 + .7 * band[sy, sx] * (1 - .8 * dust[sy, sx]):
            continue
        power = min(.13 * rng.random() ** -.75, 2.6)
        reach = 2 if power < .9 else 7
        ys, xs = slice(max(sy - reach, 0), sy + reach + 1), slice(max(sx - reach, 0), sx + reach + 1)
        d = np.hypot(x[ys, xs] - sx, y[ys, xs] - sy)
        spread = np.exp(-(d / .75) ** 2) + (.16 * np.exp(-d / 2.2) if power >= .9 else 0)
        stars[ys, xs] += (power * spread)[..., None] * tints[rng.integers(4)]
    return uri(rgb + stars, quality=86)
