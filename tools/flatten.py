"""Turns what a drawing tool exports into the exact part of SVG in docs/ICONS.md: the same drawing, or a refusal by name.

flatten(text, tones) gives (the file as text, what was left out). Sections are those of SVG 2 and CSS Color 4."""
import re
import xml.parsers.expat
from math import atan2, cos, hypot, pi, radians, sin, sqrt, tan

SVG, XLINK = "http://www.w3.org/2000/svg", "http://www.w3.org/1999/xlink"
CURB = 0.5522847498
NAMES = dict(x.split(":") for x in """
    aliceblue:f0f8ff antiquewhite:faebd7 aqua:00ffff aquamarine:7fffd4 azure:f0ffff beige:f5f5dc bisque:ffe4c4
    black:000000 blanchedalmond:ffebcd blue:0000ff blueviolet:8a2be2 brown:a52a2a burlywood:deb887
    cadetblue:5f9ea0 chartreuse:7fff00 chocolate:d2691e coral:ff7f50 cornflowerblue:6495ed cornsilk:fff8dc
    crimson:dc143c cyan:00ffff darkblue:00008b darkcyan:008b8b darkgoldenrod:b8860b darkgray:a9a9a9
    darkgreen:006400 darkgrey:a9a9a9 darkkhaki:bdb76b darkmagenta:8b008b darkolivegreen:556b2f darkorange:ff8c00
    darkorchid:9932cc darkred:8b0000 darksalmon:e9967a darkseagreen:8fbc8f darkslateblue:483d8b
    darkslategray:2f4f4f darkslategrey:2f4f4f darkturquoise:00ced1 darkviolet:9400d3 deeppink:ff1493
    deepskyblue:00bfff dimgray:696969 dimgrey:696969 dodgerblue:1e90ff firebrick:b22222 floralwhite:fffaf0
    forestgreen:228b22 fuchsia:ff00ff gainsboro:dcdcdc ghostwhite:f8f8ff gold:ffd700 goldenrod:daa520 gray:808080
    green:008000 greenyellow:adff2f grey:808080 honeydew:f0fff0 hotpink:ff69b4 indianred:cd5c5c indigo:4b0082
    ivory:fffff0 khaki:f0e68c lavender:e6e6fa lavenderblush:fff0f5 lawngreen:7cfc00 lemonchiffon:fffacd
    lightblue:add8e6 lightcoral:f08080 lightcyan:e0ffff lightgoldenrodyellow:fafad2 lightgray:d3d3d3
    lightgreen:90ee90 lightgrey:d3d3d3 lightpink:ffb6c1 lightsalmon:ffa07a lightseagreen:20b2aa
    lightskyblue:87cefa lightslategray:778899 lightslategrey:778899 lightsteelblue:b0c4de lightyellow:ffffe0
    lime:00ff00 limegreen:32cd32 linen:faf0e6 magenta:ff00ff maroon:800000 mediumaquamarine:66cdaa
    mediumblue:0000cd mediumorchid:ba55d3 mediumpurple:9370db mediumseagreen:3cb371 mediumslateblue:7b68ee
    mediumspringgreen:00fa9a mediumturquoise:48d1cc mediumvioletred:c71585 midnightblue:191970 mintcream:f5fffa
    mistyrose:ffe4e1 moccasin:ffe4b5 navajowhite:ffdead navy:000080 oldlace:fdf5e6 olive:808000 olivedrab:6b8e23
    orange:ffa500 orangered:ff4500 orchid:da70d6 palegoldenrod:eee8aa palegreen:98fb98 paleturquoise:afeeee
    palevioletred:db7093 papayawhip:ffefd5 peachpuff:ffdab9 peru:cd853f pink:ffc0cb plum:dda0dd powderblue:b0e0e6
    purple:800080 rebeccapurple:663399 red:ff0000 rosybrown:bc8f8f royalblue:4169e1 saddlebrown:8b4513
    salmon:fa8072 sandybrown:f4a460 seagreen:2e8b57 seashell:fff5ee sienna:a0522d silver:c0c0c0 skyblue:87ceeb
    slateblue:6a5acd slategray:708090 slategrey:708090 snow:fffafa springgreen:00ff7f steelblue:4682b4 tan:d2b48c
    teal:008080 thistle:d8bfd8 tomato:ff6347 turquoise:40e0d0 violet:ee82ee wheat:f5deb3 white:ffffff
    whitesmoke:f5f5f5 yellow:ffff00 yellowgreen:9acd32
""".split())  # CSS Color 4, 6.1
UNITS = {"": 1, "px": 1, "pt": 96 / 72, "pc": 16, "in": 96, "cm": 96 / 2.54, "mm": 96 / 25.4}  # CSS: 96 pixels an inch
REFUSED = {"text": "text", "tspan": "text", "textPath": "text", "filter": "filter", "mask": "mask", "image": "image",
           "foreignObject": "unknown", "script": "script", "style": "style_sheet", "use": "use", "symbol": "use",
           "pattern": "pattern", "marker": "marker", "animate": "animation", "animateTransform": "animation",
           "animateMotion": "animation", "set": "animation", "switch": "unknown", "a": "unknown"}
INHERITED = {"fill": "black", "fill-rule": "nonzero", "fill-opacity": "1", "stroke": "none", "stroke-width": "1",
             "stroke-linecap": "butt", "stroke-linejoin": "miter", "stroke-opacity": "1", "stroke-dasharray": "none",
             "color": "black", "visibility": "visible", "marker": "none", "marker-start": "none", "marker-mid": "none",
             "marker-end": "none"}
ALONE = {"opacity": "1", "clip-path": "none", "mask": "none", "filter": "none", "display": "inline", "mix-blend-mode": "normal"}
# Properties that change nothing in what is left once the rest is taken.
IDLE = {"stroke-miterlimit", "stroke-dashoffset", "clip-rule", "overflow", "paint-order", "enable-background", "isolation",
        "shape-rendering", "color-rendering", "color-interpolation", "color-interpolation-filters", "image-rendering",
        "vector-effect", "font-family", "font-size", "font-weight", "font-style", "line-height", "text-anchor", "letter-spacing",
        "word-spacing", "text-align", "writing-mode", "solid-color", "solid-opacity", "stop-color", "stop-opacity", "white-space"}
SHAPES = {"path": "d", "rect": "x y width height rx ry", "circle": "cx cy r", "ellipse": "cx cy rx ry", "line": "x1 y1 x2 y2",
          "polyline": "points", "polygon": "points"}


class Refused(Exception):
    def __init__(self, why, line, what=""):
        super().__init__(f"{why} at line {line}: {what}")
        self.why, self.line, self.what = why, line, what


class Node:
    def __init__(self, name, attributes, line):
        self.name, self.attributes, self.line, self.inside, self.text = name, attributes, line, [], ""


def parse(text, dropped, kept):
    """The tree. Comments go, but one that speaks of a licence or of copyright is put in `kept`."""
    parser = xml.parsers.expat.ParserCreate(namespace_separator=" ")
    top, stack, outside = Node("", {}, 0), [], []
    stack.append(top)

    def start(name, attributes):
        space, _, local = name.rpartition(" ")
        if outside or space not in (SVG, "") or local in ("title", "desc", "metadata"):
            outside.append(name)
            dropped.append(local)
            return
        mine = {}
        for k, v in attributes.items():
            where, _, key = k.rpartition(" ")
            if where in ("", XLINK):
                mine[key] = v
            else:
                dropped.append(key)
        node = Node(local, mine, parser.CurrentLineNumber)
        stack[-1].inside.append(node)
        stack.append(node)

    def end(_):
        if outside:
            outside.pop()
        else:
            stack.pop()

    def said(data):
        if not outside:
            stack[-1].text += data

    def comment(data):
        if re.search(r"licen[cs]e|copyright|spdx|\u00a9", data, re.I):
            kept.append(data.strip())
        else:
            dropped.append("a comment")

    def entity(*_):
        raise Refused("not_formed", parser.CurrentLineNumber, "an entity of its own")
    parser.StartElementHandler, parser.EndElementHandler, parser.CharacterDataHandler = start, end, said
    parser.EntityDeclHandler, parser.CommentHandler = entity, comment
    try:
        parser.Parse(text, True)
    except xml.parsers.expat.ExpatError as e:
        raise Refused("not_formed", e.lineno, str(e)) from e
    return top.inside[0]


# --- numbers, colours, matrices
def number(text, line, what=""):
    m = re.fullmatch(r"\s*([+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)\s*([a-zA-Z%]*)\s*", text)
    if m is None:
        raise Refused("not_formed", line, f"{what}={text!r}")
    if m[2] == "%":
        raise Refused("percent", line, what)
    if m[2] not in UNITS:
        raise Refused("unknown", line, f"the unit {m[2]} of {what}")
    return float(m[1]) * UNITS[m[2]]


def part_of(text, line, what):
    """A number, or a percentage as a part of 1: for opacities and in a gradient."""
    return float(text.strip()[:-1]) / 100 if re.fullmatch(r"\s*[+-]?[\d.]+%\s*", text) else number(text, line, what)


def between(v):
    return min(1.0, max(0.0, v))


def colour(text, line, current="black"):
    """(#rrggbb, opacity), or None for none, or the text of a tone."""
    t = text.strip()
    if re.fullmatch(r"var\(--tone-[12], *#(?:[0-9a-fA-F]{3}){1,2}\)", t):
        return t, 1.0
    low = t.lower()
    if low == "none":
        return None
    if low == "transparent":
        return "#000000", 0.0
    if low == "currentcolor":
        return colour(current, line)
    if low in NAMES:
        return "#" + NAMES[low], 1.0
    if re.fullmatch(r"#(?:[0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})", low):
        digits = low[1:] if len(low) > 5 else "".join(c + c for c in low[1:])
        return "#" + digits[:6], int(digits[6:] or "ff", 16) / 255
    m = re.fullmatch(r"rgba?\(([^()]*)\)", low)
    if m:
        parts = [p for p in re.split(r"[\s,/]+", m[1].strip()) if p]
        if len(parts) in (3, 4):
            rgb = [part_of(p, line, "rgb") * (255 if "%" in p else 1) for p in parts[:3]]
            whole = [int(min(255, max(0, v)) + .5) for v in rgb]
            return "#%02x%02x%02x" % tuple(whole), between(part_of(parts[3], line, "rgb")) if len(parts) == 4 else 1.0
    raise Refused("unknown", line, f"the colour {t}")


def times(m, n):
    """First n, then m; a matrix is (a, b, c, d, e, f) as in Coordinate Systems, 8.4."""
    a, b, c, d, e, f = m
    g, h, i, j, k, l = n
    return a * g + c * h, b * g + d * h, a * i + c * j, b * i + d * j, a * k + c * l + e, b * k + d * l + f


def at(m, x, y):
    return m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]


SAME = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def matrix(text, line):
    out, rest = SAME, text.strip()
    while rest:
        m = re.match(r"(\w+)\s*\(([^()]*)\)[\s,]*", rest)
        if m is None:
            raise Refused("not_formed", line, f"transform={text!r}")
        v = [number(x, line, "transform") for x in re.split(r"[\s,]+", m[2].strip()) if x]
        turn = radians(v[0]) if v else 0
        kinds = {("matrix", 6): lambda: tuple(v), ("translate", 1): lambda: (1, 0, 0, 1, v[0], 0),
                 ("translate", 2): lambda: (1, 0, 0, 1, v[0], v[1]), ("scale", 1): lambda: (v[0], 0, 0, v[0], 0, 0),
                 ("scale", 2): lambda: (v[0], 0, 0, v[1], 0, 0),
                 ("rotate", 1): lambda: (cos(turn), sin(turn), -sin(turn), cos(turn), 0, 0),
                 ("rotate", 3): lambda: times((1, 0, 0, 1, v[1], v[2]), times(
                     (cos(turn), sin(turn), -sin(turn), cos(turn), 0, 0), (1, 0, 0, 1, -v[1], -v[2]))),
                 ("skewX", 1): lambda: (1, 0, tan(turn), 1, 0, 0), ("skewY", 1): lambda: (1, tan(turn), 0, 1, 0, 0)}
        if (m[1], len(v)) not in kinds:
            raise Refused("not_formed", line, f"transform={m[0]!r}")
        out, rest = times(out, kinds[m[1], len(v)]()), rest[m.end():]
    return out


def even(m):
    """How much a matrix enlarges, if by the same in every direction, or else None."""
    a, b, c, d = m[:4]
    size = max(map(abs, (a, b, c, d))) or 1
    near = abs(a * c + b * d) < 1e-9 * size * size and abs(a * a + b * b - c * c - d * d) < 1e-9 * size * size
    return sqrt(abs(a * d - b * c)) if near else None


# --- outlines: steps M, L, Q, C and Z with absolute positions
def arc(x1, y1, rx, ry, turn, large, sweep, x2, y2):
    """Cubics for an arc, a quarter turn each at most: SVG 2, B.2.4 and B.2.5."""
    rx, ry = abs(rx), abs(ry)
    if (x1, y1) == (x2, y2):
        return []
    if rx == 0 or ry == 0:
        return [("L", x2, y2)]
    c, s = cos(radians(turn)), sin(radians(turn))
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    u, v = c * dx + s * dy, -s * dx + c * dy
    big = (u / rx) ** 2 + (v / ry) ** 2
    if big > 1:
        rx, ry = rx * sqrt(big), ry * sqrt(big)
    under = (rx * v) ** 2 + (ry * u) ** 2
    k = sqrt(max(0.0, (rx * ry) ** 2 - under) / under) * (-1 if large == sweep else 1)
    cu, cv = k * rx * v / ry, -k * ry * u / rx
    m = times((c, s, -s, c, (x1 + x2) / 2, (y1 + y2) / 2), times((1, 0, 0, 1, cu, cv), (rx, 0, 0, ry, 0, 0)))
    first = atan2((v - cv) / ry, (u - cu) / rx)
    way = atan2((-v - cv) / ry, (-u - cu) / rx) - first
    if sweep and way < 0:
        way += 2 * pi
    if not sweep and way > 0:
        way -= 2 * pi
    n = max(1, int(abs(way) / (pi / 2) + 1 - 1e-9))
    part, out = way / n, []
    h = 4 / 3 * tan(part / 4)
    for i in range(n):
        a, b = first + i * part, first + (i + 1) * part
        out.append(("C", *at(m, cos(a) - h * sin(a), sin(a) + h * cos(a)), *at(m, cos(b) + h * sin(b), sin(b) - h * cos(b)),
                    *((x2, y2) if i == n - 1 else at(m, cos(b), sin(b)))))
    return out


def path(text, line):
    """9.3.9, with everything as absolute steps. What follows an error is not drawn by SVG; here it is refused."""
    count = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}
    steps, i = [], 0
    x = y = sx = sy = 0.0
    handle = None
    one = re.compile(r"[\s,]*([+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)")
    flag = re.compile(r"[\s,]*([01])")
    while text[i:].strip():
        i += len(text[i:]) - len(text[i:].lstrip())
        letter = text[i]
        kind = letter.upper()
        if kind not in count or not steps and kind != "M":
            raise Refused("not_formed", line, f"path data at {text[i:i + 12]!r}")
        i += 1
        if kind == "Z":
            steps.append(("Z",))
            x, y, handle = sx, sy, None
            continue
        first = True
        while first or one.match(text, i):
            v = []
            for k in range(count[kind]):
                m = (flag if kind == "A" and k in (3, 4) else one).match(text, i)
                if m is None:
                    raise Refused("not_formed", line, f"path data at {text[i:i + 12]!r}")
                v.append(float(m[1]))
                i = m.end()
            bx, by = (x, y) if letter.islower() else (0.0, 0.0)
            if kind == "A":
                ex, ey = bx + v[5], by + v[6]
                steps += arc(x, y, *v[:5], ex, ey)
                x, y, handle = ex, ey, None
            else:
                p = {"H": [(bx + v[0], y)], "V": [(x, by + v[0])]}.get(kind) or [(bx + a, by + b) for a, b in zip(v[::2], v[1::2])]
                if kind in "ST":
                    mine = handle and handle[0] == {"S": "C", "T": "Q"}[kind]
                    p.insert(0, (2 * x - handle[1], 2 * y - handle[2]) if mine else (x, y))
                step = ("M" if first else "L") if kind == "M" else {"H": "L", "V": "L", "S": "C", "T": "Q"}.get(kind, kind)
                steps.append((step, *(c for q in p for c in q)))
                x, y = p[-1]
                handle = (step, *p[-2]) if step in "CQ" else None
                if step == "M":
                    sx, sy = x, y
            first = False
    # A place where nothing begins is not drawn.
    return [s for n, s in enumerate(steps) if s[0] != "M" or n + 1 < len(steps) and steps[n + 1][0] != "M"]


def ellipse(cx, cy, rx, ry):
    kx, ky = CURB * rx, CURB * ry
    return [("M", cx + rx, cy), ("C", cx + rx, cy + ky, cx + kx, cy + ry, cx, cy + ry),
            ("C", cx - kx, cy + ry, cx - rx, cy + ky, cx - rx, cy), ("C", cx - rx, cy - ky, cx - kx, cy - ry, cx, cy - ry),
            ("C", cx + kx, cy - ry, cx + rx, cy - ky, cx + rx, cy), ("Z",)]


def rounded(x, y, w, h, rx, ry):
    if rx == 0 or ry == 0:
        return [("M", x, y), ("L", x + w, y), ("L", x + w, y + h), ("L", x, y + h), ("Z",)]
    kx, ky, r, b = rx * (1 - CURB), ry * (1 - CURB), x + w, y + h
    return [("M", x + rx, y), ("L", r - rx, y), ("C", r - kx, y, r, y + ky, r, y + ry), ("L", r, b - ry),
            ("C", r, b - ky, r - kx, b, r - rx, b), ("L", x + rx, b), ("C", x + kx, b, x, b - ky, x, b - ry), ("L", x, y + ry),
            ("C", x, y + ky, x + kx, y, x + rx, y), ("Z",)]


def extent(steps):
    """The smallest box around an outline, curves and not their handles: x, y, width, height."""
    points, last, start = [], None, None
    for s in steps:
        if s[0] == "Z":
            last = start
            continue
        p = list(zip(s[1::2], s[2::2]))
        points.append(p[-1])
        if s[0] in "QC":
            for axis in (0, 1):
                v = [q[axis] for q in (last, *p)]
                if s[0] == "Q":
                    a, b, c = 0, 2 * (v[0] - 2 * v[1] + v[2]), 2 * (v[1] - v[0])
                else:
                    a, b, c = 3 * (v[3] - 3 * v[2] + 3 * v[1] - v[0]), 6 * (v[2] - 2 * v[1] + v[0]), 3 * (v[1] - v[0])
                if abs(a) < 1e-12:
                    roots = [-c / b] if b else []
                else:
                    under = b * b - 4 * a * c
                    roots = [(-b + e * sqrt(under)) / (2 * a) for e in (1, -1)] if under >= 0 else []
                for t in roots:
                    if 0 < t < 1:
                        q = [last, *p]
                        while len(q) > 1:
                            q = [(m[0] + (n[0] - m[0]) * t, m[1] + (n[1] - m[1]) * t) for m, n in zip(q, q[1:])]
                        points.append(q[0])
        last = p[-1]
        if s[0] == "M":
            start = last
    xs, ys = zip(*points)
    return min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)


# --- the drawing
def said(v):
    """A number to the nearest millionth, as short as it goes."""
    text = f"{v:.6f}".rstrip("0").rstrip(".")
    return "0" if text == "-0" else text


class Flattener:
    def __init__(self, tones):
        self.tones, self.dropped, self.kept, self.by_id, self.gradients, self.shapes, self.box = tones, [], [], {}, [], [], 0

    def style(self, node, above):
        """All properties of an element: what it inherits, its attributes, then its style attribute."""
        own = {k: v for k, v in node.attributes.items() if k in INHERITED or k in ALONE}
        for part in node.attributes.get("style", "").split(";"):
            key, _, value = part.partition(":")
            key, value = key.strip(), value.strip()
            if key in INHERITED or key in ALONE:
                own[key] = value
            elif key and key not in IDLE and not key.startswith("-"):
                raise Refused("unknown", node.line, f"the property {key}")
        out = {**above, **ALONE, **{k: v for k, v in own.items() if v != "inherit"}}
        for key, why in (("mask", "mask"), ("filter", "filter"), ("marker", "marker"), ("marker-start", "marker"),
                         ("marker-mid", "marker"), ("marker-end", "marker")):
            if out[key] != "none":
                raise Refused(why, node.line, key)
        if out["display"] == "none" or out["visibility"] != "visible":
            raise Refused("hidden", node.line, node.name)
        if out["mix-blend-mode"] != "normal":
            raise Refused("blend", node.line, out["mix-blend-mode"])
        return out

    def known(self, node, names):
        for k in node.attributes:
            if k in ("id", "style", "transform") or k in INHERITED or k in ALONE or k in names.split() or k in IDLE:
                continue
            if k == "class":
                raise Refused("style_sheet", node.line, k)
            if k.startswith("on"):
                raise Refused("script", node.line, k)
            if k in ("lang", "space", "role", "tabindex") or k.startswith(("data-", "aria-")):
                self.dropped.append(k)
                continue
            raise Refused("unknown", node.line, f"{k} on {node.name}")

    def root(self, node):
        if node.name != "svg":
            raise Refused("unknown", node.line, node.name)
        self.known(node, "viewBox width height version baseProfile x y preserveAspectRatio")
        size = [node.attributes.get(k) for k in ("width", "height")]
        if "viewBox" in node.attributes:
            box = [number(v, node.line, "viewBox") for v in re.split(r"[\s,]+", node.attributes["viewBox"].strip())]
        elif None in size:
            raise Refused("box", node.line, "no viewBox and no size")
        else:
            box = [0, 0, *(number(v, node.line, "size") for v in size)]
        if len(box) != 4 or box[2] != box[3] or box[2] != int(box[2]) or not 1 <= box[2] <= 4096:
            raise Refused("box", node.line, str(box))
        self.box = int(box[2])

        def index(n):
            if "id" in n.attributes:
                self.by_id[n.attributes["id"]] = n
            for m in n.inside:
                index(m)
        index(node)
        self.walk(node, (1, 0, 0, 1, -box[0], -box[1]), dict(INHERITED), 1.0)

    def painted(self):
        """How many fills and strokes there are so far."""
        return sum(k in ("fill", "stroke") and v != "none" for _, paints, _ in self.shapes for k, v in paints)

    def walk(self, node, m, above, fade):
        style = self.style(node, above)
        fade *= between(part_of(style["opacity"], node.line, "opacity"))
        before = self.painted()
        if node.name not in SHAPES and node.text.strip():
            raise Refused("text", node.line, node.text.strip()[:20])
        self.clip(node, style, m)
        for n in node.inside:
            if n.name in REFUSED:
                raise Refused(REFUSED[n.name], n.line, n.name)
            if n.name in ("defs", "linearGradient", "radialGradient", "clipPath"):
                for inner in n.inside if n.name == "defs" else ():
                    if inner.name in REFUSED:
                        raise Refused(REFUSED[inner.name], inner.line, inner.name)
                continue
            if n.name == "g":
                self.known(n, "")
                self.walk(n, times(m, matrix(n.attributes.get("transform", ""), n.line)), style, fade)
            elif n.name in SHAPES:
                self.shape(n, times(m, matrix(n.attributes.get("transform", ""), n.line)), style, fade)
            elif n.name == "svg":
                raise Refused("unknown", n.line, "svg inside svg")
            else:
                raise Refused("unknown", n.line, n.name)
        if part_of(style["opacity"], node.line, "opacity") < 1 and self.painted() - before > 1:
            raise Refused("group_opacity", node.line, node.name)

    def clip(self, node, style, m):
        if style["clip-path"] == "none":
            return
        got = re.fullmatch(r"url\([\"']?#([^\"')]+)[\"']?\)", style["clip-path"].strip())
        by = self.by_id.get(got[1]) if got else None
        # Only a plain rectangle that covers the box takes nothing away.
        if by is not None and len(by.inside) == 1 and by.inside[0].name == "rect" and "clipPathUnits" not in by.attributes:
            r = by.inside[0]
            if "rx" not in r.attributes and "ry" not in r.attributes and "clip-path" not in r.attributes:
                x, y, w, h = (number(r.attributes.get(k, "0"), r.line, k) for k in ("x", "y", "width", "height"))
                t = times(times(m, matrix(by.attributes.get("transform", ""), by.line)), matrix(r.attributes.get("transform", ""), r.line))
                x1, y1, x2, y2 = *at(t, x, y), *at(t, x + w, y + h)
                if abs(t[1]) + abs(t[2]) < 1e-12 and min(x1, x2) <= 1e-9 and min(y1, y2) <= 1e-9 \
                        and max(x1, x2) >= self.box - 1e-9 and max(y1, y2) >= self.box - 1e-9:
                    return
        raise Refused("clip", node.line, style["clip-path"])

    def outline(self, node):
        """(steps, the attributes of a rect or circle that could stay one)."""
        a, line = node.attributes, node.line

        def n(key):
            return number(a.get(key, "0"), line, key)
        if node.name == "path":
            return path(a.get("d", ""), line), None
        if node.name == "line":
            return [("M", n("x1"), n("y1")), ("L", n("x2"), n("y2"))], None
        if node.name in ("polyline", "polygon"):
            steps = path("M" + a.get("points", "").strip(), line) if a.get("points", "").strip() else []
            return steps + ([("Z",)] if node.name == "polygon" and steps else []), None
        if node.name == "circle":
            r = n("r")
            return (ellipse(n("cx"), n("cy"), r, r), ("circle", n("cx"), n("cy"), r)) if r > 0 else ([], None)
        if node.name == "ellipse":
            pair = [None if a.get(k, "auto") == "auto" else n(k) for k in ("rx", "ry")]
            rx, ry = (pair[0] if pair[0] is not None else pair[1]), (pair[1] if pair[1] is not None else pair[0])
            return (ellipse(n("cx"), n("cy"), rx, ry), None) if rx and ry else ([], None)
        x, y, w, h = n("x"), n("y"), n("width"), n("height")
        if w <= 0 or h <= 0:
            return [], None
        pair = [None if a.get(k, "auto") == "auto" else n(k) for k in ("rx", "ry")]
        rx, ry = (pair[0] if pair[0] is not None else pair[1] or 0), (pair[1] if pair[1] is not None else pair[0] or 0)
        rx, ry = min(rx, w / 2), min(ry, h / 2)
        # `rx` alone says both here, each cut to half its own side.
        whole = max(rx, ry)
        stays = min(whole, w / 2) == rx and min(whole, h / 2) == ry
        return rounded(x, y, w, h, rx, ry), ("rect", x, y, w, h, whole) if stays else None

    def paint(self, node, style, key, steps, m, fade):
        """[(paint, opacity)], or nothing if this paints nothing."""
        opacity = between(part_of(style[key + "-opacity"], node.line, key + "-opacity")) * fade
        text = style[key].strip()
        got = re.fullmatch(r"url\([\"']?#([^\"')]+)[\"']?\)\s*(.*)", text)
        if got and got[1] in self.by_id:
            return [(self.gradient(self.by_id[got[1]], steps, m), opacity)] if opacity else []
        if got:
            text = got[2] or "none"
        c = colour(text, node.line, style["color"])
        if c is None or c[1] * opacity == 0:
            return []
        return [(self.tone(c[0]), c[1] * opacity)]

    def tone(self, c):
        return f"var(--tone-{self.tones[c]}, {c})" if c in self.tones else c

    def shape(self, node, m, above, fade):
        self.known(node, SHAPES[node.name] + " pathLength")
        style = self.style(node, above)
        self.clip(node, style, m)
        if node.inside:
            why = REFUSED.get(node.inside[0].name, "unknown")
            raise Refused(why, node.inside[0].line, node.inside[0].name)
        mine = between(part_of(style["opacity"], node.line, "opacity"))
        steps, simple = self.outline(node)
        if not steps:
            self.dropped.append(node.name)
            return
        wide = part_of(style["stroke-width"], node.line, "stroke-width")
        fills = self.paint(node, style, "fill", steps, m, fade * mine)
        lines = self.paint(node, style, "stroke", steps, m, fade * mine) if wide > 0 else []
        if mine < 1 and len(fills) + len(lines) > 1:
            raise Refused("group_opacity", node.line, node.name)
        if not fills and not lines:
            self.dropped.append(node.name)
            return
        paints = [("fill", fills[0][0] if fills else "none")]
        if fills and style["fill-rule"] != "nonzero":
            paints.append(("fill-rule", style["fill-rule"]))
        if fills and said(fills[0][1]) != "1":
            paints.append(("fill-opacity", said(fills[0][1])))
        if lines:
            scale = even(m)
            if scale is None:
                raise Refused("stroke_shape", node.line, node.name)
            if style["stroke-dasharray"] != "none":
                raise Refused("dashes", node.line, style["stroke-dasharray"])
            open_ends = any(s[0] != "Z" and (n + 1 == len(steps) or steps[n + 1][0] == "M") for n, s in enumerate(steps))
            corners = any(s[0] in "LQC" for s in steps)
            if corners and style["stroke-linejoin"] != "round" or open_ends and style["stroke-linecap"] != "round":
                raise Refused("caps", node.line, "an end or a corner that is not round")
            paints += [("stroke", lines[0][0]), ("stroke-width", said(wide * scale)), ("stroke-linecap", "round"),
                       ("stroke-linejoin", "round")]
            if said(lines[0][1]) != "1":
                paints.append(("stroke-opacity", said(lines[0][1])))
        # Upright and evenly enlarged, a rect or circle stays one.
        if simple and m[1] == m[2] == 0 and m[0] == m[3] > 0 or simple and simple[0] == "circle" and even(m) and m[1] == m[2] == 0:
            k = abs(m[0])
            if simple[0] == "circle":
                x, y = at(m, simple[1], simple[2])
                where = [("cx", said(x)), ("cy", said(y)), ("r", said(simple[3] * k))]
            else:
                x, y = at(m, simple[1], simple[2])
                where = [("x", said(x)), ("y", said(y)), ("width", said(simple[3] * k)), ("height", said(simple[4] * k))]
                where += [("rx", said(simple[5] * k))] if simple[5] else []
            self.shapes.append((simple[0], paints, where))
            return
        text = ""
        for s in steps:
            v = [c for x, y in zip(s[1::2], s[2::2]) for c in at(m, x, y)]
            text += s[0] + " ".join(map(said, v))
        self.shapes.append(("path", paints, [("d", text)]))

    def gradient(self, node, steps, m):
        """The id of a gradient written out for one shape."""
        if node.name not in ("linearGradient", "radialGradient"):
            raise Refused(REFUSED.get(node.name, "unknown"), node.line, node.name)
        chain, seen = [node], {id(node)}
        while (name := chain[-1].attributes.get("href", "").lstrip("#")):
            following = self.by_id.get(name)
            if following is None or id(following) in seen:
                raise Refused("unknown", node.line, f"href={name}")
            chain.append(following)
            seen.add(id(following))
        for n in chain:
            self.known(n, "href gradientUnits gradientTransform spreadMethod x1 y1 x2 y2 cx cy r fx fy fr")

        def get(key, default):
            alike = [n for n in chain if n.name == node.name or key in ("gradientUnits", "gradientTransform", "spreadMethod")]
            return next((n.attributes[key] for n in alike if key in n.attributes), default)
        stops = next(([s for s in n.inside if s.name == "stop"] for n in chain if any(s.name == "stop" for s in n.inside)), [])
        if get("spreadMethod", "pad") != "pad":
            raise Refused("gradient_shape", node.line, get("spreadMethod", ""))
        own = get("gradientUnits", "objectBoundingBox") == "objectBoundingBox"
        t = matrix(get("gradientTransform", ""), node.line)
        if own:
            x, y, w, h = extent(steps)
            if w == 0 or h == 0:
                raise Refused("gradient_shape", node.line, "a shape without width or height")
            t = times((w, 0, 0, h, x, y), t)
        t = times(m, t)

        def v(key, default):
            text = get(key, default)
            if "%" in text and not own:
                raise Refused("percent", node.line, key)
            return part_of(text, node.line, key)
        whole = "0", "100%"
        if not own and node.name[0] == "l" and get("x2", None) is None:
            raise Refused("percent", node.line, "x2")
        if node.name[0] == "l":
            x1, y1, x2, y2 = v("x1", "0"), v("y1", "0"), v("x2", whole[1]), v("y2", "0")
            p, q = at(t, x1, y1), at(t, x2, y2)
            # The lines of one colour lie across the vector; so must the new vector to where they go.
            side = at((*t[:4], 0, 0), -(y2 - y1), x2 - x1)
            far = hypot(*side)
            if far:
                n = (-side[1] / far, side[0] / far)
                k = (q[0] - p[0]) * n[0] + (q[1] - p[1]) * n[1]
                q = p[0] + n[0] * k, p[1] + n[1] * k
            where = [("x1", p[0]), ("y1", p[1]), ("x2", q[0]), ("y2", q[1])]
        else:
            if not own and get("r", None) is None:
                raise Refused("percent", node.line, "r")
            cx, cy, r = v("cx", "50%"), v("cy", "50%"), v("r", "50%")
            if get("fx", None) and v("fx", "0") != cx or get("fy", None) and v("fy", "0") != cy or get("fr", None) and v("fr", "0") != 0:
                raise Refused("gradient_shape", node.line, "a focus")
            k = even(t)
            if k is None:
                raise Refused("gradient_shape", node.line, "a circle that became an ellipse")
            x, y = at(t, cx, cy)
            where = [("cx", x), ("cy", y), ("r", r * k)]
        inside, last = [], 0.0
        for s in stops:
            self.known(s, "offset stop-color stop-opacity")
            style = dict(p.partition(":")[::2] for p in s.attributes.get("style", "").replace(" ", "").split(";") if p)
            c = colour(style.get("stop-color", s.attributes.get("stop-color", "black")), s.line, style.get("color", "black"))
            clear = between(part_of(style.get("stop-opacity", s.attributes.get("stop-opacity", "1")), s.line, "stop-opacity")) * c[1]
            # An offset that falls back counts as the one before it: 14.2.4.3.
            last = max(last, between(part_of(s.attributes.get("offset", "0"), s.line, "offset")))
            inside.append((said(last), self.tone(c[0]), said(clear)))
        if not inside:
            raise Refused("gradient_shape", node.line, "no stops")
        if len(inside) == 1:
            inside *= 2
        entry = (node.name, tuple((k, said(x)) for k, x in where), tuple(inside))
        if entry not in self.gradients:
            self.gradients.append(entry)
        return f"url(#g{self.gradients.index(entry) + 1})"

    def written(self):
        out = [f"<!-- {c} -->" for c in self.kept]
        out += [f'<svg xmlns="{SVG}" viewBox="0 0 {self.box} {self.box}">']
        if self.gradients:
            out.append("  <defs>")
            for i, (name, where, stops) in enumerate(self.gradients):
                words = " ".join(f'{k}="{v}"' for k, v in where)
                out.append(f'    <{name} id="g{i + 1}" gradientUnits="userSpaceOnUse" {words}>')
                for offset, c, clear in stops:
                    more = "" if clear == "1" else f' stop-opacity="{clear}"'
                    out.append(f'      <stop offset="{offset}" stop-color="{c}"{more}/>')
                out.append(f"    </{name}>")
            out.append("  </defs>")
        for name, paints, where in self.shapes:
            out.append(f"  <{name} " + " ".join(f'{k}="{v}"' for k, v in (*paints, *where)) + "/>")
        return "\n".join([*out, "</svg>", ""])


def flatten(text, tones=None):
    f = Flattener(tones or {})
    f.root(parse(text, f.dropped, f.kept))
    if not f.shapes:
        raise Refused("unknown", 1, "nothing is drawn")
    return f.written(), sorted(set(f.dropped))
