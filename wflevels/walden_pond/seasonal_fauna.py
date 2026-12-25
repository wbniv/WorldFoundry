"""Seasonal cast for Mirror Cove. Fixed-eye actors use the quarter-hour lens."""

from math import cos, sin, tau
from wildlife import Skin, PIXEL, DARK, placement
import flock

JAY, FISH, RINGS, GEESE, GLOW, LEAVES = range(1310, 1316)
POSE = 1400
SKY_DEPTH = 3  # behind the near canopy and atmospheric layers
FLOCK = 7
LIGHTS = 14
DRIFTS = 10


def bird(jay):
    """Crested blue jay and long-necked Canada goose, both facing +X."""
    s = Skin()
    body = s.bone("body", (0, 0, 0))
    head = s.bone("head", (7, 0, 5) if jay else (10, 0, 2), body)
    tail = s.bone("tail", (-7, 0, 0), body)
    pale = (240, 236, 210)
    blue = (51, 113, 183)
    coat = blue if jay else (72, 66, 60)
    ink = (19, 31, 47)
    if jay:
        s.oval(body, blue, (-13, 0, -1), (12, 0, 3), 6, 8)
        s.oval(body, pale, (-9, 0, -4), (12, 0, 1), 5, 6)
        s.oval(head, ink, (5, 0, 2), (11, 0, 5), 6, 7)
        s.oval(head, pale, (5, 0, 7), (17, 0, 6), 5.8, 5)
        s.loft(
            blue,
            [
                ((-2, 0, 15), 0.3, 0.4, head),
                ((7, 0, 11), 4, 3, head),
                ((14, 0, 9), 4, 2, head),
                ((17, 0, 8), 1, 0.8, head),
            ],
        )
        s.loft(ink, [((15, 0, 6), 2, 2, head), ((24, 0, 5), 0.15, 0.18, head)])
        for side in (-1, 1):
            s.oval(head, ink, (10, side * 5.3, 7), (17, side * 4.3, 7), 1, 1.4)
            s.oval(head, pale, (12, side * 6.1, 7.3), (13, side * 6.1, 7.3), 0.5)
            s.oval(body, DARK, (0, side * 3, -4), (-2, side * 3, -10), 0.9)
            s.oval(body, DARK, (-3, side * 3, -10), (3, side * 3, -10), 0.75)
        for i in range(5):
            s.oval(tail, blue, (-7, i - 2, 0), (-31, (i - 2) * 2, -4), 1.6, 1, 6)
            s.oval(
                tail, pale, (-30, (i - 2) * 2, -4), (-33, (i - 2) * 2, -4), 1.35, 1, 6
            )
    else:
        s.oval(body, coat, (-9, 0, 0), (6, 0, 0), 2.4, 3, 6)
        s.oval(body, pale, (-9, 0, -1), (-4, 0, -1), 2.3, 1.7, 6)
        s.oval(body, ink, (3, 0, 0), (12, 0, 2), 1.25, 1.2, 6)
        s.oval(head, ink, (10, 0, 2), (16, 0, 2), 1.6, 1.8, 6)
        s.oval(head, ink, (14, 0, 2), (18, 0, 1.5), 0.8, 0.8, 5)
        s.oval(tail, ink, (-6, 0, 0), (-13, 0, 0), 2, 1, 5)
        for sign in (-1, 1):
            s.oval(
                head, pale, (11, sign * 1.3, 1.4), (14, sign * 1.3, 1.4), 0.5, 0.95, 5
            )
    for k, sign in enumerate((-1, 1)):
        reach = 16 if jay else 10
        wing = s.bone(f"wing{k}", (2, sign * 2, 1), body)
        tip = s.bone(f"tip{k}", (1, sign * reach, 2), wing)
        s.loft(
            coat,
            [
                ((0, sign * 2, 1), 1.8, reach * 0.5, wing),
                ((1, sign * reach, 2), 1.25, reach * 0.42, {wing: 0.45, tip: 0.55}),
                ((0, sign * reach * 1.75, 1), 0.55, reach * 0.2, tip),
            ],
            6,
        )
        for i in range(6):
            length = reach * (1.15 + i * 0.108)
            s.oval(
                tip,
                ink if i % 2 or not jay else (113, 174, 216),
                (2, length * sign, 1),
                (-reach * (0.83 - i * 0.12), sign * (length + reach * 0.54), 0),
                reach * 0.106,
                0.8,
                5,
            )
        if jay:
            s.oval(wing, pale, (-5, sign * 12, 3), (6, sign * 12, 3), 1.25, 0.8)
    return s


def trout():
    s = Skin()
    head = s.bone("head", (6, 0, 0))
    spine = s.bone("spine", (1, 0, 0), head)
    tail = s.bone("tail", (-10, 0, 0), spine)
    olive = (65, 92, 77)
    s.loft(
        olive,
        [
            ((-15, 0, 0), 1, 1.8, tail),
            ((-9, 0, 0), 2, 2.3, {tail: 0.4, spine: 0.6}),
            ((0, 0, 0), 4, 5, {spine: 0.7, head: 0.3}),
            ((9, 0, 0), 3.5, 4, head),
            ((16, 0, 0), 0.5, 0.7, head),
        ],
    )
    s.oval(spine, (221, 202, 145), (-10, 0, -1), (10, 0, -2), 3.5, 2.8)
    s.oval(spine, olive, (-6, 0, 6), (2, 0, 4), 0.7, 1.8)
    for sign in (-1, 1):
        s.oval(tail, (158, 88, 43), (-21, 0, sign * 5), (-12, 0, 0), 1.1, 2.3)
        s.oval(head, DARK, (9, sign * 3, 1), (12, sign * 3, 1), 1.1, 1.3)
        s.oval(head, (192, 112, 59), (6, sign * 3, -1), (-2, sign * 4, -5), 0.6, 1.7)
    return s


def build(actor, material, units, batch):
    orders = {}
    for name, gate, skin in [("BlueJay", JAY, bird(True)), ("Trout", FISH, trout())] + [
        (f"Goose{i}", GEESE, bird(False)) for i in range(FLOCK)
    ]:
        orders[name] = skin.finish(
            name, gate, actor, material, units * SKY_DEPTH if gate == GEESE else units
        )
    # A pair of foreshortened rings on a single animated surface.
    rings = batch()
    foam = material("RiseFoam", (238, 231, 200))
    foam["wf_opacity"] = 0.6
    for radius in (28, 40):
        for j in range(48):
            rings.face(
                foam,
                [
                    (
                        PIXEL * r * cos(tau * a / 48),
                        0,
                        PIXEL * r * 0.23 * sin(tau * a / 48),
                    )
                    for r, a in [
                        (radius - 1.6, j),
                        (radius, j),
                        (radius, j + 1),
                        (radius - 1.6, j + 1),
                    ]
                ],
            )
    rings.emit("FishRings", gate=RINGS)
    # Overlapping translucent discs accumulate light near the centre. One
    # material/actor lets a single opacity channel pulse the entire halo.
    gold = material("LanternBug", (255, 251, 135))
    gold["wf_opacity"] = 0.24
    for i in range(LIGHTS):
        light = batch()
        for n, r in enumerate((10, 7, 5, 3.6, 2.4, 1.9, 1.55, 1.3, 1, 0.8)):
            light.face(
                gold,
                [
                    (
                        PIXEL * r * cos(tau * j / 12),
                        -n * 0.00012,
                        PIXEL * r * sin(tau * j / 12),
                    )
                    for j in range(12)
                ],
            )
        light.emit(f"Blink{i}", gate=GLOW)
    copper = material("Maple", (224, 114, 37))
    gold = material("OakLeaf", (245, 186, 68))
    for i in range(DRIFTS):
        leaves = batch()
        for u, v, r, mat in [
            (0, 0, 0.044, copper),
            (0.073, 0.06, 0.03, gold),
            (-0.084, -0.036, 0.023, copper),
        ]:
            profile = [
                (-1, 0),
                (-0.25, -0.42),
                (0, -1),
                (0.25, -0.42),
                (1, 0),
                (0.32, 0.35),
                (0, 1),
                (-0.31, 0.38),
            ]
            for j, (x, y) in enumerate(profile):
                leaves.face(
                    mat,
                    [
                        (flock.SPACE * (u + r * a), flock.SPACE * (v + r * b), 0)
                        for a, b in [(0, 0), (x, y), profile[(j + 1) % len(profile)]]
                    ],
                )
        leaves.emit(f"Maple{i}", gate=LEAVES)
    return orders


def pose(order, actor, values):
    """Each block fills all axes before the next actor reuses it."""
    return (
        "".join(
            f"    {values.get((name, axis), '0')} {POSE + 3 * j + k} write-mailbox\n"
            for j, name in enumerate(order)
            for k, axis in enumerate("xyz")
        )
        + f"    {POSE} {len(order) * 3} 8 {actor} deform-block drop\n"
    )


def words(ids, fields, orders, units, eye):
    def sequence(name, count):
        start = ids[name + "0"]
        assert all(ids[f"{name}{i}"] == start + i for i in range(count))
        return start

    jay, fish, rings = ids["BlueJay"], ids["Trout"], ids["FishRings"]
    geese = sequence("Goose", FLOCK)
    bugs = sequence("Blink", LIGHTS)
    leaves = sequence("Maple", DRIFTS)

    def wings(beat, amount):
        out = {}
        for k, sign in enumerate((-1, 1)):
            out[(f"wing{k}", "x")] = f"{beat} sin-rev .155 * .04 + {amount} * {sign} *"
            out[(f"tip{k}", "x")] = (
                f"{beat} .14 - sin-rev .08 * .05 - {amount} * {sign} *"
            )
        return out

    jay_pose = wings("jay-t 4.2 *", "airborne")
    for k, sign in enumerate((-1, 1)):
        jay_pose[(f"wing{k}", "z")] = f"1 airborne - {sign * 0.205} *"
    jay_pose.update(
        {
            ("head", "y"): "jay-nod .053 *",
            ("tail", "y"): "jay-t .68 * sin-rev .027 *",
            ("body", "y"): "airborne -.047 *",
        }
    )
    goose_pose = wings("flight-t 1.93 * visitor .19 * +", "1")
    goose_pose[("head", "y")] = "flight-t .4 * visitor + sin-rev .02 *"
    goose_pose[("tail", "y")] = "flight-t 1.93 * sin-rev .035 *"
    fish_pose = {
        ("spine", "y"): "jump 1.7 * sin-rev .068 *",
        ("tail", "y"): "jump 1.7 * .2 - sin-rev .094 *",
    }
    return f"""
: visitor 1320 read-mailbox ;
: advance visitor 1 + dup 1320 write-mailbox ;
: jay-t 1321 read-mailbox ;
: airborne jay-t 0 min -.5 * jay-t 18 - 5 / max ease ;
: jay-nod jay-t 1 - 1.4 / dup 0 >= over count-hour < & if fraction .5 * sin-rev else drop 0 then ;
: jay-show
    {fields["Wildlife timing"]} setting if
        elapsed 30 / fraction 30 * 2 -
    else show-t then 1321 write-mailbox
    {fields["Blue jay"]} setting {fields["Parade"]} setting & ice .01 >= &
    jay-t -2 >= & jay-t 23 < & dup {JAY} show-gate if
        143 airborne 108 * - 353 airborne 410 * - {jay} solo-place
        jay-t 17.5 - 1.2 / ease .5 * INDEXOF_ROTATION_C {jay} write-actor-mailbox
{pose(orders["BlueJay"], jay, jay_pose)}    then ;
: fish-t elapsed 12 / fraction 12 * ;
: jump fish-t 1.1 / clamp01 ;
: leaps elapsed 24 / fraction .5 < ;
: rise
    {fields["Fish rises"]} setting ice 0 = & fish-t 1.1 < & dup {FISH} show-gate if
        650 jump 103 * + 347 jump .5 * sin-rev leaps if 66 else 12 then * -
        {fish} solo-place
        jump .5 - leaps if .34 else .1 then * {fish} turn
{pose(orders["Trout"], fish, fish_pose)}    then
    {fields["Fish rises"]} setting ice 0 = & fish-t 1.1 >= & fish-t 3.6 < &
    dup {RINGS} show-gate if
        753 347 {rings} solo-place
        fish-t 1.1 - .48 * .11 + dup INDEXOF_X_SCALE {rings} write-actor-mailbox
        INDEXOF_Z_SCALE {rings} write-actor-mailbox
        3.6 fish-t - .33 * INDEXOF_MATERIAL_OPACITY {rings} write-actor-mailbox
    then ;
{placement("sky-place", units, eye, SKY_DEPTH)}: flight-t elapsed 60 / fraction 60 * ;
: rank-v visitor 1 + 2 / floor ;
: formation
    {fields["Migrating geese"]} setting 770 read-mailbox 772 read-mailbox | &
    flight-t 18 < & dup {GEESE} show-gate if
        0 1320 write-mailbox begin
            flight-t 84 * 138 - rank-v flight-t .09 * sin-rev 8 * 49 + * -
            772 read-mailbox if 960 swap - then
            43 visitor 2 / fraction 4 * 1 - rank-v * flight-t .08 * sin-rev 1.5 * 7 + * +
            flight-t .32 * visitor .29 * + sin-rev 2.4 * + visitor {geese} + sky-place
            772 read-mailbox .5 * INDEXOF_ROTATION_C visitor {geese} + write-actor-mailbox
            .065 INDEXOF_ROTATION_A visitor {geese} + write-actor-mailbox
{pose(orders["Goose0"], f"visitor {geese} +", goose_pose)}
            advance {FLOCK} = until
    then ;
: bug-phase elapsed .12 * visitor .386 * + ;
: fireflies
    {fields["Fireflies"]} setting 771 read-mailbox & 752 read-mailbox 753 read-mailbox | &
    dup {GLOW} show-gate if
        0 1320 write-mailbox begin
            visitor 2 / fraction if 820 else 52 then visitor 2 / floor 13 * +
            bug-phase sin-rev 19 * + 339 visitor 1.618 * fraction 103 * +
            bug-phase .78 * sin-rev 21 * + visitor {bugs} + solo-place
            elapsed .56 * visitor .71 * + sin-rev 0 max dup * .31 * .018 +
            INDEXOF_MATERIAL_OPACITY visitor {bugs} + write-actor-mailbox
            advance {LIGHTS} = until
    then ;
: leaf-x 1322 read-mailbox ;
: leaf-y 1323 read-mailbox ;
: wake-hit ( adult -- weight )
    dup 1232 + read-mailbox if
        2 * 1500 + dup read-mailbox leaf-x - dup * swap 1 + read-mailbox leaf-y - dup * +
        8 * 1 swap - ease
    else drop 0 then ;
: drift-leaves
    {fields["Floating leaves"]} setting 772 read-mailbox & ice 0 = &
    dup {LEAVES} show-gate if
        0 1320 write-mailbox begin
            visitor .718 * fraction 1.05 * 1.06 + elapsed .019 * visitor .13 * + sin-rev .15 * + 1322 write-mailbox
            visitor .382 * fraction -1.93 * .38 + elapsed .027 * visitor .13 * + sin-rev .08 * + 1323 write-mailbox
            0 wake-hit 1 wake-hit max 2 wake-hit max 3 wake-hit max 1324 write-mailbox
            leaf-x 1324 read-mailbox .12 * + {units * flock.SPACE} * INDEXOF_X_POS visitor {leaves} + write-actor-mailbox
            leaf-y {units * flock.SPACE} * {eye.y * units * (1 - flock.SPACE)} + INDEXOF_Y_POS visitor {leaves} + write-actor-mailbox
            {eye.z * units * (1 - flock.SPACE) + 0.003} INDEXOF_Z_POS visitor {leaves} + write-actor-mailbox
            visitor .31 * elapsed .032 * sin-rev .08 * + 1324 read-mailbox .33 * +
            INDEXOF_ROTATION_C visitor {leaves} + write-actor-mailbox
            advance {DRIFTS} = until
    then ;
: pond-life jay-show rise formation fireflies drift-leaves ;
"""
