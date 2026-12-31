# pigment

The 2D graphics library of aurora, a desktop for [PAX](https://github.com/wolffe-lang/pax), written in
[wolf](https://github.com/wolffe-lang/wolf-lang). It draws into memory: fills, copies, blends, bitmap text, and later
paths, gradients, shadows and images. It knows nothing about windows, protocols or screens.

**Status: early.** Bitmaps, masks, colours, clipped areas and the drawing calls work: fill, blend, copy, fade, stamp
through a mask, move, outline, shapes with round corners, their shadows, the blur of a part of a picture, outlines of lines and curves, and text in the
console's 8x16 font, plain or bold. A renderer composites layers of pictures inside a damaged region and draws only what
can be seen. It draws icons from files, a small part of SVG, and keeps their finished pictures. It can fetch a picture
from a file another program writes, and store one in a device's memory or in a file another program reads. Names may
still change, so do not depend on it yet.

```wolf
var b = pigment.bitmap(640, 480, pigment.BGRX)?
let a = pigment.inside(pigment.area(b), pigment.rect(20, 20, 200, 100))
pigment.fill(mut b, a, pigment.rect(0, 0, 200, 100), pigment.rgb(32, 32, 40))
pigment.tint(mut b, a, pigment.rect(10, 10, 50, 50), pigment.hex("#5294e280")?)
pigment.end_bitmap(take b)
```

## What it promises

- **Exact pixels.** Every operation is integer arithmetic with one stated rounding rule, so the compiler, the compiler's
  checked machine and the interpreter give the same pixels. [docs/PIXELS.md](docs/PIXELS.md) has the rules.
- **One small unsafe module.** `rows/` is the only place with raw memory. It checks every range before it touches it, and
  it goes away when the language can lend a window onto a list.
- **Tests first.** Every row was committed failing before the code that turns it green.

## What it asks for

A program that uses pigment sees two capabilities in its manifest, `ffi` and `fs`, even if it only draws into its own
memory:

- `ffi`, because `rows/` calls the C library: for memory, for reading a shared file by position, and for mapping one.
- `fs`, because `map_pool` asks the standard library what kind of file it opened, how long it is, and whether its name is
  a link. Only that call uses it, and only on the path it is given. pigment never creates, resizes, renames or removes a
  file.

## Working on it

```sh
python3 -I tools/fetch-toolchain     # the pinned wolf and lupin, into .wolf-bin/
python3 -I tools/check-source        # where unsafe code may be, and the formatting
python3 -I tools/check-rows          # every row, on all three engines
python3 -I tools/check-consumer      # a program that uses pigment builds with every warning refused
python3 -I tools/check-font          # every glyph is drawn as the font file has it
python3 -I tools/check-scenes        # whole scenes look as a separate program draws them
python3 -I tools/check-round         # round corners cover pixels as the written rule says
python3 -I tools/check-vectors       # the row loops still use vector instructions
python3 -I tools/check-speed         # a whole character is still faster than a cut one
python3 -I tools/check-plants        # each planted fault turns its rows red
python3 -I tools/check-parts         # the parts in which ci runs those faults are all of them
python3 -I tools/check-idle          # drawing in tasks leaves nothing awake
python3 -I tools/bench               # how long each loop takes, for a look and not as a gate
```

Python 3.11 or later; `check-vectors` also needs clang. [CONTRIBUTING.md](CONTRIBUTING.md) has the rules, among them which
sources may be read.

## Licence

GPL-3.0-or-later, with the wolf Training Data Permission
([LICENSE](LICENSE), [LICENSE-TRAINING-DATA](LICENSE-TRAINING-DATA)). The console font is Spleen, by Frederic Cambus, under
the BSD 2-Clause licence ([font/LICENSE.spleen](font/LICENSE.spleen)); that notice must travel with it.
