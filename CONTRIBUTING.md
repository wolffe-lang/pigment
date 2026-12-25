# Contributing

## Sources

pigment is written from public knowledge: standards, specifications, papers and textbooks. **Do not read the source of
another graphics, font, windowing or compositor project**, whatever its licence, while working on this one. The
organization's own repositories may be read. [docs/SOURCES.md](docs/SOURCES.md) lists what was used; add to it when you
use something new.

## Tests come first

1. Write the row. Run it and see it fail, for the reason you expect.
2. Commit it failing. Then make it pass, in another commit.
3. A test that has never failed proves nothing, so every kind of mistake we guard against also has a planted fault in
   `tests/plants.toml`. `tools/check-plants` puts each into a copy of the tree and demands that the named rows fail.

Expected pixels never come from the code under test. They come from `tests/reference`, which is written from
[docs/PIXELS.md](docs/PIXELS.md) and shares no code with `rows/`, or from values worked out by hand. The whole scenes in
`tests/scenes` are drawn by `tools/make-scenes`, a Python program that uses no part of the library. A commit that changes
a stored picture changes nothing else, and says why the pixels should change.

## Raw memory

`unsafe`, `extern` and `import c` appear in `rows/` and nowhere else, and `tools/check-source` holds that. Inside:

- Functions take and give no pointer and no address. Each checks its ranges once, before the first access.
- Each `unsafe` block says, in a `# Safety:` comment, what makes it true.
- Pixels are reached through `*u32` and coverage through `*u8`. Not through `*wrapping[u32]`: lupin 0.1.64 reads and
  writes only one byte through such a pointer. The arithmetic is done on `wrapping[u32]` values.
- No `assume noalias`. It gained no speed when it was measured, and a false one is undefined behaviour.

## Style

`wolf fmt` decides the layout. Commits are small, imperative and one line. Text here is public: plain words, no private
names.
