"""Family pools, live petal colours and placement for Færy Garden."""

import timeline
import itertools
import layout as L

# Prefix, control, capacity, initial count and palette, visibility base
FAMILIES = (
    ("Meadow", "Hour blooms", 96, 48, 1, 700),
    ("Bell", "Bellflowers", 48, 24, 3, 800),
    ("Flowers", "Bank trios", 288, 144, 5, 850),
    ("Lily", "Water lilies", 27, 18, 1, 1140),
    ("Spray", "Oak clusters", 130, 91, 2, 1170),
    ("River", "River bellflowers", 14, 12, 2, 1300),
)
PALETTES = {
    "Moonmilk": "fffbe8 9ddbea 6589c9 c6bcff ffdfa3 d4f4ff",
    "Apricot": "fff1be ff9678 da4650 cd86a4 ffb549 ffcc98",
    "Bluebell": "e2f5fc 88b9fe 605db3 9690f7 e1b7ff bfc7ff",
    "Berry": "ffe0bd ff6195 ae315d a977d6 ec725f ffc0df",
    "Meadow": "fff5b4 e5a8ef c96091 76d2b0 ffbf58 cce995",
    "Orchard": "fff7de f89489 df5255 ffd275 ffeed2 e6b17c",
    "Wisteria": "f5f1ff bca1ef 74529f 8a8dd4 dec4fb ecb1dc",
    "Tide pool": "ecfffd 6cdec5 1fa2aa 569ac8 9acfeb dff4ad",
    "Hearth": "ffe3ab f59f37 e95d26 ac303c ff8076 ffcc72",
    "Wild plum": "f0c4eb b05aa1 853657 ec5387 ee9694 f7d2ad",
    "Frost": "ffffff e7e8fa aed6e0 83b3d4 e9faff dbebdc",
    "Carnival": "ffe65a ff703a f33782 a073ff 35ccde b8ed68",
}

# Designer coordinates in centimetres. Keep reservations even with hidden cottages.
AREAS = ("banks", "pond")
PATCHES = (
    (
        0,
        0,
        432,
        [(-2700, 0, 2750, 2750), (3500, 0, 1950, 2750)],
        [(x * 100, y * 100, w * 60 + 45) for x, y, w, _ in L.SITES]
        + [(x * 100, y * 100 - round(w * 43) - 180, 175) for x, y, w, _ in L.SITES]
        + [
            (-1000, 1100, 800),
            (-200, -500, 300),
            (700, 1900, 1000),
            (-1120, -900, 235),
            (-800, -600, 120),
            (-500, 200, 130),
            (0, 200, 130),
            (1650, -650, 250),
            (-1600, 100, 200),
            (1500, 500, 180),
        ],
    ),
    (0, 0, 27, [(600, -1140, 550, 540)], [(300, -900, 100)]),
)


def areas(source):
    if source == "scripted":
        return PATCHES
    import bpy
    from pathlib import Path
    from area_volumes import from_scene

    path = (
        Path(__file__).with_name("planting.blend")
        if source == "blender"
        else Path(source).resolve()
    )
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    bpy.context.view_layer.update()
    return from_scene(bpy.context.scene.objects, AREAS, PATCHES)


def clearance(x, y, shape):
    from math import hypot

    a, b, w, *h = shape
    if not h:
        return hypot(x - a, y - b) - w
    return hypot(max(0, abs(x - a) - w), max(0, abs(y - b) - h[0]))


def beds(patches=PATCHES):
    """Reserve disjoint spaces for runtime sampling, including maximum motion and gap."""
    from scatter import scatter
    from scatter import contains

    # Clip designer areas to the actual shoreline (including the 65 cm sloped rim).
    west = [(-60, -54)] + [(a - 0.65, y) for y, a, b in L.STREAM] + [(-60, 90)]
    east = [(60, -54)] + [(b + 0.65, y) for y, a, b in L.STREAM] + [(60, 90)]
    pond = [(a, y) for y, a, b in L.STREAM] + [(b, y) for y, a, b in reversed(L.STREAM)]
    route = [timeline.journey(i / 180, L.WALK) for i in range(180)]
    slots = {}
    used = []
    for patch, families in zip(
        patches,
        (
            (("Bell", 48, 0.84), ("Flowers", 288, 0.8), ("Meadow", 96, 0.54)),
            (("Lily", 27, 0.48),),
        ),
        strict=True,
    ):
        for name, count, r in families:
            groups = []
            for j, shape in enumerate(patch[3]):
                cx, cy, w, *h = shape
                d = h[0] if h else w
                bounds = [
                    ((cx + dx) / 100, (cy + dy) / 100)
                    for dx, dy in [(-w, -d), (w, -d), (w, d), (-w, d)]
                ]

                def support(x, y, radius):
                    surfaces = (pond,) if name == "Lily" else (west, east)
                    if not any(contains(poly, x, y, radius) for poly in surfaces):
                        return False
                    if not h and clearance(x * 100, y * 100, shape) > -100 * radius:
                        return False
                    return all(
                        clearance(100 * x, 100 * y, q) >= 100 * radius for q in patch[4]
                    )

                # The largest jitter is .245 m at Close, .17 at Natural and .02 at Open.
                radius = r + 0.30
                holes = used.copy()
                if name == "Bell":
                    holes.extend((x, y, 1.15) for x, y, *_ in route)
                    # Keep tall stems clear of the line from the event camera
                    # to the oak entrance and the approaches to each cottage.
                    holes.extend((-10 * t / 32, -27 + t, 1.8) for t in range(33))
                    holes.extend((x, y - w * 0.43 - 4, 1.8) for x, y, w, _ in L.SITES)
                # Weight the near bank more heavily than the far edge of the meadow.
                if name == "Flowers" and len(patch[3]) <= 4:
                    near = [
                        (max(-17, min(23, x)), max(-16, min(12, y))) for x, y in bounds
                    ]
                    if min(x for x, y in near) < max(x for x, y in near) and min(
                        y for x, y in near
                    ) < max(y for x, y in near):
                        inner, _ = scatter(
                            f"near{j}",
                            121,
                            near,
                            26,
                            radius,
                            holes=holes,
                            support=support,
                            attempts=1200,
                        )
                        holes.extend((p.x, p.y, radius) for p in inner)
                    else:
                        inner = []
                else:
                    inner = []
                sites, _ = scatter(
                    f"{name}{j}",
                    121,
                    bounds,
                    count // len(patch[3]) + (j < count % len(patch[3])) - len(inner),
                    radius,
                    holes=holes,
                    support=support,
                    attempts=12000,
                )
                for i, site in enumerate(inner):
                    sites.insert(i * 5, site)
                used.extend((p.x, p.y, radius) for p in sites)
                groups.append(sites)
            slots[name] = [
                (round(p.x, 3), round(p.y, 3))
                for row in itertools.zip_longest(*groups)
                for p in row
                if p
            ]
            if len(slots[name]) != count:
                raise ValueError(
                    f"{name}: {len(slots[name])} of {count} fit. Expand the Include areas."
                )
    # Separate low shoreline clumps. Reserve all existing beds first so the
    # new family never displaces another plant or changes its random sequence.
    used.extend((x, y, 1.15) for x, y, z, *_ in route if z < 4)
    used.extend((x, y - w * 0.43 - 4, 1.8) for x, y, w, _ in L.SITES)
    used.extend([(0, 9, 1.7), (14, 9, 1.7)])
    slots["River"] = []
    for i, (x, y, count) in enumerate(
        [
            (-6, -10, 3),
            (14, 1, 4),
            (0, 4, 2),
            (16, -12, 1),
            (-9, -18, 1),
            (-6, -6, 1),
            (14, -3, 2),
        ]
    ):
        bounds = [
            (x + dx, y + dy) for dx, dy in ((-2.6, -2), (2.6, -2), (2.6, 2), (-2.6, 2))
        ]

        def shoreline(x, y, radius):
            return any(contains(bank, x, y, radius) for bank in (west, east)) and all(
                clearance(100 * x, 100 * y, q) >= 100 * radius for q in patches[0][4]
            )

        sites, _ = scatter(
            f"river{i}",
            121,
            bounds,
            count,
            0.72,
            holes=used,
            support=shoreline,
            attempts=1500,
        )
        if len(sites) != count:
            raise ValueError(f"River bellflowers near {(x, y)} need {count} free sites")
        used.extend((p.x, p.y, 0.72) for p in sites)
        slots["River"].extend((round(p.x, 3), round(p.y, 3)) for p in sites)
    return slots


def words(ix, setting, sites):
    # 1500..1511 last applied counts and palettes (+1 to force initial write).
    # 1520..1527 sampler state and 1530..1601 six RGB swatches per palette.
    out = [
        """
: garden-rand 1520 mc@ 251 * 13849 + 65536 mc-mod dup 1520 mc! 65536 / ;
: plant ( x y -- )
  garden-rand 1522 mc!
  garden-rand 1521 mc@ * 1523 mc!
  1522 mc@ sin-rev 1523 mc@ * + 1524 mc@ mc-wy
  1522 mc@ cos-rev 1523 mc@ * + 1524 mc@ mc-wx
  garden-rand .38 * .19 - 1524 mc@ mc-wc
  1524 mc@ 1 + dup 1527 mc@ = if drop 1526 mc@ then 1524 mc! ;
: garden-place
"""
    ]
    for name, _, count, _, _, _ in FAMILIES:
        first = ix[name + "0"]
        assert all(ix[name + str(i)] == first + i for i in range(count))
        if name in sites and name != "Spray":
            # Start at a seed-dependent offset so sparse populations use different sites.
            out.append(
                f"{first} 1526 mc! {first + count} 1527 mc! garden-rand {count} * floor {first} + 1524 mc!"
            )
            out.extend(f"{x} {y} plant" for x, y in sites[name])
    out.append("; : garden-tick")
    out += [
        f"{setting('Garden seed', 121)} 1520 mc! {setting('Plant gap', 1)} 1521 mc!",
        "1521 mc@ 65536 * 1520 mc@ + 1 + dup 1525 mc@ = if drop else 1525 mc!",
        "1521 mc@ 0 = if .245 else 1521 mc@ 1 = if .17 else .02 then then 1521 mc! garden-place then",
        "1530 mc@ 0 = if",
    ]
    for j, colors in enumerate(PALETTES.values()):
        out.extend(
            f"{int(v, 16)} {1530 + 6 * j + i} mc!" for i, v in enumerate(colors.split())
        )
    out.append("then")
    for j, (name, title, count, default, palette, base) in enumerate(FAMILIES):
        last = 1500 + 2 * j
        out += [
            f"{setting(title, default)} 1 + dup {last} mc@ = if drop else {last} mc!",
            f"{count} 0 do i 1 + {last} mc@ < if 1 else 0 then i {base} + mc! loop then",
            f"{setting(name + ' palette', palette)} 1 + dup {last + 1} mc@ = if drop else {last + 1} mc!",
            f"{count} 0 do {last + 1} mc@ 6 * 1524 + i 6 mc-mod + mc@ 3037 i {ix[name + '0']} + write-actor-mailbox loop then",
        ]
    return out + [";"]
