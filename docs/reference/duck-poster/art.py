"""Original side-view drawings of the Walden ducks. Each bird faces right and floats on y = 0."""

from math import cos, pi, sin
from random import Random

INK = "#122f37"
SEA = "#00786f"
RUST = "#bd4024"
AMBER = "#a85f00"
PAPER = "#fffaf0"
WATER = "#cfe3df"
DEEP = "#8fb9b6"

# Drawn length in local units, bill tip to tail tip, for scaling a bird to its real length.
SPAN = 236

BODY = (
    "M-108 -30C-92 -40 -70 -48 -40 -52C-10 -58 20 -56 40 -48C58 -40 74 -26 76 -8"
    "C77 4 66 14 44 18C0 26 -52 22 -84 4C-94 -4 -102 -16 -108 -30Z"
)
WING = (
    "M-74 -44C-40 -57 10 -57 38 -44C32 -27 0 -19 -40 -21C-62 -23 -82 -29 -100 -34"
    "C-90 -40 -82 -42 -74 -44Z"
)
BREAST = "M40 -48C58 -40 74 -26 76 -8C77 4 66 14 44 18C36 4 32 -22 40 -48Z"
NECK = "M24 -52C42 -54 51 -66 54 -89L89 -83C85 -70 85 -50 76 -26C60 -30 42 -41 24 -52Z"
HEAD = (
    "M52 -92C52 -108 66 -114 79 -112C89 -110 95 -103 95 -96C96 -88 90 -80 80 -78"
    "C66 -76 52 -80 52 -92Z"
)
BILL = "M92 -101C104 -99 118 -95 128 -93C132 -92 132 -86 128 -85C116 -83 102 -83 92 -85Z"
TAIL = "M-86 -34L-124 -42L-114 -28L-98 -16Z"
# Textures only: the hull above the wing's top edge, which a side view shows as a sliver of pale flank
# and a camera above the bird sees as its whole back. It clips the hull, so it runs past its outline.
BACK = "M-108 -30L-100 -34C-90 -40 -82 -42 -74 -44C-40 -57 10 -57 38 -44L44 -44L44 -70L-116 -70L-116 -30Z"

# The duckling, in the same local units. Its bill tip to tail tip is DUCKLING_BILL to DUCKLING_TAIL.
DUCKLING_BODY = "M-30 -6C-34 -14 -30 -22 -20 -24C-6 -28 10 -26 18 -18C24 -10 22 4 10 8C-4 12 -22 8 -30 -6Z"
DUCKLING_BACK = "M-30 -8C-34 -14 -30 -22 -20 -24C-6 -28 8 -26 16 -19C4 -16 -14 -14 -30 -8Z"
DUCKLING_TAIL = "M-33 -12l-6 -5 2 7Z"
DUCKLING_HEAD = "M8 -20C10 -30 16 -36 24 -36C33 -36 38 -30 37 -23C36 -16 28 -12 20 -13C14 -14 9 -16 8 -20Z"
DUCKLING_CAP = "M12 -29C15 -36 22 -39 29 -36C24 -36 17 -33 12 -29Z"
DUCKLING_CROWN = "M6 -25C14 -34 28 -36 40 -29L40 -46L6 -46Z"  # textures only, inside the head: the cap from above
DUCKLING_BILL = "M36 -28C40 -27.5 44 -26 45.5 -25C46.5 -24 46 -22.6 44.5 -22.4C41 -22 38 -22 36 -22.5Z"

# The wing patch as a folded wing shows it: a curved sliver lying along the flank, its fore and aft ends raked.
SPECULUM = ("M-58 -27.6C-47 -30.4 -35 -29.2 -24 -25.4C-24.4 -22.6 -25.8 -19.8 -27.6 -17.6"
            "C-38 -20.6 -50 -21.6 -60.4 -21C-60.4 -23.4 -59.6 -25.6 -58 -27.6Z")

# base, shade, feather edge, wing, head, head mark, bill, eye, leg
PAL = {
    "black": ("#4a372b", "#2a1e18", "#8a6c4c", "#3a2a22", "#b9a88c", "#4e3a2c", "#b3a437", "#1a1208", "#c8502a"),
    "wood_m": ("#d6b468", "#a8843e", "#f0dca0", "#1e2c3c", "#1f5a48", "#4b2a5e", "#c8322a", "#c8201a", "#c9a23a"),
    "wood_f": ("#8c7964", "#5e4f40", "#c9b596", "#5b5148", "#8a8078", "#5d544c", "#4a4a48", "#1a1208", "#9a8a4a"),
    "merg": ("#f6f2e6", "#c9c8bd", "#ffffff", "#1c2326", "#17382e", "#0e241d", "#d2402a", "#2a1408", "#d2402a"),
    "mallard": ("#cdc8bb", "#9c988c", "#ece8dc", "#8b7f70", "#1f6a45", "#123f2a", "#d9b82e", "#1a1208", "#e07a1e"),
    "duckling": ("#e6c860", "#b9973a", "#f6e59a", "#4b3a26", "#e6c860", "#4b3a26", "#5a4a3a", "#1a1208", "#8a6a3a"),
}


def path(d, fill="none", stroke="none", width=1, extra=""):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{width}" {extra}/>'


def dot(x, y, r, fill, edge="none", w=1):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{edge}" stroke-width="{w}"/>'


def group(s, x=0, y=0, scale=1, angle=0, flip=1, extra=""):
    return f'<g transform="translate({x} {y}) rotate({angle}) scale({scale * flip} {scale})" {extra}>{s}</g>'


def defs():
    s = "<defs>"
    for k, (base, shade, edge, *_rest) in PAL.items():
        s += (
            f'<linearGradient id="b-{k}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop stop-color="{edge}"/><stop offset=".28" stop-color="{base}"/>'
            f'<stop offset="1" stop-color="{shade}"/></linearGradient>'
        )
    s += f'<clipPath id="hull"><path d="{BODY}"/></clipPath>'
    s += f'<clipPath id="wing"><path d="{WING}"/></clipPath>'
    s += f'<clipPath id="speculum"><path d="{SPECULUM}"/></clipPath>'
    s += f'<clipPath id="nape"><path d="{NECK}"/><path d="{HEAD}"/></clipPath>'
    s += '<clipPath id="dry"><rect x="-400" y="-400" width="800" height="403"/></clipPath>'
    s += '<clipPath id="wet"><rect x="-400" y="3" width="800" height="400"/></clipPath>'
    s += (
        '<linearGradient id="pond" x1="0" y1="0" x2="0" y2="1">'
        f'<stop stop-color="{WATER}"/><stop offset="1" stop-color="{WATER}" stop-opacity="0"/></linearGradient>'
    )
    return s + "</defs>"


def speculum(fill, sheen, bars, line):
    """The wing patch. A plain box read as a sticker in the engine, so it is drawn as feathers are: a sheen along the
    top, the secondaries' shafts along its length, and a bar across each end, `bars` from the end inward."""
    s = path(SPECULUM, fill)
    s += path("M-60 -26.4C-48 -28.6 -35 -27.4 -23 -23.6", stroke=sheen, width=2.6, extra='opacity=".75"')
    s += path("M-60 -22.4C-49 -23.2 -38 -22.4 -27 -19.4", stroke="#000", width=1.8, extra='opacity=".28"')
    s += path("M-56 -24.6C-46 -26 -36 -25.2 -27 -22.4M-57 -22.8C-47 -23.8 -37 -23 -29 -20.6",
              stroke="#000", width=0.45, extra='opacity=".45"')
    for k, colour in enumerate(bars):
        aft, fore = -59.2 + 2.3 * k, -25.8 - 2.3 * k
        s += path(f"M{aft + 1.2} -28.6L{aft - 1.2} -20M{fore + 1.8} -26.4L{fore - 1.8} -16.6", stroke=colour, width=2.5)
    return f'<g clip-path="url(#speculum)">{s}</g>' + path(SPECULUM, stroke=line, width=0.5)


def scallops(seed, x0, x1, y0, y1, colour, step=11, opacity=0.55, r=5.5):
    """Rows of feather edges, offset like roof tiles."""
    rnd = Random(seed)
    s = ""
    row = 0
    y = y0
    while y < y1:
        x = x0 + (step / 2 if row % 2 else 0)
        while x < x1:
            j = rnd.uniform(-1, 1)
            s += f"M{x - r + j:.1f} {y:.1f}a{r} {r * 0.8:.1f} 0 0 0 {2 * r} 0"
            x += step
        y += step * 0.62
        row += 1
    return path(s, stroke=colour, width=1.1, extra=f'opacity="{opacity}"')


def streaks(seed, colour, n=26):
    """Fine dark streaks on a pale head and neck."""
    rnd = Random(seed)
    s = ""
    for _ in range(n):
        x, y = rnd.uniform(42, 88), rnd.uniform(-104, -40)
        s += f"M{x:.1f} {y:.1f}l{rnd.uniform(-1.5, 0.5):.1f} {rnd.uniform(3, 5.5):.1f}"
    return path(s, stroke=colour, width=1, extra='opacity=".5"')


def ripple(w=150, seed=1):
    rnd = Random(seed)
    s = f'<ellipse cx="-12" cy="5" rx="{w * 0.78}" ry="6" fill="{DEEP}" opacity=".45"/>'
    d = ""
    for i in range(7):
        y = 3 + i * 3.4
        half = w * (1 - i * 0.09)
        x = -half - 12 + rnd.uniform(-8, 8)
        while x < half - 12:
            n = min(rnd.uniform(18, 46), half - 12 - x)
            d += f"M{x:.1f} {y:.1f}q{n / 2:.1f} {rnd.uniform(-1.6, 1.6):.1f} {n:.1f} 0"
            x += n + rnd.uniform(8, 22)
    return s + path(d, stroke=SEA, width=1.1, extra='opacity=".55"')


def eye(colour, x=80, y=-98, r=3.3):
    return dot(x, y, r, colour, "#0c0c0c", 0.8) + dot(x, y, r * 0.5, "#0c0c0c") + dot(x + 1, y - 1.1, 0.9, "#fff")


def duck(kind, water=True, seed=3, outline=True):
    base, shade, edge, wing, head, mark, bill, iris, _leg = PAL[kind]
    line = "#241a14" if kind != "merg" else "#4b5356"
    if not outline:
        line = "none"  # a texture: no drawn edge to smear over the back
    s = ""
    # tail and body
    s += path(TAIL, wing if kind != "merg" else "#8d9496", line, 1.1)
    if kind == "mallard":
        s += path("M-104 -38C-116 -50 -108 -60 -98 -54", stroke="#1b1b1b", width=3.2)
    s += path(BODY, f"url(#b-{kind})", line, 1.4)
    saddle = ""
    if not outline:
        back = wing if kind != "merg" else "#11181a"
        # A little past the hull's edge, or its pale antialiased pixels fleck the back where the wing crosses it.
        saddle = f'<clipPath id="back"><path d="{BACK}"/></clipPath><g clip-path="url(#back)">{path(BODY, back, back, 3)}</g>'
    if kind == "black":
        s += saddle  # under the feather edges, which its wing has too
    if kind in ("black", "wood_f"):
        s += f'<g clip-path="url(#hull)">{scallops(seed, -100, 80, -50, 20, edge)}</g>'
    if kind == "wood_f":
        s += f'<g clip-path="url(#hull)">' + "".join(
            dot(x, y, 2.2, "#efe2c4") for x, y in [(20, -18), (34, -8), (8, -6), (48, -22), (26, 2), (-6, -12), (44, 4)]
        ) + "</g>"
    if kind == "mallard":
        s += path(BREAST, "#6b3a2a", line, 1.1)
        s += path("M-108 -30C-100 -38 -90 -42 -80 -44L-84 -18C-94 -18 -102 -22 -108 -30Z", "#1b1b1b")
    if kind == "wood_m":
        s += path(BREAST, "#7b2f2a", line, 1.1)
        rnd = Random(seed)
        s += "".join(dot(rnd.uniform(46, 70), rnd.uniform(-34, 4), 1.2, "#f3e6d0") for _ in range(22))
        s += path("M42 -47C35 -30 35 -12 43 4", stroke="#101010", width=4.6)
        s += path("M46 -46C39 -30 39 -12 47 3", stroke="#ffffff", width=3.4)
        s += f'<g clip-path="url(#hull)">' + path(
            "".join(f"M{x} -20l-3 30" for x in range(-70, 36, 7)), stroke="#a8843e", width=0.8, extra='opacity=".6"'
        ) + "</g>"
    # folded wing
    if kind != "black":
        s += saddle
    s += path(WING, wing, line, 1.2)
    if kind == "black":
        s += speculum("#4f3a9c", "#7d68d6", ["#15101e"], "#1b1230")
        s += f'<g clip-path="url(#wing)">{scallops(seed + 1, -100, 40, -54, -18, edge, 12, 0.6, 6)}</g>'
    if kind == "mallard":
        s += speculum("#2a4c9c", "#4f7fd6", ["#ffffff", "#15101e"], "#1b1b1b")
    if kind == "wood_m":
        s += speculum("#27557f", "#4f8fc0", ["#ffffff"], "#101820")
        s += path("M-70 -44C-40 -55 6 -55 34 -44", stroke="#3d6a5a", width=2.2, extra='opacity=".8"')
        s += path("M-98 -34L-64 -31", stroke="#6a3a7a", width=3)
    if kind == "wood_f":
        s += speculum("#39657f", "#5f97b8", ["#ffffff"], "#2a2420")
    if kind == "merg":
        s += path("M-74 -44C-40 -57 10 -57 38 -44C20 -40 -20 -36 -74 -44Z", "#11181a")
        s += path("M-100 -34C-70 -30 -30 -26 2 -26", stroke="#f6f2e6", width=5)
    # neck and head
    if kind == "merg":
        s += path(NECK, "#f6f2e6", line, 1.2)
        s += path("M55 -90L88 -82C86 -76 84 -72 83 -68L52 -78Z", head)
        s += path(HEAD, head, "#0b1512", 1.2)
        s += path("M52 -92C46 -90 42 -86 40 -80C46 -82 50 -82 55 -82Z", head, "#0b1512", 1)
        s += path("M92 -99C106 -97 120 -93 132 -91L134 -86L130 -87C118 -88 104 -88 92 -89Z", bill, "#7d1f12", 0.9)
        s += path("M131 -91L134 -86", stroke="#2a1408", width=1.6)
    elif kind == "wood_m":
        s += path(NECK, "#7b2f2a", line, 1.2)
        s += path("M60 -110C44 -113 28 -100 20 -78C34 -86 46 -88 56 -84Z", mark, "#101820", 1.1)
        s += path(HEAD, head, "#101820", 1.2)
        s += path("M62 -84C70 -78 82 -78 90 -84C92 -92 88 -98 84 -100C76 -92 66 -88 62 -84Z", mark, extra='opacity=".85"')
        s += path("M60 -82C68 -77 84 -77 91 -82L86 -74C80 -68 76 -62 75 -56L58 -60C56 -68 57 -76 60 -82Z", "#fff", line, 0.8)
        s += path("M71 -80C68 -87 70 -92 75 -95M63 -66C58 -66 55 -68 53 -73", stroke="#fff", width=3.6)
        s += path("M92 -104C74 -116 46 -108 24 -82", stroke="#fff", width=1.8)
        s += path("M74 -94C58 -96 40 -90 26 -78", stroke="#fff", width=1.6)
        s += path("M92 -100C100 -98 108 -95 116 -92C119 -91 119 -86 116 -85C108 -84 100 -84 92 -85Z", bill, "#3a0f0a", 0.9)
        s += path("M92 -100L100 -98L99 -93L92 -93Z", "#f2d24a") + path("M104 -96L112 -93L110 -89L101 -90Z", "#fff")
        s += dot(116, -88.5, 2.2, "#111")
    elif kind == "wood_f":
        s += path(NECK, "#8a7c70", line, 1.2)
        s += path("M60 -110C46 -112 34 -102 28 -84C38 -90 48 -90 56 -86Z", mark, line, 1.1)
        s += path(HEAD, head, line, 1.2)
        s += path("M60 -82C68 -77 84 -77 91 -82L88 -76C80 -72 70 -72 62 -76Z", "#f4f0e8")
        s += path("M72 -102C78 -106 86 -104 88 -98C92 -96 97 -95 100 -92C94 -92 88 -92 84 -92C78 -91 72 -96 72 -102Z", "#fff")
        s += path("M92 -100C100 -98 108 -95 116 -92C119 -91 119 -86 116 -85C108 -84 100 -84 92 -85Z", bill, "#1a1a1a", 0.9)
    else:
        neck = head if kind == "black" else "#6b3a2a"
        s += path(NECK, neck, line, 1.2)
        s += path(HEAD, head, line, 1.2)
        if kind == "black":
            s += f'<g clip-path="url(#nape)">{streaks(seed, "#3a2a1e")}</g>'
            s += path("M54 -99C58 -112 80 -116 93 -103C82 -107 66 -107 54 -99Z", mark)
            s += path("M92 -96L60 -93", stroke=mark, width=2.6)
        if kind == "mallard":
            s += path("M55 -90L88 -82C87 -79 86 -76 85 -73L52 -82Z", head)
            s += path("M52 -80L86 -71", stroke="#fff", width=3.4)
            s += path("M60 -106C68 -111 80 -110 88 -104", stroke="#4fa27a", width=2.4, extra='opacity=".7"')
        s += path(BILL, bill, "#4a4212", 1)
        s += dot(129.5, -89, 2, "#2a2410") + path("M102 -95l6 1.5", stroke="#3a3410", width=1.2)
    s += eye(iris)
    s = f'<g clip-path="url(#dry)">{s}</g>' if water else s
    return (ripple(132, seed) if water else "") + s


def duckling(seed=1, water=True, bob=0, outline=True):
    """A downy duckling about a fifth of the hen's length. Dark above, yellow below."""
    base, shade, edge, dark, _h, _m, bill, iris, _leg = PAL["duckling"]
    line = "#3a2c18" if outline else "none"
    s = path(DUCKLING_BODY, base, line, 1.1)
    s += path(DUCKLING_BACK, dark)
    s += path(DUCKLING_TAIL, dark, line, 0.8)
    s += dot(-8, -10, 2.6, base) + dot(4, -12, 2.2, base)
    s += path(DUCKLING_HEAD, base, line, 1.1)
    if not outline:
        s += f'<clipPath id="crown"><path d="{DUCKLING_HEAD}"/></clipPath><g clip-path="url(#crown)">{path(DUCKLING_CROWN, dark)}</g>'
    s += path(DUCKLING_CAP, dark)
    s += path("M36 -27L18 -25", stroke=dark, width=1.8)
    s += path(DUCKLING_BILL, bill, line, 0.7)
    s += dot(28, -28, 1.7, iris) + dot(28.5, -28.6, 0.5, "#fff")
    rnd = Random(seed)
    fluff = "".join(
        f"M{rnd.uniform(-26, 16):.1f} {rnd.uniform(-8, 4):.1f}l{rnd.uniform(1.5, 3):.1f} {rnd.uniform(-2.5, -1):.1f}" for _ in range(14)
    )
    s += path(fluff, stroke=edge, width=0.9)
    s = group(s, 0, bob)
    if water:
        s = f'<g clip-path="url(#dry)">{s}</g>'
        s = (
            f'<ellipse cx="-2" cy="4" rx="34" ry="3.4" fill="{DEEP}" opacity=".5"/>'
            + path("M-44 4q10 -2 20 0M14 5q12 2 24 0M-30 9q12 1.5 24 0", stroke=SEA, width=1, extra='opacity=".55"')
            + s
        )
    return s


def foot(spread=True):
    """A webbed foot seen from the side, pivot at the ankle, pointing down."""
    leg = PAL["black"][8]
    if spread:
        web = path("M0 0L-17 42L0 47L17 42Z", leg, "#7a2c12", 1.2)
        toes = path("M0 0L-17 42M0 0L0 47M0 0L17 42", stroke="#7a2c12", width=1.6)
    else:
        web = path("M0 0L-4 40L0 44L4 40Z", leg, "#7a2c12", 1.2)
        toes = path("M0 0L0 44", stroke="#7a2c12", width=1.4)
    return web + toes


def leg(hip, ankle, spread, angle):
    """Thigh to ankle as a line, then the foot turned by angle degrees."""
    colour = PAL["black"][8]
    s = path(f"M{hip[0]} {hip[1]}L{ankle[0]} {ankle[1]}", stroke="#8f3a1c", width=3.4)
    return s + group(foot(spread), ankle[0], ankle[1], 1, angle)


def arc_points(cx, cy, rx, ry, a0, a1, n=24):
    return [
        (cx + rx * cos(a0 + (a1 - a0) * i / n), cy + ry * sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)
    ]


def polyline(points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)


def egg(colour="#f1ead6"):
    return path("M0 -9C5 -9 7 -3 7 2C7 7 4 10 0 10C-4 10 -7 7 -7 2C-7 -3 -5 -9 0 -9Z", colour, "#8a7a5a", 1)


if __name__ == "__main__":
    # A contact sheet for looking at the drawings on their own.
    import sys
    from pathlib import Path

    kinds = ["black", "wood_m", "wood_f", "merg", "mallard"]
    body = defs() + f'<rect width="1700" height="520" fill="{PAPER}"/>'
    for i, k in enumerate(kinds):
        body += group(duck(k), 170 + i * 330, 250, 1.25)
        body += group(duck(k, water=False), 170 + i * 330, 440, 0.7)
    for i in range(6):
        body += group(duckling(i), 120 + i * 120, 330, 1.6)
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "sheet.svg")
    out.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1700 520" width="1700" height="520" '
        f'stroke-linejoin="round" stroke-linecap="round">{body}</svg>'
    )
    _ = pi
