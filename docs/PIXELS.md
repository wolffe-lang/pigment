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

So a source with alpha 0 and colour 0 changes nothing, alpha 255 replaces, and an opaque destination stays opaque.

**Characters.** A cell is 8 by 16 pixels. Where the glyph's bit is set the pixel is the ink over the paper, elsewhere it
is the paper; both are stored and nothing shows through. In a bold cell the bit counts as set if it or the one to its left
in the same cell is set, and the ink is put over the paper once.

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

**Layers.** A layer's pixel is first read as opaque where that was asked for, then scaled by the layer's alpha, then by
the coverage of the shape it is cut to, and then put over what is there. Where its hole covers a pixel fully (255) the
layer is not drawn; where the hole covers it in part, it is drawn as if there were no hole.

**Colour greater than alpha.** Such a pixel is not valid, but memory shared with another program can hold one. The
addition in "source over destination" is the 32-bit sum of the two whole pixels, modulo 2^32. For valid pixels no channel
can overflow, so that is the same as adding channel by channel. For others the answer is defined, looks wrong, and stays
inside that pixel. Blending never stops the program because of a pixel's value.
