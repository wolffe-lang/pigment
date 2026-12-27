# Icon files

Icons are SVG files. pigment takes a small, exact part of SVG and refuses everything else by name, so that a file is drawn as
written or not at all. It reads them; it does not draw them yet.
Numbers in brackets are sections of SVG 2 unless they say otherwise.

## The file

- Printable ASCII, tab, line feed and carriage return. Inside a comment, any UTF-8 but control characters.
- First, if wanted, `<?xml version="1.0" encoding="UTF-8"?>`, with either kind of quote. Then one `svg` element, with
  comments and white space around it.
- No document type, so no entities; no `&`, no CDATA, no other instruction, no text, no names with a colon.
- Tags match, and an attribute stands once.

| Element | Where | Attributes; those in bold must be there |
|---|---|---|
| `svg` | the root | **`xmlns`** = `http://www.w3.org/2000/svg`, **`viewBox`** = `0 0 N N`, N a whole number from 1 to 4096 |
| `defs` | once at most, before every shape | none |
| `linearGradient` | in `defs` | **`id`**, **`gradientUnits`** = `userSpaceOnUse`, **`x1` `y1` `x2` `y2`** |
| `radialGradient` | in `defs` | **`id`**, **`gradientUnits`** = `userSpaceOnUse`, **`cx` `cy` `r`** |
| `stop` | in a gradient, two or more, offsets never falling | **`offset`** 0 to 1, **`stop-color`**, `stop-opacity` 0 to 1 |
| `path` | in `svg` | **`d`**, and paint |
| `rect` | in `svg` | **`x` `y` `width` `height`**, `rx`, and paint |
| `circle` | in `svg` | **`cx` `cy` `r`**, and paint |

Paint is **`fill`**, `fill-rule`, `fill-opacity`, `stroke`, `stroke-width`, `stroke-linecap`, `stroke-linejoin` and
`stroke-opacity`. `fill` must be written. A `stroke` other than `none` needs its width, and `round` for both caps and
joins, all written; without a stroke none of the four may stand. A shape needs a fill or a stroke.

- **Numbers:** an optional sign, then digits, digits `.` digits, or `.` digits, with at most six digits after the point. No
  exponent and no unit. From -32 N to 32 N; widths, heights, radii and stroke widths above 0, `rx` from 0.
- **Colours:** `#rgb`, `#rrggbb`, and the two tones that whoever draws an icon gives: `var(--tone-1, #rrggbb)` and
  `var(--tone-2, #rrggbb)`. A viewer shows the colour written there. A fill or stroke may also be `none` or `url(#id)`.
  An id is a letter, then letters, digits, `_` and `-`.
- **Path data:** `M L H V C S Q T Z` and their small forms, by the grammar of 9.3.9. Not `A`. A contour needs a segment.

## What a refused file is called

The first fault from the front, with its byte and line. A missing attribute is found at the end of its tag and is reported
at the tag's start; so is what is wrong with an element as a whole.

| Name | When |
|---|---|
| `not_text` | a byte that may not stand there |
| `not_formed` | tags, quotes, the end missing, an attribute twice |
| `not_allowed` | document type, entity, instruction, CDATA, text, colon |
| `element`, `attribute` | not in the table, or in the wrong place |
| `missing` | an attribute, a second stop, a shape |
| `number`, `unit`, `range` | not a number as above; with a unit; out of its range |
| `colour`, `reference` | not a colour as above; a gradient that is not there, or an id that is taken or not formed |
| `path`, `arc` | path data; an arc |
| `stroke` | a cap or join that is not round, or a stroke's attribute without a stroke |

## What a file means

- A command's small letters count from where the path is, and are added up exactly, in millionths of a unit.
- `rect` and `circle` become paths, beginning and turning as in 10.2 and 10.3. A quarter circle or ellipse is one cubic with
  handles 0.5522847498 r long, to the nearest millionth, a half going up. `rx` serves both directions, each at most half
  that side, in whole millionths.
- Without a rule a fill is `nonzero`. An opacity that is not written is 1.
