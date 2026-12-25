# pigment

The 2D graphics library of aurora, a desktop for [PAX](https://github.com/wolffe-lang/pax), written in
[wolf](https://github.com/wolffe-lang/wolf-lang). It draws into memory: fills, copies, blends, bitmap text, and later
paths, gradients, shadows and images. It knows nothing about windows, protocols or screens.

**Status: the beginning.** Only the pixel row loops exist (`rows/`), with their tests. There is no public drawing
interface yet, so there is nothing to depend on.

## What it promises

- **Exact pixels.** Every operation is integer arithmetic with one stated rounding rule, so the compiler, the compiler's
  checked machine and the interpreter give the same pixels on every host. [docs/PIXELS.md](docs/PIXELS.md) has the rules.
- **One small unsafe module.** `rows/` is the only place with raw memory. It checks every range before it touches it, and
  it goes away when the language can lend a window onto a list.
- **Tests first.** Every row was committed failing before the code that turns it green.

## Working on it

```sh
python3 -I tools/fetch-toolchain     # the pinned wolf and lupin, into .wolf-bin/
python3 -I tools/check-source        # where unsafe code may be, and the formatting
python3 -I tools/check-rows          # every row, on all three engines
python3 -I tools/check-vectors       # the row loops still use vector instructions
python3 -I tools/check-plants        # each planted fault turns its rows red
python3 -I tools/bench               # how long each loop takes, for a look and not as a gate
```

Python 3.11 or later; `check-vectors` also needs clang. [CONTRIBUTING.md](CONTRIBUTING.md) has the rules, among them which
sources may be read.

## Licence

GPL-3.0-or-later, with the wolf Training Data Permission
([LICENSE](LICENSE), [LICENSE-TRAINING-DATA](LICENSE-TRAINING-DATA)).
