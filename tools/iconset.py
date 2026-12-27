"""What a set of icons must hold, beyond being icon files: docs/ICONS.md, "A set of icons".

A set is a directory with names.txt, for each name NAME-16.svg, and NAME.svg if it is also filled; and drawn/, with the
drawing tool's files where there were any."""
import re
from math import ceil

from flatten import Refused, extent, flatten
from icondraw import at_size
from iconfile import ONE, Fault, read
from paths import contours, stroked

BIG, SMALL, BIG_EDGE, SMALL_EDGE, THIN = 64, 16, 4, 1, 1.5
# The most work, and at how many pixels it is counted. Icon files come from outside the program that draws them, and a
# hostile or a broken one must not stall it; a set that keeps to this never meets the program's own bound.
BIG_WORK = 400000, 512  # a filled icon is drawn at up to 512; the dearest of the first set takes 305,064
SMALL_WORK = 200000, 64  # an outline is drawn at 16 and 32, so twice that is counted; the dearest takes 150,016


def names(text):
    """{name: whether it is also filled}, or a list of what is wrong."""
    out, bad = {}, []
    for n, line in enumerate(text.splitlines(), 1):
        words = line.split("#")[0].split()
        if not words:
            continue
        if len(words) != 2 or words[1] not in ("both", "outline") or not re.fullmatch(r"[a-z]+([._][a-z]+)*", words[0]) \
                or words[0] in out:
            bad.append((f"names.txt:{n}", "name", line.strip()))
        else:
            out[words[0]] = words[1] == "both"
    return out, bad


def work(icon, size):
    """How much work a picture is: docs/ICONS.md."""
    total = 0
    for steps, _, stroke in icon.shapes:
        placed = at_size(icon, steps, size)
        rings = contours(placed)
        thick = stroke and at_size(icon, [("M", stroke[2], 0)], size)[0][1]
        for ring in rings + (stroked(placed, thick) if thick else []):
            for a, b in zip(ring, ring[1:] + ring[:1]):
                low, high = sorted((a[1], b[1]))
                rows = min(ceil((high - 4) / 8), size * 32) - max(ceil((low - 4) / 8), 0)
                total += 8 + max(0, rows)
    return total


def faults(name, data, small, drawn=None, tones=None):
    """[(reason, what)] for one file of the set."""
    try:
        icon = read(data)
    except Fault as f:
        return [("file", f"{f} (line {f.line})")]
    out = []
    first = re.match(rb"\s*(?:<\?xml[^>]*>\s*)?<!--(.*?)-->", data, re.S)
    if first is None or b"SPDX-License-Identifier:" not in first[1]:
        out.append(("licence", "the first comment does not name it"))
    if icon.box != (SMALL if small else BIG):
        out.append(("box", str(icon.box)))
    paints = [p[0] for _, fill, stroke in icon.shapes for p in (fill, stroke) if p]
    used = {p[1] for p in paints if p[0] == "gradient"}
    if set(icon.gradients) - used:
        out.append(("gradient", "one is not used"))
    paints += [s[1] for g in icon.gradients.values() for s in g[2]]
    if any(p[0] == "plain" for p in paints):
        out.append(("tone", "a colour that is no tone"))
    if small:
        if any(p != ("tone", 1) for p in paints):
            out.append(("outline", "something but the first tone"))
        if any(fill or stroke[2] != THIN * ONE for _, fill, stroke in icon.shapes):
            out.append(("outline", f"a fill, or a line that is not {THIN}"))
    edge = SMALL_EDGE if small else BIG_EDGE
    for steps, _, stroke in icon.shapes:
        x, y, w, h = extent(steps)
        half = stroke[2] / 2 if stroke else 0
        if min(x, y) - half < edge * ONE or max(x + w, y + h) + half > (icon.box - edge) * ONE:
            out.append(("margin", f"{(x - half) / ONE:g} {(y - half) / ONE:g} to {(x + w + half) / ONE:g} {(y + h + half) / ONE:g}"))
            break
    most, size = SMALL_WORK if small else BIG_WORK
    if work(icon, size) > most:
        out.append(("work", f"{work(icon, size)} at {size}, wanted at most {most}"))
    if drawn is not None:
        try:
            if flatten(drawn, tones)[0].encode() != data:
                out.append(("drawn", "the flattener gives another file today"))
        except Refused as f:
            out.append(("drawn", str(f)))
    return out


def check(files, tones=None):
    """[(file, reason, what)] for {path in the set: bytes}."""
    if "names.txt" not in files:
        return [("names.txt", "missing", "")]
    listed, bad = names(files["names.txt"].decode())
    wanted = {f"{n}-16.svg" for n in listed} | {f"{n}.svg" for n, both in listed.items() if both}
    for f in sorted(wanted - set(files)):
        bad.append((f, "missing", "names.txt has it"))
    for f in sorted(files):
        if f == "names.txt" or f.startswith("drawn/") and f[6:] in files:
            continue
        if f not in wanted:
            bad.append((f, "name", "names.txt does not have it"))
            continue
        drawn = files.get("drawn/" + f)
        bad += [(f, *x) for x in faults(f, files[f], f.endswith("-16.svg"), drawn and drawn.decode(), tones)]
    return bad
