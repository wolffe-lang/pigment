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

**Colour greater than alpha.** Such a pixel is not valid, but memory shared with another program can hold one. The
addition in "source over destination" is the 32-bit sum of the two whole pixels, modulo 2^32. For valid pixels no channel
can overflow, so that is the same as adding channel by channel. For others the answer is defined, looks wrong, and stays
inside that pixel. Blending never stops the program because of a pixel's value.
