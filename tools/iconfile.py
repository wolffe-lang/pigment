"""Reads an icon file, written from docs/ICONS.md and not from the library.

read(data) gives an Icon, or raises Fault with a reason, a byte, a line and a name. It goes through the file once, from
the front; the first thing that is wrong is the one it names. Lengths and positions are whole millionths of a unit."""
import re

ONE = 10 ** 6
SPACE = b" \t\r\n"
COORDINATE, LENGTH, ROUND, SHARE = "coordinate", "length", "round", "share"
PAINT = {"fill": "paint", "fill-rule": "rule", "fill-opacity": SHARE, "stroke": "paint", "stroke-width": LENGTH,
         "stroke-linecap": "ends", "stroke-linejoin": "ends", "stroke-opacity": SHARE}
# For each element: where it may stand, its attributes and their kinds, and those that must be there, in this order.
TABLE = {
    "svg": ("", {"xmlns": "xmlns", "viewBox": "box"}, ["xmlns", "viewBox"]),
    "defs": ("svg", {}, []),
    "linearGradient": ("defs", {"id": "id", "gradientUnits": "units", "x1": COORDINATE, "y1": COORDINATE,
                                "x2": COORDINATE, "y2": COORDINATE}, ["id", "gradientUnits", "x1", "y1", "x2", "y2"]),
    "radialGradient": ("defs", {"id": "id", "gradientUnits": "units", "cx": COORDINATE, "cy": COORDINATE, "r": LENGTH},
                       ["id", "gradientUnits", "cx", "cy", "r"]),
    "stop": ("gradient", {"offset": SHARE, "stop-color": "colour", "stop-opacity": SHARE}, ["stop-color", "offset"]),
    "path": ("svg", {"d": "path", **PAINT}, ["d", "fill"]),
    "rect": ("svg", {"x": COORDINATE, "y": COORDINATE, "width": LENGTH, "height": LENGTH, "rx": ROUND, **PAINT},
             ["fill", "x", "y", "width", "height"]),
    "circle": ("svg", {"cx": COORDINATE, "cy": COORDINATE, "r": LENGTH, **PAINT}, ["fill", "cx", "cy", "r"]),
}


class Fault(Exception):
    def __init__(self, why, at, name=""):
        super().__init__(f"{why} at byte {at}: {name}")
        self.why, self.at, self.name, self.line = why, at, name, 0


class Icon:
    """`box`, the side of the box in units; `shapes`, each (steps, fill or None, stroke or None)."""
    def __init__(self):
        self.box, self.gradients, self.shapes = 0, {}, []


def number(data, at, end):
    """(millionths, the byte after it) of the number that starts here, or None if none does."""
    m = re.compile(rb"[+-]?(\d+(?:\.\d+)?|\.\d+)").match(data, at, end)
    if m is None:
        return None
    after = data[m.end():min(end, m.end() + 3)]
    whole, _, part = m[1].partition(b".")
    if len(part) > 6 or re.match(rb"\.(?!\d)|[eE][+-]?\d", after):
        raise Fault("number", at, m[0].decode()[:20])
    value = int(whole.lstrip(b"0")[:12] or 0) * ONE + int(part.ljust(6, b"0") or 0) if len(whole.lstrip(b"0")) <= 12 else 10 ** 19
    return (-value if data[at:at + 1] == b"-" else value), m.end()


class Reader:
    def __init__(self, data):
        self.data, self.i, self.icon = data, 0, Icon()

    # --- bytes
    def byte(self):
        """The byte here, 0 at the end; one that may not stand in a file is a fault."""
        if self.i >= len(self.data):
            return 0
        b = self.data[self.i]
        if b > 126 or b < 32 and b not in SPACE:
            raise Fault("not_text", self.i)
        return b

    def spaces(self):
        n = self.i
        while self.byte() and self.data[self.i] in SPACE:
            self.i += 1
        return self.i > n

    def need(self, word):
        for b in word:
            if self.byte() != b:
                raise Fault("not_formed", self.i, word.decode())
            self.i += 1

    def word(self):
        n = self.i
        while (b := self.byte()) and (chr(b).isalpha() or self.i > n and (chr(b).isdigit() or b == 45)):
            self.i += 1
        if self.i == n:
            raise Fault("not_formed", self.i, "name")
        if self.byte() == 58:
            raise Fault("not_allowed", n, "colon")
        return self.data[n:self.i].decode()

    def comment(self):
        self.i += 4
        while True:
            if self.i >= len(self.data):
                raise Fault("not_formed", self.i, "comment")
            b = self.data[self.i]
            if b == 45 and self.data[self.i:self.i + 2] == b"--":
                self.i += 2
                self.need(b">")
                return
            n = 1 if b < 128 else 2 if 0xC2 <= b < 0xE0 else 3 if 0xE0 <= b < 0xF0 else 4 if 0xF0 <= b < 0xF5 else 0
            try:
                bad = n == 0 or b == 127 or b < 32 and b not in SPACE or len(self.data[self.i:self.i + n].decode()) != 1
            except UnicodeDecodeError:
                bad = True
            if bad:
                raise Fault("not_text", self.i)
            self.i += n

    def between(self):
        """Skip space and comments; at a tag say "open" or "close", at the end say ""."""
        while True:
            self.spaces()
            b = self.byte()
            if b == 0:
                if self.i < len(self.data):
                    raise Fault("not_text", self.i)
                return ""
            if b != 60:
                raise Fault("not_allowed", self.i, "entity" if b == 38 else "text")
            rest = self.data[self.i:self.i + 9]
            if rest.startswith(b"<!--"):
                self.comment()
            elif rest.startswith(b"<!DOCTYPE"):
                raise Fault("not_allowed", self.i, "DOCTYPE")
            elif rest.startswith(b"<![CDATA["):
                raise Fault("not_allowed", self.i, "CDATA")
            elif rest.startswith(b"<?"):
                raise Fault("not_allowed", self.i, "instruction")
            else:
                return "close" if rest.startswith(b"</") else "open"

    # --- the file
    def read(self):
        for q in (b'"', b"'"):
            for r in (b'"', b"'"):
                first = b"<?xml version=" + q + b"1.0" + q + b" encoding=" + r + b"UTF-8" + r + b"?>"
                if self.data.startswith(first):
                    self.i = len(first)
        kind = self.between()
        if kind != "open":
            raise Fault("missing", self.i, "svg")
        self.element("")
        if self.between() != "":
            raise Fault("not_formed", self.i, "end")
        return self.icon

    def element(self, inside):
        """One element and what is in it. There is no deeper nesting than svg, defs, gradient, stop."""
        start = self.i
        self.i += 1
        name = self.word()
        if name not in TABLE or TABLE[name][0] != inside:
            raise Fault("element", start, name)
        if name == "defs" and (self.icon.shapes or getattr(self, "defs", False)):
            raise Fault("element", start, name)
        if name == "defs":
            self.defs = True
        kinds, must = TABLE[name][1:]
        values = {}
        while True:
            spaced = self.spaces()
            if self.byte() in (47, 62):
                break
            if not spaced:
                raise Fault("not_formed", self.i, "space")
            at = self.i
            key = self.word()
            if key in values:
                raise Fault("not_formed", at, key)
            if key not in kinds:
                raise Fault("attribute", at, key)
            self.spaces()
            self.need(b"=")
            self.spaces()
            quote = self.byte()
            if quote not in b"\"'" or quote == 0:
                raise Fault("not_formed", self.i, "quote")
            self.i += 1
            first = self.i
            while self.byte() != quote:
                if self.byte() == 0:
                    raise Fault("not_formed", self.i, "quote")
                if self.byte() == 60:
                    raise Fault("not_formed", self.i, "<")
                if self.byte() == 38:
                    raise Fault("not_allowed", self.i, "entity")
                self.i += 1
            values[key] = self.value(kinds[key], key, first, self.i)
            self.i += 1
        empty = self.byte() == 47
        self.need(b"/>" if empty else b">")
        for key in must:
            if key not in values:
                raise Fault("missing", start, key)
        self.begin(name, values, start)
        if not empty:
            self.inside(name)
        self.end(name, start)

    def inside(self, name):
        holds = {"svg": "svg", "defs": "defs", "linearGradient": "gradient", "radialGradient": "gradient"}.get(name)
        while True:
            kind = self.between()
            if kind == "":
                raise Fault("not_formed", self.i, name)
            if kind == "close":
                start = self.i
                self.i += 2
                if self.word() != name:
                    raise Fault("not_formed", start, name)
                self.spaces()
                self.need(b">")
                return
            if holds is None:
                start = self.i
                self.i += 1
                raise Fault("element", start, self.word())
            self.element(holds)

    # --- one value
    def value(self, kind, key, at, end):
        text = self.data[at:end].decode()
        if kind == "xmlns":
            if text != "http://www.w3.org/2000/svg":
                raise Fault("attribute", at, key)
        elif kind == "units":
            if text != "userSpaceOnUse":
                raise Fault("attribute", at, key)
        elif kind == "rule":
            if text not in ("nonzero", "evenodd"):
                raise Fault("attribute", at, key)
            return text == "evenodd"
        elif kind == "ends":
            if text != "round":
                raise Fault("stroke", at, key)
        elif kind == "box":
            m = re.fullmatch(r"0 0 (\d+) (\d+)", text)
            if m is None:
                raise Fault("number", at, key)
            if m[1] != m[2] or m[1].startswith("0") or len(m[1]) > 4 or int(m[1]) > 4096:
                raise Fault("range", at, key)
            self.icon.box = int(m[1])
        elif kind == "id":
            if re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", text) is None or text in self.icon.gradients:
                raise Fault("reference", at, text)
            return text
        elif kind in ("colour", "paint"):
            return self.colour(text, kind, at)
        elif kind == "path":
            return self.path(at, end)
        else:
            return self.measure(kind, key, at, end)

    def measure(self, kind, key, at, end):
        got = number(self.data, at, end)
        if got is None:
            raise Fault("number", at, key)
        v, i = got
        if i < end:
            raise Fault("unit" if chr(self.data[i]).isalpha() or self.data[i] == 37 else "number", at, key)
        most = ONE if kind == SHARE else 32 * self.icon.box * ONE
        least = {COORDINATE: -most, LENGTH: 1, ROUND: 0, SHARE: 0}[kind]
        if not least <= v <= most:
            raise Fault("range", at, key)
        return v

    def colour(self, text, kind, at):
        """("tone", 1 or 2), ("plain", 0xrrggbb), ("gradient", its id) or None."""
        def plain(t):
            if re.fullmatch(r"#[0-9a-fA-F]{6}", t):
                return int(t[1:], 16)
            if re.fullmatch(r"#[0-9a-fA-F]{3}", t):
                return int("".join(c + c for c in t[1:]), 16)
            return None
        if kind == "paint" and text == "none":
            return None
        if plain(text) is not None:
            return ("plain", plain(text))
        m = re.fullmatch(r"var\(--tone-([12]),( *)(#[0-9a-fA-F]+)\)", text)
        if m and plain(m[3]) is not None:
            return ("tone", int(m[1]))
        m = re.fullmatch(r"url\(#([A-Za-z][A-Za-z0-9_-]*)\)", text)
        if kind == "paint" and m:
            if m[1] not in self.icon.gradients:
                raise Fault("reference", at, m[1])
            return ("gradient", m[1])
        raise Fault("colour", at, text[:30])

    def path(self, i, end):
        """Steps M, L, Q, C and Z with absolute positions."""
        data, far = self.data, 32 * self.icon.box * ONE
        steps = []
        x = y = sx = sy = 0
        handle, last, empty = None, "", False

        def skip(j):
            while j < end and data[j] in SPACE:
                j += 1
            return j

        def comma(j):
            j = skip(j)
            return skip(j + 1) if j < end and data[j] == 44 else j

        i = skip(i)
        while i < end:
            letter = chr(data[i])
            if letter in "Aa":
                raise Fault("arc", i, letter)
            if letter not in "MmLlHhVvCcSsQqTtZz" or not steps and letter not in "Mm":
                raise Fault("path", i, letter)
            if letter in "Mm" and empty:
                raise Fault("path", i, letter)
            kind = letter.upper()
            i += 1
            if kind == "Z":
                steps.append(("Z",))
                x, y, handle, last, empty = sx, sy, None, "Z", False
                i = skip(i)
                continue
            i = skip(i)
            count = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2}[kind]
            first = True
            while True:
                begin, values = i, []
                for k in range(count):
                    if k:
                        i = comma(i)
                    got = number(data, i, end) if i < end else None
                    if got is None:
                        raise Fault("path", i, letter)
                    if abs(got[0]) > far:
                        raise Fault("range", i, letter)
                    values.append(got[0])
                    i = got[1]
                bx, by = (x, y) if letter.islower() else (0, 0)
                if kind == "H":
                    at = [(bx + values[0], y)]
                elif kind == "V":
                    at = [(x, by + values[0])]
                else:
                    at = [(bx + a, by + b) for a, b in zip(values[::2], values[1::2])]
                if kind == "S":
                    at.insert(0, (2 * x - handle[0], 2 * y - handle[1]) if last in "CS" and handle else (x, y))
                if kind == "T":
                    at.insert(0, (2 * x - handle[0], 2 * y - handle[1]) if last in "QT" and handle else (x, y))
                if any(abs(v) > far for p in at for v in p):
                    raise Fault("range", begin, letter)
                moved = kind == "M" and first
                step = "M" if moved else {"M": "L", "H": "L", "V": "L", "S": "C", "T": "Q"}.get(kind, kind)
                steps.append((step, *(v for p in at for v in p)))
                x, y = at[-1]
                handle = at[-2] if step in "CQ" else None
                last, empty = kind if step in "CQ" else "L", moved
                if moved:
                    sx, sy = x, y
                first = False
                i = skip(i)
                more = comma(i)
                if more == i and (more >= end or chr(data[more]) not in "+-.0123456789"):
                    break
                i = more
        if not steps or empty:
            raise Fault("path", end, "end")
        return steps

    # --- what it means
    def begin(self, name, v, start):
        if name in ("linearGradient", "radialGradient"):
            keys = ("x1", "y1", "x2", "y2") if name[0] == "l" else ("cx", "cy", "r")
            self.stops = []
            self.gradient = (v["id"], name[0], tuple(v[k] for k in keys), self.stops)
        elif name == "stop":
            if self.stops and v["offset"] < self.stops[-1][0]:
                raise Fault("range", start, "offset")
            self.stops.append((v["offset"], v["stop-color"], v.get("stop-opacity", ONE)))
        elif name in ("path", "rect", "circle"):
            stroke = v.get("stroke")
            extras = [k for k in ("stroke-width", "stroke-linecap", "stroke-linejoin") if k in v]
            if stroke is None and (extras or "stroke-opacity" in v):
                raise Fault("stroke", start, (extras or ["stroke-opacity"])[0])
            for k in ("stroke-width", "stroke-linecap", "stroke-linejoin"):
                if stroke is not None and k not in v:
                    raise Fault("missing", start, k)
            if stroke is None and v["fill"] is None:
                raise Fault("missing", start, "paint")
            steps = {"path": lambda: v["d"], "rect": lambda: box(v), "circle": lambda: ring(v["cx"], v["cy"], v["r"])}[name]()
            fill = v["fill"] and (v["fill"], v.get("fill-opacity", ONE), v.get("fill-rule", False))
            self.icon.shapes.append((steps, fill, stroke and (stroke, v.get("stroke-opacity", ONE), v["stroke-width"])))

    def end(self, name, start):
        if name in ("linearGradient", "radialGradient"):
            if len(self.stops) < 2:
                raise Fault("missing", start, "stop")
            self.icon.gradients[self.gradient[0]] = self.gradient[1:]
        if name == "svg" and not self.icon.shapes:
            raise Fault("missing", start, "shape")


def handle(r):
    """How far a quarter circle's handles lie from its ends: 0.5522847498 r, to the nearest."""
    return (2 * 5522847498 * r + 10 ** 10) // (2 * 10 ** 10)


def quarter(x0, y0, x1, y1, along):
    """From x0, y0 to x1, y1, leaving along x or along y."""
    kx = handle(abs(x1 - x0)) * (1 if x1 > x0 else -1)
    ky = handle(abs(y1 - y0)) * (1 if y1 > y0 else -1)
    return ("C", x0 + kx, y0, x1, y1 - ky, x1, y1) if along else ("C", x0, y0 + ky, x1 - kx, y1, x1, y1)


def ring(cx, cy, r):
    return [("M", cx + r, cy), quarter(cx + r, cy, cx, cy + r, False), quarter(cx, cy + r, cx - r, cy, True),
            quarter(cx - r, cy, cx, cy - r, False), quarter(cx, cy - r, cx + r, cy, True), ("Z",)]


def box(v):
    x, y, w, h = v["x"], v["y"], v["width"], v["height"]
    rx, ry = min(v.get("rx", 0), w // 2), min(v.get("rx", 0), h // 2)
    if rx == 0 or ry == 0:
        return [("M", x, y), ("L", x + w, y), ("L", x + w, y + h), ("L", x, y + h), ("Z",)]
    return [("M", x + rx, y), ("L", x + w - rx, y), quarter(x + w - rx, y, x + w, y + ry, True), ("L", x + w, y + h - ry),
            quarter(x + w, y + h - ry, x + w - rx, y + h, False), ("L", x + rx, y + h),
            quarter(x + rx, y + h, x, y + h - ry, True), ("L", x, y + ry), quarter(x, y + ry, x + rx, y, False), ("Z",)]


def read(data):
    try:
        return Reader(data).read()
    except Fault as f:
        f.line = data[:f.at].count(b"\n") + 1
        raise
