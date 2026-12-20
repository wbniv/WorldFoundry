"""Compile camera, settings, wall-clock choreography and sky to zForth."""

from __future__ import annotations

import layout as L
import timeline as tl
from forth import CELL0, Cells, common, n
import time_of_day as tod
import day_night

CELLS = "hr mi sc now count lit labels parade calls beat uu u2 tq hold gg v s f w phase".split()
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


LIGHTS = (
    ("Sun", (0.18, 0.2, 0.27), (0.41, 0.41, 0.39), (0.21, 0.09, 0.02)),
    ("Ambient", (0.24, 0.27, 0.36), (0.68, 0.68, 0.68), (0.05, 0.02, 0)),
)
ACTORS = ["Camera", "LookAt", "cs_main", "HandHour", "HandMinute", "Bird", "Dragon"]


def script(ix, fields):
    who = ix["BruegelSettings"]

    def setting(label, default=1):
        return f"{who} {fields[label]} property@ if else drop {default} then"

    out = common("Winter on the Ice") + C.definitions()
    out += tod.choice_word("mc", who, fields[tod.FIELD]) + tod.seconds_word(
        "mc", "mc-hr mc@ 3600 * mc-mi mc@ 60 * + mc-sc mc@ +"
    )
    out += day_night.sky_forth("mc-sky", "mc", ix, "WinterSky", LIGHTS, L.SKY)
    out += camera_words(ix) + motion(ix)
    out += [
        ": mc-density",
        f"{setting('Houses', 10)} {put('count')}",
        f"{setting('Window lights')} {put('lit')}",
        f"{setting('Parade')} {put('parade')}",
        f"{setting('Numerals', 0)} {put('labels')}",
        f"{get('labels')} 1 = if 1 else 0 then {L.ROMAN} mc!",
        f"{get('labels')} 2 = {get('hr')} 12 < & if 1 else 0 then {L.EARLY} mc!",
        f"{get('labels')} 2 = {get('hr')} 12 >= & if 1 else 0 then {L.LATE} mc!",
        f"{setting('Skaters')} {L.SKATERS} mc!",
        f"{setting('Dragon')} {L.DRAGON} mc!",
        f"{setting('Birds')} {L.BIRDS} mc!",
        f"{setting('Background')} {L.BACKGROUND} mc!",
    ]
    for i in range(len(L.SITES)):
        out.append(f"{get('count')} {i} > if 1 else 0 then {L.HOUSES + i} mc!")
        out.append(
            f"{get('f')} {n(0.28 + i * 0.049)} < if {L.HOUSES + i} mc@ {get('lit')} * else 0 then {L.WINDOWS + i} mc!"
        )
    out += [
        ";",
        ": mc-tick",
        f"INDEXOF_WALL_SECOND mc@ {put('sc')} INDEXOF_WALL_MINUTE mc@ {put('mi')} INDEXOF_WALL_HOUR mc@ {put('hr')}",
        f"{get('hr')} 3600 * {get('mi')} 60 * + {get('sc')} + {put('now')}",
        "mc-sky mc-density mc-motion mc-show",
        f"{L.VIEW_MAILBOX} mc@ {put('v')}",
        f"{get('v')} 0 = if {setting('Camera motion', 0)} if mc-front else mc-cam then then",
        f"{get('v')} 1 = if mc-front then",
    ]
    out.extend(f"{get('v')} {k + 2} = if mc-view{k} then" for k in range(len(L.REVIEW)))
    return "\n".join(out + [";", "mc-tick", ""])


def motion(ix):
    now, phase = get("now"), get("phase")
    t, mi, hr = get("sc"), get("mi"), get("hr")
    # Morph reads all ten channels synchronously. Reuse one block. The neutral
    # pose is frame zero; the next five weights form triangular interpolation.
    out = [": mc-pose ( cycle actor -- ) swap mc-frac 6 *"]
    for i in range(1, 6):
        out.append(f"dup {i} - dup negate max 1 swap - 0 max {549 + i} mc!")
    out += [
        "drop >r 550 10 7 r> deform-block drop ;",
        ": mc-motion",
        "0 555 mc! 1 559 mc!",
        f"{get('f')} .65 * .35 + dup 556 mc! dup 557 mc! 558 mc!",
        f"{L.DRAGON} mc@ if",
        # Cross from right to left. The jump back happens outside all camera frusta.
        f"{now} 40 + 80 mc-mod 40 - {put('phase')}",
        f"{phase} -3.85 * {ix['Dragon']} mc-wx",
        f"{phase} 80 / sin-rev -17 * 43 + {ix['Dragon']} mc-wy",
        f"{phase} 80 / cos-rev .06 * -.25 + {ix['Dragon']} mc-wc",
        f"{phase} 16 / cos-rev .125 * {ix['Dragon']} mc-wb",
        f"{phase} 32 / sin-rev 3 * 23 + {now} 2 / cos-rev .28 * + {ix['Dragon']} mc-wz",
        f"{phase} 8 mc-mod 4 min .5 * {ix['Dragon']} mc-pose then",
        f"{L.SKATERS} mc@ if",
    ]
    # Oscillating edge angle approximates the tangent to the long arcs.
    for i in range(20):
        lane, j = divmod(i, 4)
        x, y, a, b, period = L.LANES[lane]
        actor = ix[f"Skate{i}"]
        if j == 2:
            a, b = a - 1.31, b - 1.31
        u = [0, 0.25, 0.25, 0.7][j] + lane * 0.14
        out += [
            f"{now} {period} / {n(u)} + {put('phase')}",
            f"{phase} cos-rev {a} * {x} + {actor} mc-wx",
            f"{phase} sin-rev {n(b)} * {y} + {actor} mc-wy",
            f"{phase} .25 + {phase} 2 * sin-rev .084 * + mc-frac {actor} mc-wc",
            f"{phase} {12 + 2 * j} * {actor} mc-pose",
        ]
    # One pass every three seconds. The stick blade meets the ball at each end.
    out += [
        f"{now} 6 / mc-frac {put('phase')}",
        f"{phase} .5 < if {phase} 4 * 1 - else 3 {phase} 4 * - then 2.36 * 8 - {ix['Ball']} mc-wx",
    ]
    for i in range(2):
        actor = ix[f"Player{i}"]
        out += [
            f"{phase} cos-rev .32 * {i * 8 - 12} + {actor} mc-wx",
            f"{i * 0.5} {actor} mc-wc",
            f"{phase} 3 * {0.75 - i * 0.5} + {actor} mc-pose",
        ]
    out += ["then", f"{L.BIRDS} mc@ if"]
    for i in range(10):
        actor = ix[f"Perch{i}"]
        if i == 2:
            # Flutter to the twig, fold the wings for two seconds, then return.
            out += [
                f"{now} 12 mc-mod {put('phase')}",
                f"{phase} mc-sm {phase} 3 - mc-sm - {put('s')}",
                f"{get('s')} 1.1 * 9.5 + {actor} mc-wx",
                f"{get('s')} -16.35 + {actor} mc-wy",
                f"{get('s')} 1.59 * .46 + {get('s')} .5 * sin-rev .52 * + {actor} mc-wz",
                f"{phase} 1 min {phase} 3 - 0 max 1 min + 4 * {actor} mc-pose",
            ]
            continue
        out += [
            f"{now} {4 + i % 5} / {n(i * 0.19)} + {actor} mc-pose",
            f"{now} {12 + i} / sin-rev .08 * {i % 2 * 0.5} + {actor} mc-wc",
        ]
        if i >= 2:
            out.append(
                f"{now} {i} + 12 mc-mod 1 - 0 max 1 min .5 * sin-rev .17 * .46 + {actor} mc-wz"
            )
    for i in range(5):
        actor = ix[f"Fly{i}"]
        out += [
            f"{now} {30 + i * 6} / {n(i * 0.17)} + {put('phase')}",
            f"{phase} cos-rev 39 * 6 - {actor} mc-wx",
            f"{phase} sin-rev 25 * 29 + {actor} mc-wy",
            f"{phase} 2 * sin-rev 2 * {13 + i} + {actor} mc-wz",
            f"{phase} .25 + mc-frac {actor} mc-wc",
            f"{now} {2.5 + i * 0.125} * {actor} mc-pose",
        ]
    out += ["then", f"{L.BACKGROUND} mc@ if", f"{now} 36 / mc-frac {ix['Mill']} mc-wb"]
    for i in range(2):
        actor = ix[f"Walker{i}"]
        out += [
            f"{now} 60 / {i * 0.5} + {put('phase')}",
            f"{phase} cos-rev 8 * 10 - {actor} mc-wx",
            f"{phase} sin-rev 0 > if .5 else 0 then {actor} mc-wc",
            f"{now} .75 * {actor} mc-pose",
        ]
    for i in range(5):
        actor = ix[f"Smoke{i}"]
        out += [
            f"{now} 12 / {i * 0.2} + mc-frac {put('phase')}",
            f"{phase} 4 * 14.1 - {actor} mc-wx",
            f"{phase} 7 * 7 + {actor} mc-wz",
            f"{phase} .5 * sin-rev .01 max dup INDEXOF_X_SCALE {actor} write-actor-mailbox dup INDEXOF_Y_SCALE {actor} write-actor-mailbox INDEXOF_Z_SCALE {actor} write-actor-mailbox",
        ]
    out += [
        "then ;",
        ": mc-show",
        f"{mi} {t} 60 / + 60 / {ix['HandMinute']} mc-wb",
        f"{hr} 12 mc-mod {mi} 60 / + {t} 3600 / + 12 / {ix['HandHour']} mc-wb",
        f"{hr} 11 + 12 mc-mod 1 + {put('calls')}",
        f"{t} 1 - 1.4 / {put('beat')}",
        f"{mi} 0 = {t} 1 >= & {get('beat')} {get('calls')} < & if {get('parade')} else 0 then {L.BIRD} mc!",
        f"{get('beat')} {ix['Bird']} mc-pose",
        f"{mi} 15 mc-mod 0 = {t} {mi} 0 = if 24 else 8 then < & if {get('parade')} {L.SKATERS} mc@ * else 0 then {L.PARADE} mc!",
        f"{L.PARADE} mc@ if",
    ]
    for i in range(4):
        actor = ix[f"Troupe{i}"]
        out += [
            f"{t} {mi} 0 = if 24 else 8 then / {put('phase')}",
            f"{phase} 19 * {15.8 + i * 1.45} - {actor} mc-wx",
            f"{phase} sin-rev .35 * 8.65 + {actor} mc-wy",
            f"{t} .875 * {i * 0.2} + {actor} mc-pose",
        ]
    return out + ["then ;"]
