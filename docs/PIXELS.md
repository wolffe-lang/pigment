# Pixels

These rules are the contract. The tests' reference is written from this page, and any other renderer that claims to match
pigment must follow it.

## Formats

A pixel is a 32-bit number `0xAARRGGBB`; in memory the bytes are blue, green, red, alpha.

| Format | Meaning |
|---|---|
| `BGRA` | colour with alpha; the colour channels are already multiplied by alpha |
| `BGRX` | opaque; the top byte is ignored when read and written as 255 |
| `MASK` | one byte a pixel: coverage, 0 to 255 |

Values are sRGB-encoded and are blended as they are stored, not in linear light.

## Rounding

Everything divides by 255, to the nearest integer:

    q(x) = floor((2x + 255) / 510)

There are never ties, because 255 is odd.

## Operations

For each channel, alpha included:

| Operation | Result |
|---|---|
| scale pixel `p` by `k` | `q(p * k)` |
| source over destination | `s + q(d * (255 - alpha of s))` |
| the same with constant alpha `k` | scale `s` by `k`, then source over destination |
| a colour through coverage `m` | scale the colour by `m`, then source over destination |

**On a known paper.** Where a letter's paper is one known colour, `stamp_on` stores both at once: in the whole rectangle what the paper
leaves when it replaces what was there, and then the ink through coverage `m` over that, with `m` = 0 where the mask is not.

So a source with alpha 0 and colour 0 changes nothing, alpha 255 replaces, and an opaque destination stays opaque.

**Characters.** A cell is 8 by 16 pixels. Where the glyph's bit is set the pixel is the ink over the paper, elsewhere it
is the paper; both are stored and nothing shows through. In a bold cell the bit counts as set if it or the one to its left
in the same cell is set, and the ink is put over the paper once.

**Paths.** Positions are whole numbers of 1/256 pixel, x to the right and y down. `near(n / d)` is the nearest whole number to a
fraction, a half going up: floor((2n + d) / 2d).

1. *Curves become lines.* A curve with the points P0, P1, P2 (and P3) is cut into n parts, equal in its parameter, n being
   the smallest of 1, 2, 4, ... 256 for which 3D <= 64 n^2 (with P3) or D <= 64 n^2 (without), or else 256. D is the
   largest, without its sign, of the x and the y of P0 - 2 P1 + P2, and with P3 of P1 - 2 P2 + P3 too. Part i ends at the
   curve's point for the parameter i / n, worked out exactly, and then x and y each go to `near`. Lines join those points.
2. *Contours close.* A contour that was left open is closed by a line from its last point to its first.
3. *Sample lines.* Each row of pixels has 32, at y = 4, 12, 20, ... 252 from its top. A line of the contour whose upper end
   is a and whose lower end is b crosses the sample line at y if a.y <= y < b.y, at x = a.x + near((b.x - a.x)(y - a.y) /
   (b.y - a.y)). It counts +1 if the contour goes down there and -1 if it goes up.
4. *Inside.* On a sample line, going to the right, the sum of the crossings passed is kept. A stretch is inside while the
   sum is not 0, or with the even-odd rule while it is odd. Crossings at the same x leave nothing between them.
5. *Coverage.* T is the length inside a pixel, added up over its 32 sample lines: 0 to 8192. M = floor((510 T + 8192) / 16384).

**Strokes.** A line `thick` wide along a path reaches h = near(thick / 2) to each side. It is the filling, inside where the
sum is not 0, of these contours together:

1. Around every point that step 1 above gives, a disc: from (x + h, y) by four curves to (x, y + h), (x - h, y), (x, y - h)
   and back. Their handles point along the axes and are near(5522847498 h / 10^10) long.
2. Along every line from a to b that has a length, the four corners a - n, b - n, b + n, a + n. With (dx, dy) = b - a,
   n = (near(-256 dy h / L), near(256 dx h / L)) and L = floor(sqrt(65536 (dx^2 + dy^2))). For n alone, dx and dy are first
   halved together, each to the whole number below, until both lie from -2^22 to 2^22. Only a contour that was closed
   has a line from its last point to its first.

**Round corners.** Each pixel has 256 by 256 sample points, at odd multiples of 1/512 pixel. In a corner of radius r a
sample is inside if its distance from the arc's centre is at most r. With n samples inside, the coverage is

    M = floor((2 * 255 * n + 65536) / 131072)

Elsewhere it is 0 or 255. The radius used is the least of the one given, half the width and half the height, rounded down.
An outline's coverage is that of the shape less that of the shape inside it, which is moved in by the thickness on every
side and has a radius smaller by the thickness, or none.

**Shadows.** A softness of s, 0 to 16, blurs with K: a box of b = 2s + 1 ones convolved with itself three times, which is
whole numbers with the sum b^3. With M the coverage of the shape, 0 outside it, the shadow's coverage is

    S(x, y) = floor((2 * T + b^6) / (2 * b^6)),   T = the sum over i, j of M(x + i, y + j) * K(i) * K(j)

It is rounded once, at the end, and reaches 3s pixels past the shape. Its colour is scaled by the layer's alpha, then by
S. A hole works as it does for layers.

**Blur.** The blur of a picture, with a softness of s from 0 to 4095, has in each direction two boxes of n = 2s + 1,
which weigh the pixel i places from the middle K(i) = n - |i|, for |i| <= 2s. K has the sum n^2. For a part of a
picture that begins at (left, top), each channel of its pixel (x, y), alpha like the others, is

    B(x, y) = floor((2 * T + n^4) / (2 * n^4)),   T = the sum over i, j of P(left + x + i, top + y + j) * K(i) * K(j)

where P is the picture's channel, and a place outside the picture has the value of the nearest pixel inside it. It is
rounded once, at the end. Pixels of the picture around the part count like the part's own.

**Layers.** A layer's pixel is first read as opaque where that was asked for, then scaled by the layer's alpha, then by
the coverage of the shape it is cut to, and then put over what is there. Where its hole covers a pixel fully (255) the
layer is not drawn; where the hole covers it in part, it is drawn as if there were no hole.

**Colour greater than alpha.** Such a pixel is not valid, but memory shared with another program can hold one. The
addition in "source over destination" is the 32-bit sum of the two whole pixels, modulo 2^32. For valid pixels no channel
can overflow, so that is the same as adding channel by channel. For others the answer is defined, looks wrong, and stays
inside that pixel. Blending never stops the program because of a pixel's value.
