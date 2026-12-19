"""Compile camera, settings, wall-clock choreography and sky to zForth."""

from __future__ import annotations

import layout as L
import timeline as tl
from forth import CELL0, Cells, common, n

CELLS = [
    "t",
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

ACTORS = ["Camera", "LookAt", "cs_main", "HandMinute", "HandHour", "Owl"]


def cast(ix):
    t = get("sc")
    out = [
        ": mc-show",
        f"{get('mi')} {t} 60 / + 60 / {ix['HandMinute']} mc-wb",
        f"{get('hr')} 12 mc-mod {get('mi')} 60 / + {t} 3600 / + 12 / {ix['HandHour']} mc-wb",
        f"{get('hr')} 11 + 12 mc-mod 1 + {put('calls')}",
        f"{t} 1 - 1.4 / {put('beat')}",
        f"{get('mi')} 0 = {t} 1 >= & {get('beat')} {get('calls')} < & if 1 else 0 then 540 mc!",
        f"{bump(get('beat') + ' mc-frac', 0, 0.35, 0.42, 0.45)} .18 * 6.43 + {ix['Owl']} mc-wz",
    ]
    for i, ((x, y), (u, v)) in enumerate(zip(L.D.bays, L.D.marks)):
        arm = ix[f"Arms{i}"]
        painter, panel = ix[f"Painter{i}"], ix[f"Panel{i}"]
        out.extend(
            [
                f"{get('mi')} 0 = if {bump(t, 0, 5, 19, 5)} {bump(t, 5, 3, 18, 1)} else",
                f"{get('mi')} {(i + 1) * 15} = if {bump(t, 0, 2.6, 5.4, 2.6)} {bump(t, 2.6, 1, 4.4, 1)} else 0 0 then then",
                f"{put('lift')} {put('travel')}",
                f"{get('travel')} {n(u - x)} * {n(x)} +",
                f"{get('mi')} 0 = if {get('lift')} {n((i - 1.5) * (1.08 - 2.6))} * + then dup {painter} mc-wx dup {arm} mc-wx {panel} mc-wx",
                f"{get('travel')} {n(v - y + 0.4)} * {n(y - 0.4)} + dup {painter} mc-wy dup {arm} mc-wy .32 - {panel} mc-wy",
                f"{get('lift')} 1.18 * .55 + {panel} mc-wz",
                f"{get('lift')} -.39 * -.06 + {arm} mc-wa",
            ]
        )
    return out + [";"]


def script(ix, fields):
    who = ix["MidnightPaintersSettings"]
    out = common("The Midnight Painters") + C.definitions()
    out += tod.choice_word("mc", who, fields[tod.FIELD]) + tod.seconds_word(
        "mc", "mc-hr mc@ 3600 * mc-mi mc@ 60 * + mc-sc mc@ +"
    )
    out += day_night.sky_forth(
        "mc-sky", "mc", ix, "PaintSky", day_night.LIGHTS_DUTCH, L.SKY
    )
    out += camera_words(ix) + cast(ix)

    def setting(label, default):
        return f"{who} {fields[label]} property@ if else drop {default} then"

    out += [": mc-visible > if 1 else 0 then ;", ": mc-density"]
    for label, count, start, default in [
        ("Cypresses", 96, L.TREES, 64),
        ("Houses", 24, L.HOUSES, 12),
        ("Haystacks", 2, L.WHEAT, 2),
    ]:
        out.append(setting(label, default))
        out.extend(f"dup {i} mc-visible {start + i} mc!" for i in range(count))
        out.append("drop")
    out += [
        ";",
        ": mc-tick",
        f"INDEXOF_WALL_SECOND mc@ {put('sc')} INDEXOF_WALL_MINUTE mc@ {put('mi')} INDEXOF_WALL_HOUR mc@ {put('hr')}",
        "mc-density mc-show mc-sky",
        f"{L.VIEW_MAILBOX} mc@ {put('v')}",
        f"{get('v')} 0 = if {setting('Camera motion', 0)} if mc-front else mc-cam then then",
        f"{get('v')} 1 = if mc-front then",
    ]
    out.extend(f"{get('v')} {k + 2} = if mc-view{k} then" for k in range(len(L.REVIEW)))
    return "\n".join(out + [";", "mc-tick", ""])
