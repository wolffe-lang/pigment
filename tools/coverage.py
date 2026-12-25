"""How much of a pixel a rounded rectangle covers, written from docs/PIXELS.md and not from the library."""
from functools import cache
from math import isqrt


@cache
def corner(radius):
    """Coverage of the pixels of one corner, by [row][column] counted away from the arc's centre.

    A pixel has 256 by 256 sample points, at odd multiples of 1/512 pixel."""
    far = (512 * radius) ** 2
    rows = []
    for j in range(radius):
        inside = [0] * radius
        for k in range(256):
            up = 512 * j + 2 * k + 1
            # Samples on this line that are inside: the odd numbers up to the edge.
            n = (isqrt(far - up * up) + 1) // 2
            for i in range(radius):
                inside[i] += max(0, min(256, n - 256 * i))
        rows.append([(2 * 255 * n + 65536) // 131072 for n in inside])
    return rows


def covered(shape, at):
    """Coverage of a pixel by (x, y, width, height, radius)."""
    x, y, w, h, radius = shape
    i, j = at[0] - x, at[1] - y
    if not (0 <= i < w and 0 <= j < h):
        return 0
    r = max(0, min(radius, w // 2, h // 2))
    i, j = min(i, w - 1 - i), min(j, h - 1 - j)
    return 255 if i >= r or j >= r else corner(r)[r - 1 - j][r - 1 - i]


def slow_corner(radius):
    """The same by testing every sample by itself, for small radii."""
    far = (512 * radius) ** 2
    points = [(2 * a + 1, 2 * b + 1) for a in range(256) for b in range(256)]
    return [[(2 * 255 * sum((512 * i + a) ** 2 + (512 * j + b) ** 2 <= far for a, b in points) + 65536) // 131072
             for i in range(radius)] for j in range(radius)]


def weights(soft):
    """A box of 2 * soft + 1 ones convolved with itself three times."""
    size, out = 2 * soft + 1, [1]
    for _ in range(3):
        out = [sum(out[i - j] for j in range(size) if 0 <= i - j < len(out)) for i in range(len(out) + size - 1)]
    return out


@cache
def shadow(w, h, radius, soft):
    """The shadow of a w by h shape, by [row][column] from 3 * soft pixels before its corner."""
    k, far = weights(soft), 3 * soft
    whole = sum(k) ** 2
    shape = [[covered((far, far, w, h, radius), (x, y)) for x in range(w + 2 * far)] for y in range(h + 2 * far)]

    def blur(line):
        return [sum(line[i + d - far] * k[d] for d in range(len(k)) if 0 <= i + d - far < len(line)) for i in range(len(line))]

    across = [blur(row) for row in shape]
    down = [blur(list(c)) for c in zip(*across)]
    return [[(2 * v + whole) // (2 * whole) for v in row] for row in zip(*down)]


def shaded(shape, soft, at):
    """The shadow of (x, y, width, height, radius) at a pixel, with no hole in it."""
    x, y, w, h, radius = shape
    i, j = at[0] - x + 3 * soft, at[1] - y + 3 * soft
    if w <= 0 or h <= 0 or not (0 <= i < w + 6 * soft and 0 <= j < h + 6 * soft):
        return 0
    return shadow(w, h, radius, soft)[j][i]
