# Icon files

Icons are SVG files. pigment takes a small, exact part of SVG and refuses everything else by name, so that a file is drawn as
written or not at all.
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

## How it is drawn

The picture is S by S pixels. `near` and the filling of paths are those of [PIXELS.md](PIXELS.md).

1. *Placing.* v units go to `near(v * 256 * S / N)`, in 1/256 pixel: every coordinate and handle, and every width and radius.
   Relative path data is added up before that, exactly.
2. *Shapes.* `rect` and `circle` are paths, beginning and turning as in 10.2 and 10.3. A quarter circle or ellipse is one
   cubic with handles `near(0.5522847498 r)`, r in millionths of a unit. `rx` serves both directions, each at most half that
   side, in whole millionths.
3. *Fill.* The path by its rule, `nonzero` if none is written.
4. *Stroke.* The path's lines, after its curves are cut. With h = `near(width / 2)`: around every point a disc, four cubics as
   in 2 but in 1/256 pixel; along every line from a to b the four corners a - n, b - n, b + n, a + n, where
   n = (near(-dy h 256 / L), near(dx h 256 / L)) and L = isqrt(65536 (dx^2 + dy^2)). For n alone, dx and dy are first
   halved, each to the whole number below, as often as it takes until both lie within 2^22, or 16384 pixels. All pieces
   together are one path, filled as `nonzero`. A contour that is closed has a line from its last point to its first.
5. *Gradient.* For the middle of a pixel p, t is a whole number from 0 to 4096, cut to that. Linear:
   floor(4096 ((p - p1) . (p2 - p1)) / |p2 - p1|^2). Radial: floor(4096 isqrt(16384 |p - c|^2) / (128 r)), where r and
   both parts of p - c are first halved, each to the whole number below, as often as it takes until r is below 2^24. An offset o becomes
   near(4096 o). Before the first stop its colour holds and from the last on the last's; between two, each of red, green,
   blue and opacity is near((a (o2 - t) + b (t - o1)) / (o2 - o1)). Of stops at one place the later holds from there on.
   If p1 = p2 or r = 0 after placing, the last stop's colour is everywhere.
6. *Colour.* An opacity o becomes near(255 o). A gradient's opacity and the paint's are multiplied by q; then red, green and
   blue by the result; then all four by the coverage; then the colour goes over the picture, which starts clear.
   Shapes go in the file's order, and a shape's stroke over its fill.

## How much work a picture is

Icon files come from outside the program, and a hostile or a broken one must not stall it: a file of 1 KB can ask for
millions of steps, and one of 1 MB for billions. So the work is counted, and an icon that asks for more than it is allowed
is refused before anything is drawn. The usual number is `ICON_WORK`, 400,000; whoever draws may give another. A line of an
outline is 8, and 1 more for each sample line of the picture between its ends, 32 to a pixel. Each shape counts the lines of
its path, after its curves are cut and with those that close its contours, whether it is filled or not; a stroke also counts
the lines of its discs and pieces.

## What a file does not say

Without a rule a fill is `nonzero`. An opacity that is not written is 1.
