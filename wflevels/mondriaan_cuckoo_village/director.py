"""Compile camera, settings, wall-clock choreography and sky to zForth."""

from __future__ import annotations

import layout as L
import timeline as tl
from forth import CELL0, Cells, common, n

CELLS = [
    "px",
    "py",
    "stride",
    "turn",
    "open",
    "count",
    "parade",
    "lit",
    "birthday",
    "labels",
    "day",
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
]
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
            return f"dup {cam} mc-w{'xyz'[k]} {shot} mc-w{'xyz'[k]}"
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


import time_of_day as tod
import day_night
from forth import bump

# Preserve the shared sunrise and dusk curves while leaving more headroom
# in the day highlights and enough moonlight on the four faces.
LIGHTS = (
    ("Sun", (0.25, 0.28, 0.42), (0.54, 0.52, 0.48), (0.12, 0.04, 0)),
    ("Ambient", (0.41, 0.43, 0.59), (0.59, 0.58, 0.60), (0.05, 0.01, 0)),
)
ACTORS = ["Camera", "LookAt", "cs_main", "HandMinute", "HandHour", "Bird"]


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
        f"{get('bob')} .18 * 7.72 + {ix['Bird']} mc-wz",
        f"{get('bob')} .18 * 7.93 + {ix['Bill']} mc-wz",
        f"{get('bob')} .052 * {ix['Bill']} mc-wb",
        # Move along the sled from the first call and retreat after the last.
        f"{t} 1 - 2 * mc-sm 1 {get('beat')} {get('calls')} - .35 + .35 / mc-sm - *",
        f"-.36 * .49 - dup {ix['Bird']} mc-wy {ix['Bill']} mc-wy",
    ]
    # The shutters lead the first call and follow the final one. No event
    # queue is needed after a jump across midnight or a suspended session.
    out += [
        f"{get('mi')} 0 = if {t} mc-sm 1 {t} 1 - {get('calls')} 1.4 * - mc-sm - * else 0 then {put('open')}",
        f"{get('open')} -.87 * .41 - {ix['Hatch0']} mc-wx",
        f"{get('open')} .87 * .41 + {ix['Hatch1']} mc-wx",
        f"{t} 6 / sin-rev .27 * {ix['Glints']} mc-wx",
        f"{t} 4 / mc-frac 12.5 * 17 - {ix['Pulse']} mc-wy",
    ]
    for i, (x, y, _) in enumerate(L.D["marks"]):
        out.extend(
            [
                f"{get('parade')} if {get('mi')} 0 = if",
                f"{bump(t, (3 - i) * 0.4, 2.8, 18 + i * 0.7, 3.9)} {bump(t, 4 + i * 0.55, 1.5, 16, 2)}",
                f"{bump(t, 7, 4, 12, 4)} .4 * else",
                f"{get('mi')} {(i + 1) * 15} = if {bump(t, 0, 2, 6, 2)} {bump(t, 2, 1, 5, 1)} else 0 0 then 0 then else 0 0 0 then",
                f"{n(x)} + {put('px')} {put('lift')} {put('travel')}",
                f"{get('travel')} {n(y + 0.88)} * .88 - {put('py')}",
                f"{get('travel')} 5 * sin-rev .06 * {put('stride')}",
                f"{get('lift')} {[-0.16, -0.12, -0.15, -0.41][i]} * .045 - {put('turn')}",
            ]
        )
        for part in [f"Keeper{i}", f"Arm{i}0", f"Arm{i}1", f"Leg{i}0", f"Leg{i}1"]:
            out.append(f"{get('px')} {ix[part]} mc-wx {get('py')} {ix[part]} mc-wy")
        for j, sign in enumerate((1, -1)):
            out.append(f"{get('stride')} {sign} * {ix[f'Leg{i}{j}']} mc-wa")
            out.append(f"{get('turn')} {ix[f'Arm{i}{j}']} mc-wa")
            if i == 3:
                out.append(
                    f"{t} 2 / cos-rev .041 * .012 + {get('lift')} * {-sign} * {ix[f'Arm{i}{j}']} mc-wb"
                )
        if i < 3:
            a = ix[f"Signal{i}"]
            slide = f"{t} 2 / sin-rev .28 * {get('lift')} * +" if i == 1 else ""
            out.extend(
                [
                    f"{get('px')} {slide} {a} mc-wx",
                    f"{get('py')} {get('turn')} sin-rev .52 * + .23 - {a} mc-wy",
                    f"1.68 {get('turn')} cos-rev .52 * - {a} mc-wz",
                ]
            )
            if i == 2:
                out.append(f"1 {get('lift')} - .105 * {a} mc-wc")
    return out + [";"]


def script(ix, fields):
    who = ix["MondriaanSettings"]
    out = common("Pier Boogie") + C.definitions()
    out += tod.choice_word("mc", who, fields[tod.FIELD]) + tod.seconds_word(
        "mc", "mc-hr mc@ 3600 * mc-mi mc@ 60 * + mc-sc mc@ +"
    )
    out += day_night.sky_forth("mc-sky", "mc", ix, "PierSky", LIGHTS, L.SKY)
    out += camera_words(ix) + cast(ix)

    def setting(label, default):
        return f"{who} {fields[label]} property@ if else drop {default} then"

    out += [
        ": mc-visible > if 1 else 0 then ;",
        ": mc-density",
        f"{setting('Hemisphere fill', 50)} 100 / {L.HEMISPHERE_FILL} mc!",
        f"{setting('Houses', 30)} {put('count')}",
        f"{setting('Window lights', 1)} {put('lit')}",
        f"{setting('Water glints', 1)} {L.GLINTS} mc!",
        f"{setting('Pier lights', 1)} {L.PULSE} mc!",
        f"{setting('Parade', 1)} {put('parade')}",
        f"{setting('Numerals', 0)} {put('labels')}",
        f"{get('labels')} 1 = if 1 else 0 then {L.ROMAN} mc!",
        f"{get('labels')} 2 = {get('hr')} 12 < & if 1 else 0 then {L.EARLY} mc!",
        f"{get('labels')} 2 = {get('hr')} 12 >= & if 1 else 0 then {L.LATE} mc!",
        # March 7 offsets in the four-year cycle beginning in 2000.
        f"INDEXOF_WALL_DAY mc@ 1461 mc-mod {put('day')}",
        " ".join(f"{get('day')} {d} =" for d in (66, 431, 796, 1161)) + " + + +",
        f"if {setting('Seasonal events', 1)} else 0 then {put('birthday')}",
    ]
    for i in range(len(L.D["houses"])):
        out.append(f"{get('count')} {i} mc-visible {L.HOUSES + i} mc!")
        if i < 4:
            out.append(f"{get('birthday')} {L.HOUSES + i} mc@ * {L.BIRTHDAY + i} mc!")
        delay = i * 5 % 8 * 450
        out.append(
            f"{get('s')} {63000 + delay} >= {get('s')} {19800 + delay} < + if {L.HOUSES + i} mc@ {get('lit')} * else 0 then {L.WINDOWS + i} mc!"
        )
    out += [
        ";",
        ": mc-tick",
        f"INDEXOF_WALL_SECOND mc@ {put('sc')} INDEXOF_WALL_MINUTE mc@ {put('mi')} INDEXOF_WALL_HOUR mc@ {put('hr')}",
        "mc-sky mc-density mc-show",
        f"{L.VIEW_MAILBOX} mc@ {put('v')}",
        f"{get('v')} 0 = if {setting('Camera motion', 0)} if mc-front else mc-cam then then",
        f"{get('v')} 1 = if mc-front then",
    ]
    out.extend(f"{get('v')} {k + 2} = if mc-view{k} then" for k in range(len(L.REVIEW)))
    return "\n".join(out + [";", "mc-tick", ""])
