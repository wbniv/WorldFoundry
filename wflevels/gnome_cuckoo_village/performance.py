"""Under the Beech dial geometry and zForth for lighting, journeys and performances."""

import math
import sys
from pathlib import Path
import bpy
import timeline as T
import rigs

guide = Path(__file__).resolve().parents[2] / "docs/howto/cuckoo-clock-village"
sys.path[:0] = [
    str(guide / name) for name in ("numerals-and-dial", "day-night-and-sky")
]
import dial_numerals as dial
import day_night
import time_of_day as tod


def numerals(actor, material):
    for ring in range(4):
        verts, faces = [], []
        for i in range(12):
            angle = math.tau * i / 12
            x, z = 3.83 * math.sin(angle), 10.4 + 3.83 * math.cos(angle)
            if ring == 1:
                strokes = dial.strokes(dial.ROMAN_12[i], 0.62, 0.13, 0.1)
                quads = [dial.quad(a, b, 0.079) for a, b in strokes]
            else:
                label = (
                    str(i or 12) if ring == 0 else f"{i + (12 if ring == 3 else 0):02d}"
                )
                quads = [
                    [(l, b), (r, b), (r, t), (l, t)]
                    for l, b, r, t in dial.seven_segment_boxes(label, 0.65)
                ]
            for quad in quads:
                faces.append(tuple(range(len(verts), len(verts) + 4)))
                verts.extend((x + u, -1.47, z + v) for u, v in quad)
        mesh = bpy.data.meshes.new(f"Labels{ring}")
        mesh.from_pydata(verts, [], faces)
        mesh.materials.append(material(0x291C17))
        actor(
            mesh.name,
            "platform",
            data=mesh,
            **{"Visibility Mailbox": 750 + ring, "Receive local light": "False"},
        )


def camera_words(ix, layout):
    # Each shot leaves six coordinates. Apply them to camera, shot and focus together.
    out = [": bb-frame"]
    for name in ("LookAt", "Camera"):
        for axis in "ZYX":
            if name == "Camera":
                out.append(
                    f" dup INDEXOF_{axis}_POS {ix['cs_main']} write-actor-mailbox"
                )
            out.append(f" INDEXOF_{axis}_POS {ix[name]} write-actor-mailbox")
    out += [
        ";",
        ": bb-phase 755 read-mailbox ;",
        ": bb-u 756 read-mailbox ;",
        ": bb-mix bb-u * + ;",
    ]
    for i, path in enumerate(T.shots(layout)):
        out.append(f": bb-route{i}")
        for (t, a), (end, b) in zip(path, path[1:]):
            out.append(
                f" bb-phase {end} < if bb-phase {t} - {end - t} / bb-sm 756 write-mailbox"
            )
            out.append(
                " ".join(
                    f"{x:g} {y - x:.4f} bb-mix" if x != y else f"{x:g}"
                    for x, y in zip(a, b)
                )
                + " else"
            )
        out.append(
            " ".join(map(str, path[-1][1])) + " then" * (len(path) - 1) + " bb-frame ;"
        )
    out += [
        ": bb-quarter INDEXOF_WALL_MINUTE read-mailbox 15 / floor ;",
        ": bb-qtime INDEXOF_WALL_MINUTE read-mailbox bb-quarter 15 * - 60 * bb-seconds + ;",
        ": bb-reveal bb-houses 0 > if bb-qtime 780 - 15 / bb-sm 840 bb-qtime - 15 / bb-sm * else 0 then ;",
        ": bb-journey bb-reveal 9 * negate .45 - bb-patch",
        f" bb-qtime {T.START} < if bb-clock else bb-qtime {T.HOME} < if",
        f" bb-qtime {T.START} - dup {T.SLOT} / floor dup {T.SLOT} * rot swap - 755 write-mailbox",
        " bb-quarter 3 * + dup 4 / floor 4 * -",
        " dup 0 = if drop bb-route0 else dup 1 = if drop bb-route1 else 2 = if bb-route2 else bb-route3 then then then",
        f" else bb-qtime {T.END} < bb-houses 0 > & if bb-qtime {T.HOME} - 755 write-mailbox bb-route4 else bb-clock then then then ;",
    ]
    return out


def definitions(ix, fields, layout):
    out = [
        ": bb-sm 0 max 1 min dup dup * swap 2 * 3 swap - * ;",
        ": bb@ read-mailbox ;",
        ": bb! write-mailbox ;",
        ": bb-s 760 ;",
        ": bb-f 761 ;",
        ": bb-w 762 ;",
    ]
    out += camera_words(ix, layout)
    out += tod.choice_word("bb", ix["BeechSettings"], fields[tod.FIELD])
    out += tod.seconds_word(
        "bb", "INDEXOF_WALL_HOUR read-mailbox 3600 * bb-minute 3600 * +"
    )
    lights = (
        ("Sun", (0.14, 0.17, 0.26), (0.62, 0.6, 0.55), (0.17, 0.07, 0.01)),
        ("Ambient", (0.28, 0.32, 0.46), (0.55, 0.55, 0.58), (0.08, 0.03, 0.01)),
    )
    out += day_night.sky_forth("bb-sky", "bb", ix, "BeechSky", lights, (740, 741, 742))
    out += [
        ": bb-parade-time 763 bb@ ;",
        ": bb-step bb-parade-time swap - bb-sm ;",
        ": bb-bow bb-parade-time swap - 1.6 / 0 max 1 min .5 * sin-rev ;",
        ": bb-calls INDEXOF_WALL_HOUR read-mailbox dup 12 / floor 12 * - dup 0 = if drop 12 then ;",
        f": bb-beat bb-parade-time 1 - {T.CALL} / dup 0 < over bb-calls >= | if drop 0 else dup floor - .5 * sin-rev dup * then ;",
        ": bb-write-x INDEXOF_X_POS swap write-actor-mailbox ;",
        ": bb-write-y INDEXOF_Y_POS swap write-actor-mailbox ;",
        ": bb-write-z INDEXOF_Z_POS swap write-actor-mailbox ;",
        ": bb-roll INDEXOF_ROTATION_B swap write-actor-mailbox ;",
        ": bb-angle INDEXOF_ROTATION_A swap write-actor-mailbox ;",
        ": bb-window 764 bb@ INDEXOF_EMISSION_SCALE rot write-actor-mailbox ;",
    ]
    return out


def motion(ix, fields, bones):
    out = [
        "bb-sky",
        f"{fields['Numerals']} bb-setting dup 0 = 750 bb-gate dup 1 = 751 bb-gate 2 = if",
        " INDEXOF_WALL_HOUR read-mailbox 12 < if 1 else 0 then else 0 then 752 bb!",
        f"{fields['Numerals']} bb-setting 2 = INDEXOF_WALL_HOUR read-mailbox 12 >= & 753 bb-gate",
        f"1 bb-f bb@ - .87 * {fields['Window lights']} bb-setting * 764 bb!",
        f"{fields['Parade']} bb-setting if bb-qtime else 900 then 763 bb!",
        "bb-quarter 0 = if bb-beat else 0 then 765 bb!",
        f"{fields['Forest life']} bb-setting bb-time .3 * sin-rev * 766 bb!",
    ]
    out += [f"{ix['home' + str(i)]} bb-window" for i in range(100)]

    def place(name, dx="0", dy="0", dz="0"):
        for axis, rest, delta in zip(
            "xyz", bpy.data.objects[name].location, (dx, dy, dz)
        ):
            if delta != "0":
                out.append(f"{delta} {rest:.5f} + {ix[name]} bb-write-{axis}")

    for i in range(3):
        name = f"ClockBird{i}"
        place(name, dy="765 bb@ -.32 *", dz="765 bb@ .32 *")
        out += rigs.pose(
            ix[name],
            bones[name],
            {
                "Beak": (1, "765 bb@ -.088 *"),
                "Neck": (1, "765 bb@ .045 *"),
                "Tail": (1, "765 bb@ -.065 *"),
            },
            i,
        )
    for i in range(4):
        # Per-worker travel, bow and walking cycle. Quarter solos stay in their own bay.
        start = (2, 2.6, 3.2, 0)[i]
        out += [
            "bb-quarter 0 = if",
            f" {start} bb-step {21 - i * 0.42:.2f} bb-step - 767 bb!",
            f" bb-parade-time {4 + i * 0.55:.2f} - 3 / bb-sm bb-parade-time {16 - i * 0.35:.2f} - 3 / bb-sm - -1.5 * 768 bb!",
            f" {6 + i * 1.25} bb-bow 769 bb!",
            f"else bb-quarter {i + 1} = if 0 bb-step 7 bb-step - 767 bb! 0 768 bb! 2 bb-bow 4 bb-bow + 769 bb!",
            "else 0 767 bb! 0 768 bb! 0 769 bb! then then",
            "767 bb@ 1.5 * 768 bb@ 2 * - sin-rev 767 bb@ * 770 bb!",
            "770 bb@ dup * .066 * 769 bb@ .13 * - 771 bb!",
            "767 bb@ -.41 * 772 bb!",
        ]
        body = f"Worker{i}"
        place(body, "768 bb@", "772 bb@", "771 bb@")
        out.append(f"769 bb@ .036 * {ix[body]} bb-angle")
        out += rigs.pose(
            ix[body],
            bones[body],
            {
                "HipL": (0, "770 bb@ .064 *"),
                "HipR": (0, "770 bb@ -.064 *"),
                "ArmL": (0, "770 bb@ -.046 *"),
                "ArmR": (0, "769 bb@ -.096 *"),
            },
            3 + i,
        )
        if i == 3:
            out.append("bb-quarter 0 = if 10 bb-step 14 bb-step - else 0 then 773 bb!")
            place(
                "Hat3",
                "768 bb@ 773 bb@ .61 * +",
                "772 bb@ 773 bb@ .18 * -",
                "771 bb@ 773 bb@ .6 * -",
            )
            out.append(f"773 bb@ .23 * {ix['Hat3']} bb-roll")
            place(
                "Lantern",
                "768 bb@ bb-t .52 * sin-rev .12 * +",
                "772 bb@",
                "771 bb@ 773 bb@ .52 * +",
            )
        else:
            place(f"Hat{i}", "768 bb@", "772 bb@ 769 bb@ .17 * -", "771 bb@")
            place(f"Tool{i}", "768 bb@", "772 bb@", "771 bb@ 769 bb@ .27 * +")
            out.append(f"769 bb@ .11 * {ix['Tool' + str(i)]} bb-roll")
    out.append(f"766 bb@ .043 * {ix['HareEar']} bb-roll")
    place("Mouse", dx="766 bb@ .48 *")
    return out
