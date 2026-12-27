"""Draws an icon that iconfile.py has read, written from docs/ICONS.md and docs/PIXELS.md and not from the library.

draw(icon, size, tones) gives size rows of size pixels, each (alpha, red, green, blue), multiplied by alpha."""
from fractions import Fraction
from math import floor, isqrt

from iconfile import ONE
from paths import contours, covered_by, near, stroked

CLEAR = (0, 0, 0, 0)


def q(x):
    return (2 * x + 255) // 510


def scaled(c, k):
    return tuple(q(v * k) for v in c)


def over(s, d):
    return tuple(a + q(b * (255 - s[0])) for a, b in zip(s, d))


def at_size(icon, steps, size):
    """Steps in millionths of a unit as steps in 1/256 pixel."""
    return [(s[0], *(near(Fraction(v * 256 * size, icon.box * ONE)) for v in s[1:])) for s in steps]


def draw(icon, size, tones):
    def at(v):
        return near(Fraction(v * 256 * size, icon.box * ONE))

    def share(v):
        return near(Fraction(v * 255, ONE))

    def colour(c):
        return tones[c[1] - 1] if c[0] == "tone" else (c[1] >> 16, c[1] >> 8 & 255, c[1] & 255)

    def paint(c, opacity):
        """A function from a pixel to its colour."""
        def ready(rgb, a):
            a = q(a * share(opacity))
            return scaled((255, *rgb), a)
        if c[0] != "gradient":
            whole = ready(colour(c), 255)
            return lambda x, y: whole
        kind, where, stops = icon.gradients[c[1]]
        where = [at(v) for v in where]
        stops = [(near(Fraction(o * 4096, ONE)), (*colour(s), share(a))) for o, s, a in stops]

        def along(x, y):
            if kind == "l":
                x1, y1, x2, y2 = where
                d = (x2 - x1) ** 2 + (y2 - y1) ** 2
                t = d and floor(Fraction(4096 * ((x - x1) * (x2 - x1) + (y - y1) * (y2 - y1)), d))
            else:
                cx, cy, r = where
                d, dx, dy = r, x - cx, y - cy
                while r >= 2 ** 24:
                    r, dx, dy = r // 2, dx // 2, dy // 2
                t = r and isqrt(2 ** 14 * (dx * dx + dy * dy)) * 4096 // (2 ** 7 * r)
            return min(4096, max(0, t)) if d else 4097

        def pixel(x, y):
            t = along(256 * x + 128, 256 * y + 128)
            passed = [s for s in stops if s[0] <= t]
            if not passed or len(passed) == len(stops):
                c = (passed or stops[:1])[-1][1]
            else:
                (o, a), (p, b) = passed[-1], stops[len(passed)]
                c = [near(Fraction(u * (p - t) + v * (t - o), p - o)) for u, v in zip(a, b)]
            return ready(c[:3], c[3])
        return pixel

    picture = [[CLEAR] * size for _ in range(size)]

    def put(rings, even_odd, c, opacity):
        ink = paint(c, opacity)
        for (x, y), m in covered_by(rings, size, size, even_odd).items():
            if m:
                picture[y][x] = over(scaled(ink(x, y), m), picture[y][x])

    for steps, fill, stroke in icon.shapes:
        placed = at_size(icon, steps, size)
        rings = contours(placed)
        if fill:
            put(rings, fill[2], *fill[:2])
        if stroke:
            put(stroked(placed, at(stroke[2])), False, *stroke[:2])
    return picture
