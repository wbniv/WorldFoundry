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
    "spark",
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

# Preserve the shared sunrise and dusk curves while leaving more headroom
# in the day highlights and enough moonlight on the four faces.
LIGHTS = (
    ("Sun", (0.25, 0.28, 0.42), (0.54, 0.52, 0.48), (0.12, 0.04, 0)),
    ("Ambient", (0.41, 0.43, 0.59), (0.59, 0.58, 0.60), (0.05, 0.01, 0)),
)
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
    # The shutters lead the first call and follow the final one. No event
    # queue is needed after a jump across midnight or a suspended session.
    out += [
        f"{get('mi')} 0 = if {t} mc-sm 1 {t} 1 - {get('calls')} 1.4 * - mc-sm - * else 0 then {put('open')}",
        f"{get('open')} -.57 * 4.71 + {ix['Hatch0']} mc-wx",
        f"{get('open')} .57 * 5.29 + {ix['Hatch1']} mc-wx",
        f"{get('mi')} 0 = {t} 8 >= & {t} 18 < & if 1 else 0 then 541 mc!",
        f"{t} 8 - 10 / mc-sm {put('spark')}",
        f"{get('spark')} 3.88 * 2.54 - {ix['Star']} mc-wx",
        f"{get('spark')} 1.5 * sin-rev .18 * 2.08 + {ix['Star']} mc-wz",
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
                f"{get('mi')} 0 = if {get('lift')} {n((i - 1.5) * (1.08 - 2.6))} * + then {put('px')}",
                f"{get('travel')} {n(v - y + 0.4)} * {n(y - 0.4)} + {put('py')}",
                # The steps reverse on return. Both feet come to rest at the marks.
                f"{get('travel')} {5 + i} * sin-rev .072 * {get('lift')} 2 * sin-rev .029 * + {put('stride')}",
                f"{get('lift')} -.39 * -.06 + {put('turn')}",
            ]
        )
        for part in (painter, arm, ix[f"Leg{i}0"], ix[f"Leg{i}1"]):
            out += [f"{get('px')} {part} mc-wx {get('py')} {part} mc-wy"]
        out += [
            f"{get('stride')} dup {ix[f'Leg{i}0']} mc-wa -1 * {ix[f'Leg{i}1']} mc-wa",
            f"{get('turn')} {arm} mc-wa",
            f"{get('px')} {panel} mc-wx",
            # Arc centred at the shoulder. The hand grips the bottom rail.
            f"{get('py')} {get('turn')} sin-rev .59 * + .096 - {panel} mc-wy",
            f"1.14 {get('turn')} cos-rev .59 * - {panel} mc-wz",
        ]
    return out + [";"]


def script(ix, fields):
    who = ix["MidnightPaintersSettings"]
    out = common("The Midnight Painters") + C.definitions()
    out += tod.choice_word("mc", who, fields[tod.FIELD]) + tod.seconds_word(
        "mc", "mc-hr mc@ 3600 * mc-mi mc@ 60 * + mc-sc mc@ +"
    )
    out += camera_words(ix) + cast(ix)

    def setting(label, default):
        return f"{who} {fields[label]} property@ if else drop {default} then"

    night, day, stars, oil = L.SKY
    # Mailboxes 573..575 are the SKYI hour, strength and night-star weight.
    # The engine writes capability 576 once. A prelit backend leaves it zero.
    out += [
        ": mc-sky",
        "mc-look-sod mc-s mc!",
        f"mc-s mc@ {day_night.DAWN:g} - 3600 / mc-sm 1 mc-s mc@ {day_night.DUSK:g} - 3600 / mc-sm - * mc-f mc!",
        "mc-f mc@ 1 mc-f mc@ - * 4 * mc-w mc!",
        "mc-s mc@ 3600 / 573 mc!",
        f"{setting('Sky relief', 95)} 100 / 574 mc!",
        "1 mc-s mc@ 18000 - 1800 / mc-sm - mc-s mc@ 66600 - 1800 / mc-sm +",
        f"{setting('Night stars', 1)} * 575 mc!",
        f"{setting('Surface relief', 100)} 100 / 578 mc!",
        f"576 mc@ {setting('Painted sky', 1)} * {oil} mc!",
        f"{oil} mc@ if 0 {night} mc! 0 {day} mc! 0 {stars} mc! else",
        f"mc-f mc@ .999 < if 1 else 0 then {night} mc!",
        f"mc-f mc@ .001 > if 1 else 0 then {day} mc!",
        f"575 mc@ 0 > if 1 else 0 then {stars} mc!",
        f"mc-f mc@ 3051 {ix['PaintSkyDay']} write-actor-mailbox",
        f"575 mc@ 3051 {ix['PaintSkyStars']} write-actor-mailbox then",
    ]
    for actor, dark, bright, warm in LIGHTS:
        for cell, a, b, c in zip(day_night.RGB, dark, bright, warm):
            out.append(
                f"{a} mc-f mc@ {b - a:.4f} * + mc-w mc@ {c} * + {cell} {ix[actor]} write-actor-mailbox"
            )
    out.append(";")

    out += [": mc-visible > if 1 else 0 then ;", ": mc-density"]
    for label, count, start, default in [
        ("Cypresses", len(L.D.cypresses), L.TREES, L.D.settings["Cypresses"]["default"]),
        ("Houses", len(L.D.houses), L.HOUSES, L.D.settings["Houses"]["default"]),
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
        # Three complete sweeps per minute, continuous across the wall-clock rollover.
        f"{setting('Sun bearing', 58)} {setting('Sweep light', 0)} if "
        f"{get('sc')} 20 / sin-rev 65 * + then 360 / mc-frac {ix['Sun']} mc-wc",
        f"{L.VIEW_MAILBOX} mc@ {put('v')}",
        f"{get('v')} 0 = if {setting('Camera motion', 0)} if mc-front else mc-cam then then",
        f"{get('v')} 1 = if mc-front then",
    ]
    out.extend(f"{get('v')} {k + 2} = if mc-view{k} then" for k in range(len(L.REVIEW)))
    return "\n".join(out + [";", "mc-tick", ""])
