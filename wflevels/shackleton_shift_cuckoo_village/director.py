"""Compile camera, settings, wall-clock choreography and sky to zForth."""

from __future__ import annotations

import eva
import lunar_sky
import layout as L
import timeline as tl
from forth import CELL0, Cells, bump, common, n
import time_of_day as tod
import day_night

CELLS = [
    "px",
    "py",
    "turn",
    "open",
    "count",
    "parade",
    "lit",
    "now",
    "activity",
    "phase",
    "pos",
    "haul",
    "swing",
    "tool",
    "gate",
    "labels",
    "sc",
    "mi",
    "tq",
    "hold",
    "gg",
    "uu",
    "u2",
    "v",
    "s",
    "f",
    "w",
    "hr",
    "travel",
    "lift",
    "calls",
    "beat",
    "bob",
] + eva.CELLS
WORDS = (
    [
        "sm",
        "frac",
        "mod",
        "wx",
        "wy",
        "wz",
        "wa",
        "wb",
        "wc",
        "front",
        "cam",
        "visible",
        "tick",
    ]
    + [f"leg{i}" for i in range(len(L.JOURNEY))]
    + [f"view{k}" for k in range(len(L.REVIEW))]
)
C = Cells(CELLS, WORDS)
get, put = C.get, C.put
assert CELL0 + len(CELLS) <= L.VIEW_MAILBOX, (
    "scratch cells run into the override mailboxes"
)


def camera_words(ix):
    cam, shot, look = ix["Camera"], ix["cs_main"], ix["LookAt"]

    def write(k):
        if k < 3:
            return f"dup {lunar_sky.EYE + k} mc! dup {cam} mc-w{'xyz'[k]} {shot} mc-w{'xyz'[k]}"
        return f"{look} mc-w{'xyz'[k - 3]}"

    def pose(name, values):
        return (
            f": mc-{name} "
            + " ".join(f"{n(v)} {write(k)}" for k, v in enumerate(values))
            + " ;"
        )

    out = [pose("front", L.FRONT)]
    out += [pose(f"view{k}", p) for k, p in enumerate(L.REVIEW.values())]
    tau = tl.knots()
    legs = len(L.JOURNEY)
    for i in range(legs):
        out.append(
            f": mc-leg{i} {get('uu')} {n(tau[i])} - {n(tau[i + 1] - tau[i])} / {put('u2')}"
        )
        for k, (a, b, c, d) in enumerate(tl.coefficients(i)):
            u = get("u2")
            out.append(
                f"  {u} {n(a)} * {n(b)} + {u} * {n(c)} + {u} * {n(d)} + {write(k)}"
            )
        out.append(" ;")
    e = L.LAP_EASE
    v = 1 / (1 - e)
    out += [
        ": mc-cam",
        f"  {get('mi')} 15 mc-mod 60 * {get('sc')} + {put('tq')}",
        f"  {get('mi')} 15 < if {n(L.HOLD_HOUR)} else {n(L.HOLD_QUARTER)} then {put('hold')}",
        f"  {get('tq')} {get('hold')} < if mc-front else",
        f"  {get('tq')} {get('hold')} - 900 {get('hold')} - / {L.LAPS_PER_QUARTER} * mc-frac {put('gg')}",
        f"  {get('gg')} {n(e)} < if {get('gg')} dup * {n(v / (2 * e))} * else",
        f"  {get('gg')} {n(1 - e)} > if 1 1 {get('gg')} - dup * {n(v / (2 * e))} * - else",
        f"  {get('gg')} {n(e / 2)} - {n(v)} * then then {put('uu')}",
    ]
    for i in range(legs - 1):
        out.append(f"  {get('uu')} {n(tau[i + 1])} < if mc-leg{i} else")
    out.append(f"  mc-leg{legs - 1} " + "then " * (legs - 1))
    out.append("  then ;")
    return out


LIGHTS = (
    ("Sun", (0.18, 0.2, 0.27), (0.81, 0.78, 0.71), (0.23, 0.09, 0.02)),
    ("Ambient", (0.21, 0.22, 0.29), (0.39, 0.4, 0.44), (0.05, 0.02, 0)),
)
ACTORS = ["Camera", "LookAt", "cs_main", "HandHour", "HandMinute", "Bird"]


def cast(ix):
    t = get("sc")
    out = [
        ": mc-show",
        f"{get('mi')} {t} 60 / + 60 / {ix['HandMinute']} mc-wb",
        f"{get('hr')} 12 mc-mod {get('mi')} 60 / + {t} 3600 / + 12 / {ix['HandHour']} mc-wb",
        f"{get('hr')} 11 + 12 mc-mod 1 + {put('calls')}",
        f"{t} 1 - 1.4 / {put('beat')}",
        f"{get('mi')} 0 = {t} 1 >= & {get('beat')} {get('calls')} < & if 1 else 0 then {L.BIRD} mc!",
        f"{bump(get('beat') + ' mc-frac', 0, 0.35, 0.42, 0.45)} {put('bob')}",
        f"4.44 {get('bob')} .19 * - {ix['Bird']} mc-wz",
        f"{get('bob')} .057 * {ix['Bird']} mc-wa",
        f"{get('mi')} 0 = if {t} mc-sm 1 {t} 1 - {get('calls')} 1.4 * - mc-sm - * else 0 then {put('open')}",
        f"{get('open')} -.87 * .42 - {ix['Hatch0']} mc-wx",
        f"{get('open')} .87 * .42 + {ix['Hatch1']} mc-wx",
    ]
    for i, (x, y) in enumerate(L.D["bays"]):
        out += [
            f"{get('parade')} if {get('mi')} 0 = if",
            f"{bump(t, (3 - i) * 0.5, 3.6, 18 + i * 0.5, 4.5)} {bump(t, 5 + i * 0.4, 1.7, 16, 2)} else",
            f"{get('mi')} {(i + 1) * 15} = if {bump(t, 0, 2, 6, 2)} {bump(t, 2, 1, 5, 1)} else 0 0 then then else 0 0 then",
            f"{put('lift')} {put('travel')}",
            f"{get('travel')} -5 * {y} + {put('py')}",
            f"{get('py')} {ix[f'Cart{i}']} mc-wy {get('py')} {ix[f'Tool{i}']} mc-wy",
            f"{get('lift')} {get('now')} {13 + i * 3} / sin-rev .5 * .5 + .19 * {get('tool')} * max {put('activity')}",
        ]
        for k in range(2):
            actor = ix[f"Axle{i}{k}"]
            out += [
                f"{get('py')} {1.1 * k - 0.55} + {actor} mc-wy",
                f"{get('travel')} 2.5 * {actor} mc-wa",
            ]
        tool = ix[f"Tool{i}"]
        out.append(
            get("activity")
            + " "
            + [
                f".68 * 1.6 + {tool} mc-wz",
                f"2 * {get('travel')} + {tool} mc-wa",
                f"-.21 * {tool} mc-wb",
                f".51 * .85 + {tool} mc-wz",
            ][i]
        )
    return out + [";"]


def clock_words(ix, setting):
    # Seven segments clockwise from the top, then the crossbar.
    masks = (63, 6, 91, 79, 102, 109, 125, 7, 127, 111)
    out = [": mc-digit ( digit -- mask )"]
    for i, mask in enumerate(masks[:-1]):
        out.append(f"dup {i} = if drop {mask} else")
    out += [
        "drop 111 " + "then " * 9 + ";",
        ": mc-face",
        f"{setting('Clock design', 0)} dup {L.ANALOG} mc! 1 swap - {L.DIGITAL} mc!",
        f"{L.DIGITAL} mc@ if",
        "1 mc-now mc@ 86400 / - 750 mc!",
        *[f"{int(i >= 6)} {750 + i} mc!" for i in range(1, 10)],
        f"750 10 7 {ix['DayDisk']} deform-block 802 mc!",
        "then",
    ]
    for d, expr in enumerate(
        (
            "mc-hr mc@ 10 / floor",
            "mc-hr mc@ 10 mc-mod",
            "mc-mi mc@ 10 / floor",
            "mc-mi mc@ 10 mc-mod",
        )
    ):
        out.append(f"{expr} mc-digit {L.DIGITAL} mc@ *")
        out.extend(
            f"dup {1 << k} & if 1 else 0 then {L.DIGITS + d * 7 + k} mc!"
            for k in range(7)
        )
        out.append("drop")
    out.append(f"mc-mi mc@ {L.DIGITAL} mc@ * 5 / floor")
    out.extend(f"dup {i} > if 1 else 0 then {L.ARCS + i} mc!" for i in range(12))
    for i in range(4):
        out.append(f"dup 12 / {ix[f'Tip{i}']} mc-wb")
    out += ["drop", f"mc-mi mc@ {L.DIGITAL} mc@ * 5 mc-mod"]
    out.extend(f"dup {i} > if 1 else 0 then {L.TIPS + i} mc!" for i in range(4))
    return out + ["drop ;"]


def script(ix, fields, bones):
    who = ix["ShackletonSettings"]

    def setting(label, default=1):
        return f"{who} {fields[label]} property@ if else drop {default} then"

    out = common("Shackleton Shift") + C.definitions()
    out += tod.choice_word("mc", who, fields[tod.FIELD]) + tod.seconds_word(
        "mc", "mc-hr mc@ 3600 * mc-mi mc@ 60 * + mc-sc mc@ +"
    )
    out += day_night.sky_forth("mc-sky", "mc", ix, "LunarSky", LIGHTS, L.SKY)
    out += lunar_sky.words(ix, setting)
    out += camera_words(ix) + cast(ix)
    out += clock_words(ix, setting) + eva.words(ix, bones, setting)
    now = get("now")
    out += [
        ": mc-density",
        f"{setting('Houses', 6)} {put('count')}",
        f"{setting('Window lights')} {put('lit')}",
        f"{setting('Parade')} {put('parade')}",
        f"{setting('Bay gestures')} {put('tool')}",
        "mc-face",
        f"{setting('Numerals', 0)} {L.ANALOG} mc@ * {put('labels')}",
        f"{get('labels')} 1 = if 1 else 0 then {L.ROMAN} mc!",
        f"{get('labels')} 2 = {get('hr')} 12 < & if 1 else 0 then {L.EARLY} mc!",
        f"{get('labels')} 2 = {get('hr')} 12 >= & if 1 else 0 then {L.LATE} mc!",
        f"{get('f')} .58 < if {setting('Work lamps')} else 0 then {L.LAMPS} mc!",
    ]
    for i in range(len(L.D["houses"])):
        out.append(f"{get('count')} {i} > if 1 else 0 then {L.HOUSES + i} mc!")
        out.append(
            f"{get('f')} {n(0.28 + i * 0.044)} < if {L.HOUSES + i} mc@ {get('lit')} * else 0 then {L.WINDOWS + i} mc!"
        )
    out += [
        ";",
        ": mc-yard",
        f"{get('mi')} 15 mc-mod 60 * {get('sc')} + {put('phase')}",
        f"{get('phase')} 150 / cos-rev 1 swap - .5 * {bump(get('phase'), 30, 15, 850, 25)} * {setting('Rover traffic')} * 54 * 27 - {put('haul')}",
        f"{get('haul')} {ix['Cruiser']} mc-wx",
        f"{now} 60 / sin-rev .17 * {setting('Relay tracking')} * {ix['Relay']} mc-wc",
        f"{now} 40 / sin-rev .21 * {setting('Cargo handling')} * {put('swing')}",
        f"{get('swing')} {ix['Boom']} mc-wc",
        f"{get('swing')} cos-rev 5 * 64 - {ix['Load']} mc-wx",
        f"{get('swing')} sin-rev 5 * 8 - {ix['Load']} mc-wy",
        f"{now} 20 / cos-rev .69 * {setting('Cargo handling')} * 2.76 + {ix['Load']} mc-wz",
        f"{now} 96 / sin-rev 9 * {setting('Excavation')} * 82 - {put('pos')}",
        f"{get('pos')} {ix['Digger']} mc-wx",
        f"{now} 90 mc-mod {put('gate')}",
        f"{bump(get('gate'), 25, 4, 44, 4)} {setting('Airlock cycle')} * {put('open')}",
    ]
    # Wheel travel is measured in turns, so reversing also reverses the tread.
    for i, cell in enumerate(("haul", "pos")):
        for j, u in enumerate(L.AXLES):
            wheel = ix[f"Wheel{i}{j}"]
            out.append(
                f"{get(cell)} {n(u)} + {wheel} mc-wx {get(cell)} 3.70708 / {wheel} mc-wb"
            )
    for i, sign in enumerate([-1, 1]):
        out += [
            f"{get('open')} {sign * 1.23} * {ix[f'Door{i}']} mc-wx",
            f"{get('pos')} {3 * sign} + {ix[f'Drum{i}']} mc-wx",
            f"{now} 8 / mc-frac {sign} * {setting('Excavation')} * {ix[f'Drum{i}']} mc-wb",
        ]
    out += [
        ";",
        ": mc-tick",
        f"INDEXOF_WALL_SECOND mc@ {put('sc')} INDEXOF_WALL_MINUTE mc@ {put('mi')} INDEXOF_WALL_HOUR mc@ {put('hr')}",
        f"{get('hr')} 3600 * {get('mi')} 60 * + {get('sc')} + {put('now')}",
        "mc-sky mc-density mc-yard mc-show eva-crew",
        f"{L.VIEW_MAILBOX} mc@ {put('v')}",
        f"{get('v')} 0 = if {setting('Camera motion', 0)} if mc-front else mc-cam then then",
        f"{get('v')} 1 = if mc-front then",
    ]
    out.extend(f"{get('v')} {k + 2} = if mc-view{k} then" for k in range(len(L.REVIEW)))
    return "\n".join(out + ["sky-update ;", "mc-tick", ""])
