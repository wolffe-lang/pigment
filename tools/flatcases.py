"""Files as drawing tools write them: with the same drawing by hand in the exact form, or with the name of the refusal."""

HEAD = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"'
ROUND = 'stroke-linecap="round" stroke-linejoin="round"'
OPEN = HEAD + ">"
K = 0.5522847498
q = f"{16 - 16 * K:.6f}", f"{16 + 16 * K:.6f}"


def linear(stops='<stop offset="0" stop-color="#f00"/><stop offset="1" stop-color="#00f"/>', **a):
    words = " ".join(f'{k}="{v}"' for k, v in a.items())
    return f'<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" {words}>{stops}</linearGradient></defs>'


# (what it shows, as a tool writes it, by hand)
PAIRS = [
    ("arc", f'{OPEN}<path d="M32 8A24 24 0 0 1 56 32a24 24 0 1 1-24-24z"/></svg>',
     f'{OPEN}<circle cx="32" cy="32" r="24" fill="#000"/></svg>'),
    ("arc the other way", f'{OPEN}<path d="M8 32A24 24 0 0 0 56 32z"/></svg>',
     f'{OPEN}<path d="M8 32C8 {32 + 24 * K:.6f} {32 - 24 * K:.6f} 56 32 56 {32 + 24 * K:.6f} 56 56 {32 + 24 * K:.6f} 56 32Z" fill="#000"/></svg>'),
    ("the large arc", f'{OPEN}<path d="M32 8A24 24 0 1 0 56 32L32 32z"/></svg>',
     f'{OPEN}<path d="M32 8C{32 - 24 * K:.6f} 8 8 {32 - 24 * K:.6f} 8 32C8 {32 + 24 * K:.6f} {32 - 24 * K:.6f} 56 32 56'
     f'C{32 + 24 * K:.6f} 56 56 {32 + 24 * K:.6f} 56 32L32 32Z" fill="#000"/></svg>'),
    ("radii too small", f'{OPEN}<path d="M8 32A1 1 0 0 1 56 32z"/></svg>',
     f'{OPEN}<path d="M8 32C8 {32 - 24 * K:.6f} {32 - 24 * K:.6f} 8 32 8C{32 + 24 * K:.6f} 8 56 {32 - 24 * K:.6f} 56 32Z" fill="#000"/></svg>'),
    ("groups and transforms", f'{OPEN}<g transform="translate(8 4)" fill="#c40"><g transform="scale(2)rotate(90 8 8)">'
     '<path d="M0 0h16v8H0z"/></g></g></svg>', f'{OPEN}<path d="M40 4V36H24V4Z" fill="#c40"/></svg>'),
    ("matrix and skew", f'{OPEN}<rect transform="matrix(1 0 0 2 4 8) skewX(45)" x="8" y="0" width="16" height="16" fill="#06a"/></svg>',
     f'{OPEN}<path d="M12 8H28L44 40H28Z" fill="#06a"/></svg>'),
    ("a stroke made larger", f'{OPEN}<g fill="none" stroke="#123" stroke-width="2" {ROUND} transform="scale(4)"><path d="M2 2l12 12"/></g></svg>',
     f'{OPEN}<path d="M8 8L56 56" fill="none" stroke="#123" stroke-width="8" {ROUND}/></svg>'),
    ("ellipse", f'{OPEN}<ellipse cx="32" cy="16" rx="24" ry="16" fill="#0a0"/></svg>',
     f'{OPEN}<path d="M56 16C56 {16 + 16 * K:.6f} {32 + 24 * K:.6f} 32 32 32C{32 - 24 * K:.6f} 32 8 {16 + 16 * K:.6f} 8 16'
     f'C8 {16 - 16 * K:.6f} {32 - 24 * K:.6f} 0 32 0C{32 + 24 * K:.6f} 0 56 {16 - 16 * K:.6f} 56 16Z" fill="#0a0"/></svg>'),
    ("line, polyline, polygon", f'{OPEN}<g stroke="#a0a" stroke-width="3" {ROUND} fill="none"><line x1="4" y1="8" x2="60" y2="8"/>'
     '<polyline points="4,20 32,30 60,20"/><polygon points="8 40 56 40 32 60"/></g></svg>',
     f'{OPEN}<path d="M4 8H60" fill="none" stroke="#a0a" stroke-width="3" {ROUND}/>'
     f'<path d="M4 20L32 30L60 20" fill="none" stroke="#a0a" stroke-width="3" {ROUND}/>'
     f'<path d="M8 40H56L32 60Z" fill="none" stroke="#a0a" stroke-width="3" {ROUND}/></svg>'),
    ("rect with two radii", f'{OPEN}<rect x="8" y="8" width="48" height="40" rx="16" ry="8" fill="#555"/></svg>',
     f'{OPEN}<path d="M24 8H40C{40 + 16 * K:.6f} 8 56 {16 - 8 * K:.6f} 56 16V40C56 {40 + 8 * K:.6f} {40 + 16 * K:.6f} 48 40 48H24'
     f'C{24 - 16 * K:.6f} 48 8 {40 + 8 * K:.6f} 8 40V16C8 {16 - 8 * K:.6f} {24 - 16 * K:.6f} 8 24 8Z" fill="#555"/></svg>'),
    ("units", '<svg xmlns="http://www.w3.org/2000/svg" width="48pt" height="48pt"><rect x="0.25in" y="6pt" width="1pc" height="20px" fill="#000"/></svg>',
     f'{OPEN}<rect x="24" y="8" width="16" height="20" fill="#000"/></svg>'),
    ("a box with a corner", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-16 100 64 64"><rect x="0" y="108" width="20" height="30"/></svg>',
     f'{OPEN}<rect x="16" y="8" width="20" height="30" fill="#000"/></svg>'),
    ("style", f'{OPEN}<path style="fill:red;stroke:none;fill-rule:evenodd;-tool-thing:1" fill="blue" d="M8 8h40v40H8zM16 16h16v16H16z"/></svg>',
     f'{OPEN}<path d="M8 8H48V48H8ZM16 16H32V32H16Z" fill="#ff0000" fill-rule="evenodd"/></svg>'),
    ("colours", f'{OPEN}<rect width="20" height="20" fill="rgb(10, 20, 30)"/><rect x="24" width="20" height="20" fill="#ff000080"/>'
     '<rect y="24" width="20" height="20" fill="RebeccaPurple"/></svg>',
     f'{OPEN}<rect x="0" y="0" width="20" height="20" fill="#0a141e"/><rect x="24" y="0" width="20" height="20" fill="#f00" fill-opacity="0.501961"/>'
     '<rect x="0" y="24" width="20" height="20" fill="#663399"/></svg>'),
    ("what is inherited", f'{OPEN}<g fill="#0a0" stroke="#000" stroke-width="4" {ROUND}><rect x="8" y="8" width="16" height="16"/>'
     '<circle cx="44" cy="44" r="10" fill="none"/></g></svg>',
     f'{OPEN}<rect x="8" y="8" width="16" height="16" fill="#0a0" stroke="#000" stroke-width="4" {ROUND}/>'
     f'<circle cx="44" cy="44" r="10" fill="none" stroke="#000" stroke-width="4" {ROUND}/></svg>'),
    ("a gradient in the shape's box", f'{OPEN}<defs><linearGradient id="g"><stop offset="0" stop-color="red"/><stop offset="100%" stop-color="blue"/></linearGradient></defs>'
     '<rect x="8" y="8" width="32" height="48" fill="url(#g)"/></svg>',
     f'{OPEN}{linear(x1=8, y1=8, x2=40, y2=8)}<rect x="8" y="8" width="32" height="48" fill="url(#g)"/></svg>'),
    ("a slanted one there", f'{OPEN}<defs><linearGradient id="g" x2="1" y2="1"><stop offset="0" stop-color="red"/><stop offset="1" stop-color="blue"/></linearGradient></defs>'
     '<rect x="0" y="0" width="64" height="32" fill="url(#g)"/></svg>',
     # Across the vector 64, 32 lies 1, -1 of the box, or 64, -32: the new vector is square to that.
     f'{OPEN}{linear(x1=0, y1=0, x2=25.6, y2=51.2)}<rect x="0" y="0" width="64" height="32" fill="url(#g)"/></svg>'),
    ("a gradient from another", f'{OPEN}<defs><linearGradient id="a"><stop offset="0" stop-color="red"/><stop offset="1" stop-color="blue"/></linearGradient>'
     '<linearGradient id="b" xlink:href="#a" xmlns:xlink="http://www.w3.org/1999/xlink" gradientUnits="userSpaceOnUse" gradientTransform="rotate(90)" x1="0" y1="0" x2="64" y2="0"/></defs>'
     '<rect x="8" y="8" width="48" height="48" fill="url(#b)"/></svg>',
     f'{OPEN}{linear(x1=0, y1=0, x2=0, y2=64)}<rect x="8" y="8" width="48" height="48" fill="url(#g)"/></svg>'),
    ("a round one", f'{OPEN}<defs><radialGradient id="g"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#000" stop-opacity=".5"/></radialGradient></defs>'
     '<circle cx="32" cy="32" r="24" fill="url(#g)"/></svg>',
     f'{OPEN}<defs><radialGradient id="g" gradientUnits="userSpaceOnUse" cx="32" cy="32" r="24"><stop offset="0" stop-color="#fff"/>'
     '<stop offset="1" stop-color="#000" stop-opacity=".5"/></radialGradient></defs><circle cx="32" cy="32" r="24" fill="url(#g)"/></svg>'),
    ("opacity on one", f'{OPEN}<g opacity=".5"><rect x="8" y="8" width="40" height="40" fill="#c00" fill-opacity=".5"/></g></svg>',
     f'{OPEN}<rect x="8" y="8" width="40" height="40" fill="#c00" fill-opacity=".25"/></svg>'),
    ("a clip that cuts nothing", f'{OPEN}<defs><clipPath id="c"><rect width="64" height="64"/></clipPath></defs><g clip-path="url(#c)"><rect x="8" y="8" width="9" height="9"/></g></svg>',
     f'{OPEN}<rect x="8" y="8" width="9" height="9" fill="#000"/></svg>'),
    ("what a tool adds", '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">\n'
     f'{HEAD} xmlns:tool="http://example.org/tool" tool:version="1" id="layer"><title>x</title><metadata><tool:a>text</tool:a></metadata>'
     '<defs id="d"/><g id="x" tool:label="Layer 1"><rect x="8" y="8" width="9" height="9"/><path d=""/><tool:grid/></g></svg>',
     f'{OPEN}<rect x="8" y="8" width="9" height="9" fill="#000"/></svg>'),
]

BOX = '<rect x="8" y="8" width="16" height="16"/>'
LINE = '<path d="M8 8h40" stroke="#000" stroke-linecap="round" stroke-linejoin="round" fill="none" '
# (the name of the refusal, what stands inside)
REFUSALS = [
    ("text", "<text>a</text>"), ("text", "<g>a</g>"), ("filter", '<g filter="url(#a)"/>'), ("filter", '<filter id="a"/>'),
    ("mask", '<g mask="url(#a)"/>'), ("image", '<image href="a.png"/>'), ("script", "<script/>"), ("script", '<rect onclick="a()"/>'),
    ("style_sheet", "<style>rect{}</style>"), ("style_sheet", '<defs><style/></defs>'), ("style_sheet", '<g class="a"/>'),
    ("use", '<use href="#a"/>'), ("use", "<symbol/>"), ("pattern", '<pattern id="a"/>'),
    ("pattern", f'<defs><pattern id="a"/></defs>{BOX}'), ("marker", '<path marker-end="url(#a)" d="M1 1h1"/>'), ("marker", "<marker/>"),
    ("animation", f"<rect width=\"9\" height=\"9\"><animate/></rect>"), ("dashes", LINE + 'stroke-dasharray="2 1"/>'),
    ("clip", f'<clipPath id="a"><circle r="9"/></clipPath><g clip-path="url(#a)">{BOX}</g>'),
    ("clip", f'<clipPath id="a"><rect width="60" height="64"/></clipPath><g clip-path="url(#a)">{BOX}</g>'),
    ("group_opacity", f'<g opacity=".5">{BOX}{BOX}</g>'), ("group_opacity", '<circle r="9" opacity=".5" stroke="#000" stroke-linejoin="round"/>'),
    ("blend", '<g style="mix-blend-mode:multiply"/>'), ("percent", '<rect width="50%" height="9"/>'),
    ("hidden", '<g display="none"/>'), ("hidden", '<g visibility="hidden"/>'), ("stroke_shape", LINE + 'transform="scale(1 2)"/>'),
    ("gradient_shape", '<radialGradient id="a"><stop/><stop offset="1"/></radialGradient><rect width="20" height="10" fill="url(#a)"/>'),
    ("gradient_shape", '<radialGradient id="a" fx=".2"><stop/><stop offset="1"/></radialGradient><rect width="20" height="20" fill="url(#a)"/>'),
    ("gradient_shape", '<linearGradient id="a" spreadMethod="reflect"><stop/><stop offset="1"/></linearGradient><rect width="20" height="20" fill="url(#a)"/>'),
    ("caps", '<path d="M8 8h40" stroke="#000"/>'), ("caps", '<path d="M8 8h40v9z" stroke="#000" stroke-linecap="round"/>'),
    ("unknown", "<sketch/>"), ("unknown", '<rect wide="4"/>'), ("unknown", '<g style="zoom:2"/>'), ("unknown", '<rect width="4em" height="1"/>'),
    ("unknown", '<rect width="4" height="4" fill="hsl(1 2% 3%)"/>'), ("unknown", "<svg/>"), ("not_formed", "<g>"), ("not_formed", '<path d="M1 1 1"/>'),
    ("not_formed", '<path d="L1 1"/>'), ("not_formed", '<g transform="scale(1 2 3)"/>'),
]
OTHERS = [("box", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 20"/>'), ("box", '<svg xmlns="http://www.w3.org/2000/svg"/>'),
          ("box", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24.5 24.5"/>'),
          ("not_formed", '<!DOCTYPE svg [<!ENTITY a "b">]><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9"/>'), ("not_formed", ""),
          ("unknown", '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 9 9"/>')]
