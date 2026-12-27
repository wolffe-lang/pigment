"""Icon files that must be refused: each is a good file with one thing changed, and what the refusal must say.

`^` in the new text marks the byte that the refusal names; it is taken out of the file."""

OPEN = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">'
LINEAR = '<linearGradient id="a" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="24" y2="0">'
STOPS = '<stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000"/>'
DEFS = f"<defs>{LINEAR}{STOPS}</linearGradient></defs>"
PATH = '<path d="M1 1L9 9" fill="#123"/>'
RECT = '<rect x="1" y="1" width="9" height="9" rx="2" fill="#123"/>'
CIRCLE = '<circle cx="5" cy="5" r="4" fill="none" stroke="#123" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"/>'
GOOD = f"<!-- a -->\n{OPEN}\n{DEFS}\n{PATH}\n{RECT}\n{CIRCLE}\n</svg>\n"

# Two stops at one place, and pixels whose middle lies just there: the later one holds. And a stop that is partly clear.
STEP = (OPEN.replace("24 24", "64 64") + '<defs><linearGradient id="a" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="64" y2="0">'
        '<stop offset="0" stop-color="#f00"/><stop offset=".5" stop-color="#0f0"/><stop offset=".5" stop-color="#00f"/>'
        '<stop offset="1" stop-color="#fff" stop-opacity=".4"/></linearGradient></defs><rect x="0" y="0" width="64" height="64" fill="url(#a)"/></svg>\n')


def path(d):
    return [('d="M1 1L9 9"', f'd="{d}"')]


# name of the fault, word it gives (or None if only the name and byte matter), changes
CASES = [
    ("not_formed", None, [("</svg>", "^</svh>")]), ("not_formed", None, [("</svg>\n", "^")]),
    ("not_formed", None, [("</svg>\n", "</svg>\n^<svg/>")]), ("not_formed", None, [("<!-- a -->", "<!-- a --^ -->")]),
    ("not_formed", None, [(' y="1"', '^y="1"')]), ("not_formed", None, [('x="1" y', 'x=^1 y')]),
    ("not_formed", "x", [('x="1" y', 'x="1" ^x="1" y')]), ("not_formed", None, [('fill="#123"/>\n<rect', 'fill="#123"/^ >\n<rect')]),
    ("not_formed", None, [('x="1" y', 'x="1^<" y')]), ("not_formed", None, [("<rect ", "<^ rect ")]),
    ("missing", "svg", [(GOOD, "^")]), ("missing", "svg", [(GOOD, "<!-- a -->^")]),
    ("not_text", None, [("<svg", "^\xef\xbb\xbf<svg")]), ("not_text", None, [("<svg", "^\0<svg")]),
    ("not_text", None, [("M1 1L", "M1 ^\x7fL")]), ("not_text", None, [("M1 1L", "M1 ^\xc3\xa9L")]),
    ("not_text", None, [("<!-- a", "<!-- ^\xff")]), ("not_text", None, [("<!-- a", "<!-- ^\xed\xa0\x80")]),
    ("not_text", None, [("<!-- a", "<!-- ^\xc0\xaf")]), ("not_text", None, [("<!-- a", "<!-- ^\x01")]),
    ("not_allowed", "DOCTYPE", [("<svg", "^<!DOCTYPE svg><svg")]),
    ("not_allowed", "DOCTYPE", [("<svg", '^<!DOCTYPE s [<!ENTITY a "b">]><svg')]),
    ("not_allowed", "CDATA", [("<path", "^<![CDATA[x]]><path")]), ("not_allowed", "instruction", [("<svg", "^<?a?><svg")]),
    ("not_allowed", "instruction", [("<!-- a -->", '^<?xml version="1.1" encoding="UTF-8"?>')]),
    ("not_allowed", "instruction", [("<!-- a -->", ' ^<?xml version="1.0" encoding="UTF-8"?>')]),
    ("not_allowed", "text", [("<path", "^a<path")]), ("not_allowed", "text", [("</svg>\n", "</svg>\n^a")]),
    ("not_allowed", "entity", [("<path", "^&lt;<path")]), ("not_allowed", "entity", [("#123", "^&#35;123")]),
    ("not_allowed", "colon", [("<path", "<^a:path")]), ("not_allowed", "colon", [('fill="#123"', '^xlink:href="b"')]),
    *[("element", e, [("<rect", f"^<{e}/><rect")]) for e in
      "g use text image script style filter mask clipPath pattern marker title desc metadata symbol a ellipse line polyline polygon "
      "foreignObject animate set switch view stop linearGradient defs svg Path".split()],
    ("element", "path", [("<svg", "^<path><svg")]), ("element", "path", [(LINEAR, "^" + PATH + LINEAR)]),
    ("element", "rect", [('fill="#123"/>\n<rect', 'fill="#123">^<rect/></path>\n<rect')]), ("element", "defs", [(PATH, PATH + "^<defs/>")]),
    *[("attribute", a, [("<rect ", f'<rect ^{a}="1" ')]) for a in
      "id class style transform opacity ry onclick onload href clip-path mask filter stroke-dasharray stroke-miterlimit X display".split()],
    *[("attribute", a, [("<svg ", f'<svg ^{a}="24" ')]) for a in ("width", "height", "version", "x")],
    ("attribute", "spreadMethod", [(' x1="0"', ' ^spreadMethod="pad" x1="0"')]),
    ("attribute", "gradientTransform", [(' x1="0"', ' ^gradientTransform="" x1="0"')]),
    ("attribute", "gradientUnits", [("userSpaceOnUse", "^objectBoundingBox")]), ("attribute", "xmlns", [("http://", "^https://")]),
    ("attribute", "fill-rule", [("<rect ", '<rect fill-rule="^inherit" ')]), ("attribute", "cx", [("<rect ", '<rect ^cx="1" ')]),
    *[("missing", a, [("<rect ", "^<rect "), (f' {a}="{v}"', "")]) for a, v in
      (("x", 1), ("width", 9), ("height", 9))],
    ("missing", "fill", [("<path", "^<path"), (' fill="#123"/>\n<rect', "/>\n<rect")]), ("missing", "d", [("<path", "^<path"), (' d="M1 1L9 9"', "")]),
    ("missing", "xmlns", [("<svg", "^<svg"), (' xmlns="http://www.w3.org/2000/svg"', "")]),
    ("missing", "viewBox", [("<svg", "^<svg"), (' viewBox="0 0 24 24"', "")]),
    *[("missing", a, [("<circle", "^<circle"), (f' {a}="{v}"', "")]) for a, v in
      (("stroke-width", 1), ("stroke-linecap", "round"), ("stroke-linejoin", "round"), ("r", 4))],
    ("missing", "gradientUnits", [("<linear", "^<linear"), (' gradientUnits="userSpaceOnUse"', "")]),
    ("missing", "stop", [("<linear", "^<linear"), (STOPS, "")]), ("missing", "stop-color", [('<stop offset="0" stop-color="#fff"', '^<stop offset="0"')]),
    ("missing", "stop", [("<linear", "^<linear"), ('<stop offset="0" stop-color="#fff"/>', "")]),
    ("missing", "shape", [("<svg", "^<svg"), (PATH, ""), (RECT, ""), (CIRCLE, "")]),
    ("missing", "paint", [("<path", "^<path"), ('fill="#123"/>\n<rect', 'fill="none"/>\n<rect')]),
    *[("number", None, [('rx="2"', f'rx="^{v}"')]) for v in ("", " 2", "2 ", "2.", ".", "+", "-", "--2", "1e3", "1E-3", "2,", "1.2345678",
                                                             "2..5", "2 3", "nan")],
    *[("unit", None, [('rx="2"', f'rx="^{v}"')]) for v in ("0x2", "2px", "2%", "2em", "2mm")],
    *[("range", None, [('rx="2"', f'rx="^{v}"')]) for v in ("-1", "768.000001", "9223372036854775808", "1" + "0" * 400)],
    ("range", "width", [('width="9"', 'width="^0"')]), ("range", "width", [('width="9"', 'width="^-9"')]),
    ("range", "x", [('x="1" y="1" w', 'x="^-768.5" y="1" w')]), ("range", "r", [('r="4"', 'r="^0.0"')]),
    ("range", "stroke-width", [('stroke-width="1"', 'stroke-width="^0"')]), ("range", "offset", [('offset="1"', 'offset="^1.1"')]),
    ("range", "fill-opacity", [("<rect ", '<rect fill-opacity="^-.1" ')]),
    ("range", "offset", [('<stop offset="0"', '<stop offset="1"'), ('<stop offset="1" stop-color="#000"', '^<stop offset="0.5" stop-color="#000"')]),
    *[("range", "viewBox", [('viewBox="0 0 24 24"', f'viewBox="^{v}"')]) for v in ("0 0 24 25", "0 0 0 0", "0 0 4097 4097", "0 0 024 024")],
    *[("number", "viewBox", [('viewBox="0 0 24 24"', f'viewBox="^{v}"')]) for v in ("1 0 24 24", "0 0 24", "0,0,24,24", "0 0 24.5 24.5", "")],
    *[("colour", None, [("<rect ", '<rect stroke="none" '), ('rx="2" fill="#123"', f'rx="2" fill="^{v}"')]) for v in
      ("red", "rgb(1,2,3)", "#12", "#1234", "#12345678", "#12345g", "currentColor", "inherit", "", " #123", "NONE", "var(--tone-3, #123)",
       "var(--tone-1)", "var(--tone-1 #123)", "var(--tone-1, red)", "var(--tone-1, #1234)", "var( --tone-1, #123)", "url(#a) #123", "url(a)", "url(b.svg#a)")],
    ("colour", None, [('stop-color="#fff"', 'stop-color="^none"')]), ("colour", None, [('stop-color="#fff"', 'stop-color="^url(#a)"')]),
    ("reference", "b", [('rx="2" fill="#123"', 'rx="2" fill="^url(#b)"')]), ("reference", "a", [("</defs>", LINEAR.replace('"a"', '"^a"') + STOPS + "</linearGradient></defs>")]),
    *[("reference", None, [('id="a"', f'id="^{v}"')]) for v in ("", "1a", "a b", "a.b", "-a")],
    *[("path", None, path(d)) for d in ("^", " ^", "^L1 1", "^1 1", "M1 1^", "M1 1 ^M2 2L3 3", "M1^", "M1 1L^", "M1 1L2^", "M1 1L2 2,^", "M1 1L2 2 3^", "M1 1,^L2 2",
                                        "M1 1L2 2^X", "M1 1L2 2z^,", "M1 1L2 2z^1 1", "M1 1L2 2z M3 3^", "M1 1C1 2 3 4 5^", "M,^1 1L2 2".replace(",^", "^,"),
                                        "M1 1H^", "M1 1L2,,3".replace(",,", ",^,"), "M1 1L2 2^#")],
    *[("arc", None, path(d)) for d in ("M1 1^A1 1 0 0 1 2 2", "M1 1L2 2^a1 1 0 0 1 2 2")],
    *[("number", None, path(d)) for d in ("M1 1L^2.1234567 2", "M1 1L^2. 3", "M1 1L^2e1 3")],
    *[("range", None, path(d)) for d in ("M1 1L^769 1", "M1 1l^768 0", "M1 1L^0 0 768 0t".replace("^0 0 768 0t", "0 0 768 0t^1 1"), "M700 0Q0 0 700 700^T1 1".replace("^T1 1", "T^1 1"))],
    *[("stroke", a, [("<rect ", f'<rect {a}="{v}" ').__class__(("<rect ", f'^<rect {a}="{v}" '))]) for a, v in
      (("stroke-width", 1), ("stroke-linecap", "round"), ("stroke-linejoin", "round"), ("stroke-opacity", 1))],
    ("stroke", "stroke-linecap", [('stroke-linecap="round"', 'stroke-linecap="^butt"')]),
    ("stroke", "stroke-linejoin", [('stroke-linejoin="round"', 'stroke-linejoin="^miter"')]),
]


def files():
    """(fault, byte, word or None, the file) for each case."""
    for why, word, changes in CASES:
        text = GOOD
        for old, new in changes:
            assert old in text, (why, old)
            text = text.replace(old, new, 1)
        assert text.count("^") == 1, (why, changes, text.count("^"))
        data = text.encode("latin-1")
        yield why, data.index(b"^"), word, data.replace(b"^", b"")


def made(draw):
    """A file that must be taken, with every spelling the form allows, from a random.Random."""
    pick, flip = draw.choice, lambda: draw.random() < .5
    box = pick([1, 16, 24, 64, 100, 4096])

    def sp():
        return pick(["", " ", "\n", " \t ", "\r\n"])

    def number(low, high):
        s = f"{draw.uniform(low, high):.{draw.randrange(7)}f}"
        if s.startswith("0.") and flip():
            s = s[1:]
        return s if s[0] in "-." else pick(["", "+", "0", "+00"]) + s

    def place():
        return number(-box, 2 * box)

    def length():
        return f"{draw.uniform(.001, 2) * box:.6f}"

    def tags(name, attributes, inside=None):
        draw.shuffle(attributes)
        text = "<" + name
        for k, v in attributes:
            q = pick("\"'")
            text += (sp() or " ") + k + sp() + "=" + sp() + q + v + q
        text += sp()
        if inside is None:
            return text + pick(["/>", f">{sp()}</{name}{sp()}>", f"><!-- \u00e9\u4e2d - x --></{name}>"])
        return text + ">" + inside + f"</{name}{sp()}>"

    def plain():
        return pick([f"#{draw.randrange(16 ** 6):06x}", f"#{draw.randrange(16 ** 3):03X}",
                     f"var(--tone-{pick('12')},{pick(['', ' ', '   '])}#{draw.randrange(16 ** 6):06X})"])

    def share():
        return pick(["0", "1", ".5", "0.25", f"{draw.random():.6f}"])

    ids = [f"{pick('abXY')}{i}{pick(['', '-', '_z'])}" for i in range(draw.randrange(4))]

    def gradient(name):
        stops = "".join(sp() + tags("stop", [("offset", f"{o:.4f}"), ("stop-color", plain())]
                                    + ([("stop-opacity", share())] if flip() else []))
                        for o in sorted(draw.random() for _ in range(draw.randrange(2, 5))))
        both = [("id", name), ("gradientUnits", "userSpaceOnUse")]
        if flip():
            return tags("linearGradient", both + [(k, place()) for k in ("x1", "y1", "x2", "y2")], stops)
        return tags("radialGradient", both + [("cx", place()), ("cy", place()), ("r", length())], stops)

    def paint():
        return pick(["none", plain(), *[f"url(#{i})" for i in ids]])

    def steps():
        text, count = "", {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "Z": 0}
        for _ in range(draw.randrange(1, 4)):
            for letter in ["M"] + [pick("LHVCSQT")] + [pick("LHVCSQTZ") for _ in range(draw.randrange(5))]:
                text += sp() + (letter.lower() if flip() else letter) + sp()
                for k in range(count[letter] * draw.randrange(1, 3)):
                    n = f"{draw.uniform(-box, box) / 4:.{draw.randrange(5)}f}"
                    # A comma, white space, or nothing where the sign shows that a number starts.
                    text += n if k == 0 or n[0] == "-" and flip() else pick([" ", ",", " , ", ", "]) + n
        return text + sp()

    def shape():
        name = pick(["path", "rect", "circle"])
        where = {"path": lambda: [("d", steps())], "circle": lambda: [("cx", place()), ("cy", place()), ("r", length())],
                 "rect": lambda: [("x", place()), ("y", place()), ("width", length()), ("height", length())]
                 + ([("rx", pick(["0", length()]))] if flip() else [])}[name]()
        fill, stroke = paint(), paint()
        if fill == stroke == "none":
            fill = plain()
        where.append(("fill", fill))
        if stroke != "none":
            where += [("stroke", stroke), ("stroke-width", length()), ("stroke-linecap", "round"), ("stroke-linejoin", "round")]
            where += [("stroke-opacity", share())] if flip() else []
        elif flip():
            where.append(("stroke", "none"))
        where += [("fill-rule", pick(["nonzero", "evenodd"]))] if flip() else []
        where += [("fill-opacity", share())] if flip() else []
        return tags(name, where)

    inside = sp()
    if ids or flip():
        inside += tags("defs", [], "".join(sp() + gradient(i) for i in ids) or None)
    inside += "".join(sp() + shape() for _ in range(draw.randrange(1, 4)))
    first = pick(["", '<?xml version="1.0" encoding="UTF-8"?>', "<?xml version='1.0' encoding=\"UTF-8\"?>"])
    root = [("xmlns", "http://www.w3.org/2000/svg"), ("viewBox", f"0 0 {box} {box}")]
    return (first + sp() + "<!--a-->" + tags("svg", root, inside + sp()) + sp()).encode()


def changed(draw, data):
    """A file with a few bytes changed, removed, doubled or moved."""
    data = bytearray(data)
    for _ in range(draw.randrange(1, 4)):
        i, j = draw.randrange(len(data)), draw.randrange(len(data))
        part = data[j:j + draw.randrange(12)]
        one = bytes([draw.randrange(256) if draw.random() < .2 else draw.choice(b"<>\"'=/ .-,0z&#")])
        data[i:i + draw.choice((0, 1, 1, len(part)))] = draw.choice((one, b"", bytes(part)))
    return bytes(data)
