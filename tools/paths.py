"""How much of each pixel a path covers, written from docs/PIXELS.md and not from the library.

A path is a list of steps: ("M", x, y), ("L", x, y), ("Q", x1, y1, x, y), ("C", x1, y1, x2, y2, x, y) and ("Z",),
in 1/256 pixel."""
from fractions import Fraction
from math import floor


def near(x):
    return floor(Fraction(x) + Fraction(1, 2))


def parts(points):
    """How many lines a curve becomes."""
    turns = [a - 2 * b + c for p in zip(*points) for a, b, c in zip(p, p[1:], p[2:])]
    d = max(map(abs, turns)) * (3 if len(points) == 4 else 1)
    n = 1
    while n < 256 and d > 64 * n * n:
        n *= 2
    return n


def point(points, t):
    """The curve's point, by halving between neighbours as often as it takes."""
    while len(points) > 1:
        points = [tuple(a + (b - a) * t for a, b in zip(p, q)) for p, q in zip(points, points[1:])]
    return points[0]


def contours(steps):
    out, start = [], None
    for step in steps:
        kind, at = step[0], [tuple(step[i:i + 2]) for i in range(1, len(step), 2)]
        if kind == "M":
            start, going = at[0], False
            continue
        if not going:
            out.append([start])
            going = True
        if kind == "Z":
            going = False
            continue
        curve = [out[-1][-1], *at]
        n = parts(curve) if len(curve) > 2 else 1
        out[-1] += [tuple(near(v) for v in point(curve, Fraction(i, n))) for i in range(1, n + 1)]
    return out


def coverage(steps, w, h, even_odd=False):
    """{(x, y): coverage} for w by h pixels."""
    lines = [(a, b) for c in contours(steps) for a, b in zip(c, c[1:] + c[:1]) if a[1] != b[1]]
    total = {(x, y): 0 for y in range(h) for x in range(w)}
    for row in range(h):
        for y in range(row * 256 + 4, row * 256 + 256, 8):
            crossings = []
            for a, b in lines:
                way = 1 if a[1] < b[1] else -1
                a, b = sorted((a, b), key=lambda p: p[1])
                if a[1] <= y < b[1]:
                    crossings.append((a[0] + near(Fraction((b[0] - a[0]) * (y - a[1]), b[1] - a[1])), way))
            crossings.sort()
            passed = 0
            for (x, way), (following, _) in zip(crossings, crossings[1:]):
                passed += way
                if passed % 2 if even_odd else passed:
                    for i in range(max(0, x // 256), min(w, -(-following // 256))):
                        total[i, row] += max(0, min(following, i * 256 + 256) - max(x, i * 256))
    return {at: (510 * t + 8192) // 16384 for at, t in total.items()}
