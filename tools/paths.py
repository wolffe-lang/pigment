"""How much of each pixel a path covers, written from docs/PIXELS.md and not from the library.

A path is a list of steps: ("M", x, y), ("L", x, y), ("Q", x1, y1, x, y), ("C", x1, y1, x2, y2, x, y) and ("Z",),
in 1/256 pixel."""
from fractions import Fraction
from math import ceil, floor, isqrt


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
    return covered_by(contours(steps), w, h, even_odd)


def covered_by(rings, w, h, even_odd=False):
    """The same for contours that are lists of points."""
    crossings = [[] for _ in range(h * 32)]
    for ring in rings:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            way = 1 if a[1] < b[1] else -1
            a, b = sorted((a, b), key=lambda p: p[1])
            # The sample lines y = 8 k + 4 with a.y <= y < b.y.
            for k in range(max(0, ceil(Fraction(a[1] - 4, 8))), min(h * 32, ceil(Fraction(b[1] - 4, 8)))):
                run = Fraction((b[0] - a[0]) * (8 * k + 4 - a[1]), b[1] - a[1])
                crossings[k].append((a[0] + near(run), way))
    total = [[0] * w for _ in range(h)]
    for k, line in enumerate(crossings):
        line.sort()
        row, passed = total[k // 32], 0
        for (x, way), (following, _) in zip(line, line[1:]):
            passed += way
            if passed % 2 if even_odd else passed:
                for i in range(max(0, x // 256), min(w, -(-following // 256))):
                    row[i] += max(0, min(following, i * 256 + 256) - max(x, i * 256))
    return {(x, y): (510 * t + 8192) // 16384 for y, row in enumerate(total) for x, t in enumerate(row)}


def disc(x, y, h):
    k = near(Fraction(5522847498 * h, 10 ** 10))
    return [("M", x + h, y), ("C", x + h, y + k, x + k, y + h, x, y + h), ("C", x - k, y + h, x - h, y + k, x - h, y),
            ("C", x - h, y - k, x - k, y - h, x, y - h), ("C", x + k, y - h, x + h, y - k, x + h, y), ("Z",)]


def closings(steps):
    """For each contour that contours() gives, whether it was closed."""
    out, going = [], False
    for step in steps:
        if step[0] == "M":
            going = False
            continue
        if not going:
            out.append(False)
            going = True
        if step[0] == "Z":
            out[-1], going = True, False
    return out


def stroked(steps, thick):
    """The contours that a line of this thickness fills, by "not 0"."""
    h, out = near(Fraction(thick, 2)), []
    for points, closed in zip(contours(steps), closings(steps)):
        for at in points:
            out += contours(disc(*at, h))
        for a, b in zip(points, points[1:] + points[:1] if closed else points[1:]):
            if a == b:
                continue
            dx, dy = b[0] - a[0], b[1] - a[1]
            while max(abs(dx), abs(dy)) > 2 ** 22:
                dx, dy = dx // 2, dy // 2
            far = isqrt(65536 * (dx * dx + dy * dy))
            nx, ny = near(Fraction(-256 * dy * h, far)), near(Fraction(256 * dx * h, far))
            out.append([(a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny), (b[0] + nx, b[1] + ny), (a[0] + nx, a[1] + ny)])
    return out
