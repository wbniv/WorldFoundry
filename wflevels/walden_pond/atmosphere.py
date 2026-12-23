"""Time, weather and surface layers for the fixed Mirror Cove camera."""

from math import cos, sin, tau
from random import Random

from planar_reflection import planar_pass


def screen(eye, d):
    # Give every corner the same eye-space depth on the pitched camera.
    return [
        (x, eye.y + d + (0.63 / 3.35) * h, eye.z + h)
        for x, h in ((-2, -1), (2, -1), (2, 1), (-2, 1))
    ]


def build(Batch, material, eye):
    rng = Random(1937)
    # A strip is a pair of advancing margins. Match the projected texture
    # coordinates at every joint, including the irregular ice boundary.
    ice = material("Shelf", (255, 255, 255), "ice")
    ice["wf_opacity"] = 0.99
    packed = material("Margins", (193, 228, 255), "order")
    mask = Batch()
    for j in range(48):

        def corner(x, j):
            d = 0.65 * (63.35 / 0.65) ** (j / 48)
            z = 1.29
            return ((x - 0.5) * 2.4 * z, z + eye.y, 0.65 - 0.65 * z / d + 0.002), (
                x,
                0.65 / d,
            )

        mask.face(
            packed, *zip(corner(0, j), corner(1, j), corner(1, j + 1), corner(0, j + 1))
        )
    mask.emit("Margins", gate=1080)
    for i in range(16):
        shelf = Batch()
        for side in (-1, 1):

            def edge(n, j):
                v = j / 48
                t = n / 16
                u = 0.5 + side * 0.5 * (
                    1
                    - t
                    + sin(t * 3.14159)
                    * (0.055 * sin(v * 29) + 0.021 * sin(v * 86 + side))
                )
                d = 0.65 * (63.35 / 0.65) ** v
                # Cap depth to occlude the inverted proxies but stay behind the dial.
                z = 1.29
                return ((u - 0.5) * 2.4 * z, z + eye.y, 0.65 - 0.65 * z / d + 0.002), (
                    u,
                    0.65 / d,
                )

            for j in range(48):
                quad = [edge(i, j), edge(i + 1, j), edge(i + 1, j + 1), edge(i, j + 1)]
                shelf.face(ice, *zip(*(quad[::-1] if side > 0 else quad)))
        shelf.emit("Shelf" + str(i), gate=1050 + i)

    for k, (label, colour) in enumerate(
        [("Cloud", (45, 54, 71)), ("Mist", (212, 222, 218))]
    ):
        batch = Batch()
        mat = material(label, colour)
        mat["wf_opacity"] = 0.3
        if not k:
            batch.face(mat, screen(eye, 1.13))
        else:
            for _ in range(50):
                x, z = rng.uniform(-7, 7), rng.uniform(-0.25, 0.19)
                w, h = rng.uniform(0.35, 1.4), rng.uniform(0.025, 0.1)
                batch.face(
                    mat,
                    [
                        (x + w * cos(tau * j / 12), 3, z + h * sin(tau * j / 12))
                        for j in range(12)
                    ],
                )
        batch.emit(label, gate=1070 + k)

    # Two tiled sheets per precipitation type, split around the dial.
    for k, label in enumerate(("Rain", "Snow")):
        mat = material(label, (186, 209, 220) if not k else (248, 247, 226))
        mat["wf_opacity"] = 0.5
        for zone in range(2):
            batch = Batch()
            for _ in range(360):
                x, z = rng.uniform(-2.8, 2.8), rng.uniform(-0.4, 1.6)
                if int(-1.85 < x < 0.34) != zone:
                    continue
                w, h = (0.002, 0.042) if not k else (0.007, 0.008)
                for dz in (0, 2):
                    y = -0.96
                    batch.face(
                        mat,
                        [
                            (x - w, y, z + dz),
                            (x + 0.003, y, z + dz - h),
                            (x + w, y, z + dz),
                            (x - 0.003, y, z + dz + h),
                        ],
                    )
            batch.emit(label + str(zone), gate=1072 + 2 * k + zone)

    mat = material("Drop", (180, 202, 209))
    mat["wf_opacity"] = 0.55
    for i in range(3):
        rings = Batch()
        for _ in range(24):
            d = rng.uniform(1.2, 5)
            x = rng.choice((-1, 1)) * rng.uniform(0.48, 0.83) * d

            def point(n, r):
                a = tau * n / 12
                return x + r * cos(a), d + eye.y + r * sin(a), 0.016

            for n in range(12):
                rings.face(
                    mat,
                    [
                        point(n, 0.047),
                        point(n, 0.055),
                        point(n + 1, 0.055),
                        point(n + 1, 0.047),
                    ],
                )
        rings.emit("Drop" + str(i), gate=1076 + i)


def words(ids, f):
    def ctl(key):
        return f"{f[key]} setting"

    def opacity(name):
        return f"INDEXOF_MATERIAL_OPACITY {ids[name]} write-actor-mailbox"

    def pos(name, axis):
        return f"INDEXOF_{axis}_POS {ids[name]} write-actor-mailbox"

    # Convert March-based day of year into an equal-width illustrated month.
    months = ""
    for m, (start, length) in reversed(
        list(
            enumerate(
                zip(
                    (0, 31, 61, 92, 122, 153, 184, 214, 245, 275, 306, 337),
                    (31, 30, 31, 30, 31, 31, 30, 31, 30, 31, 31, 28),
                )
            )
        )
    ):
        expr = (
            f"{start} - {length} / {m} +"
            if m != 11
            else "337 - 787 read-mailbox / 11 +"
        )
        months = (
            f"dup {start + length} < if {expr} else {months} then"
            if months
            else expr + " 11.99999 min"
        )

    code = f"""
: fraction dup floor - ;
: clamp01 0 max 1 min ;
: ease clamp01 dup dup * swap 2 * 3 swap - * ;
: seconds INDEXOF_WALL_HOUR read-mailbox 60 * INDEXOF_WALL_MINUTE read-mailbox + 60 * INDEXOF_WALL_SECOND read-mailbox + ;
: period dup 0 = if drop 300 else dup 1 = if drop 900 else 2 = if 1800 else 3600 then then then ;
: date-month local-day seconds 86400 / + {months} ;
: month-at
    {ctl("Season")} dup 0 = if drop date-month else
    dup 5 = if drop {ctl("Year position")} dup 0 = if drop seconds {ctl("Year length")} period / fraction else 1 - 100 / then 12 *
    else dup 1 = if drop 1 else dup 2 = if drop 4.45 else 3 = if 7.45 else 10.45 then then then then then ;
: month 790 read-mailbox ;
: ice 791 read-mailbox ;
: weather 792 read-mailbox ;
: strength 793 read-mailbox ;
: wind {ctl("Breeze")} .01 * ;
: elapsed INDEXOF_TIME read-mailbox ;
: rain weather 3 = ;
: solar {ctl("Daylight loop")} dup 0 = if drop seconds 86400 / else 1 - period seconds swap / fraction then 24 * ;
: light
    month 3.7 - 12 / cos-rev 1.5 * 12 + 2 / 794 write-mailbox
    solar 12 - abs 794 read-mailbox - 795 write-mailbox
    795 read-mailbox 1.5 / .5 + ease 796 write-mailbox
    795 read-mailbox abs 1.5 / 1 swap - ease 797 write-mailbox ;
: surface
    {ctl("Manual ice")} if {ctl("Ice coverage")} 100 /
    else {ctl("Seasonal ice")} if
        month 2 < if 1 month 1.5 / ease - else month 8.5 - 1.5 / ease then
    else 0 then then
    {ctl("Ice transition")} 0 = if .5 >= if 1 else 0 then then 791 write-mailbox
    ice 1 < 774 show-gate ice .94 >= 778 show-gate

"""
    train = (
        "Engine",
        "Tender",
        "CoachA",
        "CoachB",
        "Driver0",
        "Driver1",
        "CouplingRod",
    )
    code += planar_pass(
        ids,
        plane=(0, 0, 1, 0),
        quality=f"{ctl('Shore reflection')} 774 read-mailbox * {ctl('Reflection quality')} *",
        coverage=f"{ctl('Ice transition')} 2 = if ice else 0 then",
        sources=[
            n
            for n in ids
            if n.startswith(("Shore", "Grove"))
            or n in ("RailPines", "Causeway", "NeutralSky", "Diver")
        ],
        conditional={n: ctl("Train reflection") for n in train},
        receivers=[n for n in ids if n.startswith("Lake")],
        proxies=[n for n in ids if n.startswith("Reflection") or n.endswith("Lake")],
        masks=["Margins"],
        fallback=[n for n in ids if n.startswith("Shelf")],
    )
    code += "    805 read-mailbox 0 > 1080 show-gate\n"
    for i in range(16):
        code += f"""    ice 16 * {i} - clamp01 {ctl("Ice transition")} 2 = if else .5 >= if 1 else 0 then then
    dup 0 > {1050 + i} show-gate {opacity("Shelf" + str(i))}
"""
    code += f""";
: sky-weather
    light
    {ctl("Weather")} 792 write-mailbox 1 793 write-mailbox
    weather 1 = if
        seconds 360 / fraction 4 * dup fraction 798 write-mailbox floor
        dup 0 = if drop 2 else dup 2 = if drop 773 read-mailbox if 4 else 3 then else drop 5 then then 792 write-mailbox
        798 read-mailbox .5 - abs .5 swap - 9 * ease 793 write-mailbox
    then
    weather 0 > {ctl("Cloud shading")} & 1070 show-gate
    strength .32 * {opacity("Cloud")}
    weather 2 = {ctl("Mist")} & 1071 show-gate
    strength .095 * {opacity("Mist")}
    elapsed .015 * sin-rev .6 * {pos("Mist", "X")}
"""
    for i, label in enumerate(("Dawn", "Day", "Dusk", "Night")):
        expr = [
            "solar 12 < if 797 read-mailbox else 0 then",
            "1 796 read-mailbox - 1 797 read-mailbox - *",
            "solar 12 >= if 797 read-mailbox else 0 then",
            "796 read-mailbox",
        ][i]
        code += f"""    cove-look if cove-look {i + 1} = if 1 else 0 then else {expr} then
    dup 0 > {750 + i} show-gate {[0.32, 0.24, 0.25, 0.73][i]} * {opacity(label)}
"""
    code += f"""    cove-look if 752 read-mailbox else solar 12 >= if 797 read-mailbox else 0 then then
    1070 read-mailbox if 1 strength - * then
    dup .001 > 799 show-gate
    dup {opacity("Twilight")}
    dup {opacity("Wave0")}
    dup {opacity("Wave1")}
    {opacity("Wave2")}
    {ctl("Precipitation")} rain & 1072 show-gate
    {ctl("Precipitation")} weather 4 = & 1074 show-gate
"""
    for k, label in enumerate(("Rain", "Snow")):
        gate = 1072 + 2 * k
        code += f"    {gate} read-mailbox {ctl('Dial protection')} 0 = & {gate + 1} show-gate\n"
        for zone in range(2):
            name = label + str(zone)
            code += f"""    elapsed {(0.65, 0.09)[k]} * fraction -4 * {pos(name, "Z")}
    wind elapsed .13 * sin-rev * .44 * {pos(name, "X")}
    strength {(0.36, 0.78)[k]} * {opacity(name)}
"""
    for i in range(3):
        code += f"""    rain {ctl("Impact rings")} & ice .01 < & {1076 + i} show-gate
    elapsed 1.4 * {i / 3:.6f} + fraction 1 swap - strength * .55 * {opacity("Drop" + str(i))}
"""
    code += " ;\n: canopy\n"
    for group in range(8):
        # A staggered month of change either side of each season boundary.
        shift = (group - 3.5) / 4
        code += f"    month {shift} + 12 / fraction 4 * floor\n"
        for season in range(4):
            code += f"    dup {season} = {1100 + season * 8 + group} show-gate\n"
        code += "    drop\n"
    return code + " ;\n"
