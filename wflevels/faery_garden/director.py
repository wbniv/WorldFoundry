"""Compile camera, settings, wall-clock choreography and sky to zForth."""

from __future__ import annotations

import layout as L
import planting
import timeline as tl
from forth import CELL0, Cells, common, n
import time_of_day as tod
import day_night

CELLS = "hr mi sc now count lit labels parade calls beat uu u2 tq hold gg v s f w phase residents fly jobs x y z yaw lift clock u windows".split()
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

    def move(k):
        if k < 3:
            return f"dup {200 + k} mc! dup {cam} mc-w{'xyz'[k]} {shot} mc-w{'xyz'[k]}"
        return f"dup {201 + k} mc! {look} mc-w{'xyz'[k - 3]}"

    def write(k):
        return f"eye{k}"

    def pose(name, values):
        return (
            f": mc-{name} "
            + " ".join(f"{n(v)} {write(k)}" for k, v in enumerate(values))
            + " ;"
        )

    out = [f": eye{k} {move(k)} ;" for k in range(6)]
    out.append(pose("front", L.FRONT))
    out += [pose(f"view{k}", p) for k, p in enumerate(L.REVIEW.values())]
    for route, name in [(L.JOURNEY, "pond"), (L.WALK, "walk")]:
        out += route_words(route, name, write)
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
    # Cut to the actors rather than interpolating through cottages. Keep
    # the tour on wall time so leaving the shot needs no saved camera state.
    out += [
        f"  {L.BENCH_MAILBOX} mc@ {get('residents')} 1 > * {get('jobs')} * {get('fly')} *",
        f"  {get('phase')} {L.HANDOFF_START} >= * {get('phase')} {L.HANDOFF_END} < * if",
        f"  {get('phase')} {L.HANDOFF_START} - {L.HANDOFF_END - L.HANDOFF_START} / mc-sm {put('u2')}",
    ]
    for k, (a, b) in enumerate(zip(L.HANDOFF_WIDE, L.HANDOFF_TIGHT)):
        out.append(f"  {get('u2')} {n(b - a)} * {n(a)} + {write(k)}")
    out.append("else 203 mc@ 2 = if mc-walk else mc-pond then then then ;")
    return out


def route_words(route, name, write):
    tau = tl.knots(route)
    out = []
    legs = len(route)
    for i in range(legs):
        out.append(
            f": mc-{name}{i} {get('uu')} {n(tau[i])} - {n(tau[i + 1] - tau[i])} / {put('u2')}"
        )
        for k, (a, b, c, d) in enumerate(tl.coefficients(i, route)):
            u = get("u2")
            out.append(
                f"  {u} {n(a)} * {n(b)} + {u} * {n(c)} + {u} * {n(d)} + {write(k)}"
            )
        out.append(" ;")
    out.append(f": mc-{name}")
    for i in range(legs - 1):
        out.append(f"  {get('uu')} {n(tau[i + 1])} < if mc-{name}{i} else")
    out.append(f"  mc-{name}{legs - 1} " + "then " * (legs - 1))
    return out + [";"]


def spill_words(ix):
    # 210..225 squared distances to lit thresholds in front of the camera.
    # Select a ninth source to fade both sides of the cutoff continuously.
    first = ix["PorchLight0"]
    assert all(ix[f"PorchLight{i}"] == first + i for i in range(16))
    out = [
        ": mc-sq dup * ;",
        f"""
    : mc-spill
    16 0 do 0 INDEXOF_POINT_POWER_SCALE {first} i + write-actor-mailbox loop
    {get('windows')} 536 mc@ * if
    204 mc@ 200 mc@ - 207 mc!
    205 mc@ 201 mc@ - 208 mc!
    206 mc@ 202 mc@ - 209 mc!
    16 0 do
      99999 i 210 + mc!
      i 430 + mc@ if
        INDEXOF_X_POS {first} i + read-actor-mailbox 200 mc@ - 254 mc!
        INDEXOF_Y_POS {first} i + read-actor-mailbox 201 mc@ - 255 mc!
        INDEXOF_Z_POS {first} i + read-actor-mailbox 202 mc@ - 256 mc!
        254 mc@ 207 mc@ * 255 mc@ 208 mc@ * + 256 mc@ 209 mc@ * + 0 > if
          254 mc@ mc-sq 255 mc@ mc-sq + 256 mc@ mc-sq + i 210 + mc!
        then
      then
    loop
    9 0 do
      100000 250 mc!
      16 0 do
        i 210 + mc@ 250 mc@ < if
          i 210 + mc@ 250 mc! i 251 mc!
        then
      loop
      100001 251 mc@ 210 + mc!
      251 mc@ i 260 + mc! 250 mc@ i 270 + mc!
    loop
    8 0 do
      278 mc@ i 270 + mc@ - 36 / mc-sm
      i 260 + mc@ 430 + mc@ * mc-night-factor *
      INDEXOF_POINT_POWER_SCALE i 260 + mc@ {first} + write-actor-mailbox
    loop then ;
    """,
    ]
    return out


LIGHTS = (
    ("Sun", (0.18, 0.2, 0.27), (0.41, 0.41, 0.39), (0.21, 0.09, 0.02)),
    ("Ambient", (0.24, 0.27, 0.36), (0.68, 0.68, 0.68), (0.05, 0.02, 0)),
)
ACTORS = ["Camera", "LookAt", "cs_main", "HandHour", "HandMinute", "Faery0", "Tool0"]


def script(ix, fields, sites=None):
    who = ix["FaerySettings"]

    def setting(label, default=1):
        return f"{who} {fields[label]} property@ if else drop {default} then"

    out = common("Færy Garden") + C.definitions()
    out += tod.choice_word("mc", who, fields[tod.FIELD]) + tod.seconds_word(
        "mc", "mc-hr mc@ 3600 * mc-mi mc@ 60 * + mc-sc mc@ +"
    )
    out += day_night.sky_forth("mc-sky", "mc", ix, "GardenSky", LIGHTS, L.SKY)
    out += planting.words(ix, setting, planting.beds() if sites is None else sites)
    # Share the clock fade, while the renderer applies Emission only to luminous slots.
    out.append(f": mc-night-factor 1 {get('f')} - dup * ;")
    out += camera_words(ix) + motion(ix) + spill_words(ix)
    out += [
        ": mc-density",
        f"{setting('Dial markers')} dup 540 mc! 1 swap - 541 mc!",
        f"{setting('Clock surround')} dup 542 mc! 1 swap - 543 mc!",
        f"{setting('Houses', 12)} {put('count')}",
        f"{setting('Window lights')} {put('lit')}",
        f"{setting('Hour flowers')} {put('parade')}",
        f"{setting('Numerals', 0)} {put('labels')}",
        f"{get('labels')} 1 = if 1 else 0 then {L.ROMAN} mc!",
        f"{get('labels')} 2 = {get('hr')} 12 < & if 1 else 0 then {L.EARLY} mc!",
        f"{get('labels')} 2 = {get('hr')} 12 >= & if 1 else 0 then {L.LATE} mc!",
        f"{setting('Residents', len(L.RESIDENTS))} {put('residents')}",
        f"{setting('Flight')} {put('fly')}",
        f"{setting('Daily activities')} {put('jobs')}",
        f"{setting('Fireflies')} {get('f')} .6 < if 1 else 0 then * {L.FIREFLIES} mc!",
        f"{setting('Water')} {L.WATER} mc!",
        f"{setting('Split riverbanks', 0)} dup {L.SPLIT_BANKS} mc! 1 swap - {L.WHOLE_BANKS} mc!",
        f"{setting('Split old oak', 0)} dup {L.SPLIT_OAK} mc! 1 swap - {L.WHOLE_OAK} mc!",
        f"{setting('Foliage')} {L.FOLIAGE} mc!",
    ]
    wick = ix["WickLight"]
    out += [
        f"{setting('Cottage spill')} 536 mc!",
        f"{setting('Lantern light')} 589 mc!",
        f"{setting('Lantern shadow')} INDEXOF_POINT_SHADOW {wick} write-actor-mailbox",
        "mc-night-factor INDEXOF_SCENE_EMISSION mc!",
        # Count the lit windows. Twilight, overrides and hidden houses
        # must agree with the gates that control the visible window meshes.
        "0",
    ]
    for i, (x, y, width, _) in enumerate(L.SITES):
        out.append(f"{get('count')} {i} > if 1 else 0 then {L.HOUSES + i} mc!")
        out.append(
            f"{get('f')} {n(0.28 + (i % 8) * 0.049)} < if {L.HOUSES + i} mc@ {get('lit')} * else 0 then dup {L.WINDOWS + i} mc! +"
        )
    out += [
        put("windows"),
        ";",
        ": mc-tick",
        f"INDEXOF_WALL_SECOND mc@ {put('sc')} INDEXOF_WALL_MINUTE mc@ {put('mi')} INDEXOF_WALL_HOUR mc@ {put('hr')}",
        f"{get('hr')} 3600 * {get('mi')} 60 * + {get('sc')} + {put('now')}",
        "mc-sky mc-density garden-tick mc-motion mc-show",
        f"{L.VIEW_MAILBOX} mc@ {put('v')}",
        f"{get('v')} 0 = if {setting('Camera motion', 2)} dup 203 mc! 1 = if mc-front else mc-cam then then",
        f"{get('v')} 1 = if mc-front then",
    ]
    out.extend(f"{get('v')} {k + 2} = if mc-view{k} then" for k in range(len(L.REVIEW)))
    return "\n".join(out + ["mc-spill ;", "mc-tick", ""])


def lantern_round():
    # Absolute time makes a seek, resumed dream and fresh load agree. Blend
    # with the normal errand at both ends of the special minute.
    # second, position, yaw (turns), wing lift
    route = [
        (0, -9, 3, 0.47, 0, 0),
        (7, -8, 2, 1.2, 0.05, 0.85),
        (16, 2, 5, 4.7, 0.14, 1),
        (22, 6.6, 12, 2.1, -0.1, 0.86),
        (26, 7, 9, 0.23, -0.25, 0.42),
        (33, 7.4, 1, 0.35, -0.25, 0.58),
        (38, 5, -2, 1, -0.45, 0.86),
        (45, -5.21, 4.2, 3.25, -0.5, 0),
        (49, -5.21, 4.2, 3.25, -0.5, 0),
        (57, -9.5, 3.8, 5, -0.5, 0),
        (60, -9.5, 3.8, 5, -0.5, 0),
    ]
    out = [
        f"{get('now')} 64680 - {put('s')}",
        f"{get('s')} -5 >= {get('s')} 65 < & {get('fly')} {get('jobs')} * * if",
        f"{get('s')} 5 + 5 / mc-sm {get('s')} 60 - 5 / mc-sm - {put('w')}",
    ]
    for a, b in zip(route, route[1:]):
        out += [
            f"{get('s')} {b[0]} < if",
            f"{get('s')} {a[0]} - {b[0] - a[0]} / mc-sm {put('u')}",
        ]
        for key, start, end in zip(("x", "y", "z", "yaw", "lift"), a[1:], b[1:]):
            out.append(
                f"{get('u')} {n(end - start)} * {n(start)} + {get(key)} - {get('w')} * {get(key)} + {put(key)}"
            )
        out.append("else")
    # Hold the ledge during the blend back to the normal route.
    for key, value in zip(("x", "y", "z", "yaw", "lift"), route[-1][1:]):
        out.append(f"{value} {get(key)} - {get('w')} * {get(key)} + {put(key)}")
    return out + ["then " * len(route)]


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
        f"{get('fly')} if {now} else 0 then {put('clock')}",
        f"{get('clock')} 120 mc-mod {put('phase')}",
        f"{now} 64726 >= {get('hr')} 6 < + if 1 else 0 then {get('lit')} * {L.PORCH} mc!",
        f"{get('jobs')} {get('hr')} 8 >= * {get('hr')} 18 < * {L.LINEN} mc!",
        f"{now} 20 / sin-rev .6 * 7 + {ix['Boat']} mc-wx",
        f"{now} 4 / cos-rev .06 * {ix['Boat']} mc-wz",
    ]
    # Duration, origin and destination on each independent errand. The
    # collector and gardener share a trip clock for their handoff.
    for i, (_, _, _, wing_style) in enumerate(L.RESIDENTS):
        actor, prop = ix[f"Faery{i}"], ix[f"Tool{i}"]
        resident = L.RESIDENT + i
        out += [
            f"{get('residents')} {i} > if 1 else 0 then {resident} mc!",
            f"{resident} mc@ {get('jobs')} * {L.TOOL + i} mc!",
            f"{resident} mc@ if",
        ]
        if i < 2:
            # Approach the workbench from opposite sides, pause and return.
            out += [f"{phase} 24 - 20 / mc-sm {phase} 79 - 19 / mc-sm - {put('u')}"]
            if i == 0:
                out += [
                    f"{phase} 15 / mc-sm {phase} 22 - 8 / mc-sm - {put('s')}",
                    f"-9 {get('u')} 6.22 * + {get('s')} 1.6 * + {put('x')}",
                    f"3 {get('u')} 8 * - {get('s')} 9 * - {put('y')}",
                    f".47 {get('u')} .72 * + {get('s')} 3.3 * + {put('z')}",
                    f"{phase} 15 / mc-sm .5 * sin-rev {get('u')} .5 * sin-rev + 1 min {put('lift')}",
                    f"{phase} 79 - 3 / mc-sm {phase} 104 - 4 / mc-sm - .5 * {put('yaw')}",
                ]
            else:
                out += [
                    f"1.6 {get('u')} 3.22 * - {put('x')}",
                    f"5 {get('u')} 10 * - {put('y')}",
                    f".47 {get('u')} .72 * + {put('z')}",
                    f"{get('u')} .5 * sin-rev {put('lift')}",
                    f".5 {phase} 79 - 3 / mc-sm .5 * - {phase} 105 - 4 / mc-sm .5 * + {put('yaw')}",
                    f"{phase} 44 < {phase} 79 >= + if 1 else 0 then {L.TOOL + i} mc@ * {L.TOOL + i} mc!",
                ]
        else:
            period, delay, a, b, arc = [
                (48, 9, (-0.5, 14, 0.5), (-16, 1, 1.5), 2.5),
                (60, 29, (3, -9, 0.15), (-2, 1.6, 4.43), 2.9),
                (80, 19, (-6, 4, 2.9), (11, 3, 0.5), 5.3),
            ][i - 2]
            out += [
                f"{get('clock')} {delay} + {period} mc-mod {period} / {put('s')}",
                f"{get('s')} .38 / mc-sm {get('s')} .5 - .38 / mc-sm - {put('u')}",
                f"{get('u')} .5 * sin-rev {put('lift')}",
                f"{get('s')} .4 - .09 / mc-sm {get('s')} .9 - .09 / mc-sm - .5 * {' .5 +' if b[0] < a[0] else ''} {put('yaw')}",
            ]
            for name, start, end in zip("xyz", a, b):
                out += [f"{get('u')} {n(end - start)} * {n(start)} + {put(name)}"]
            if i == 3:
                out.append(
                    f"{get('u')} .97 < if {L.TOOL + i} mc@ else 0 then {L.TOOL + i} mc!"
                )
            if i == 2:
                # Bend the route around the tree roots, clear of the hands.
                out.append(f"{get('y')} {get('lift')} 10 * - {put('y')}")
            if i == L.LANTERN_KEEPER:
                # At dusk the keeper ducks beneath the middle of the arch.
                out += [
                    f"{get('hr')} 17 >= if",
                    f"{get('u')} .55 - .22 / mc-sm {get('u')} .77 - .23 / mc-sm - {put('w')}",
                    f"{get('w')} 10 * 4 + {put('y')}",
                    f"{get('u')} .53 - .14 / mc-sm {get('u')} .79 - .14 / mc-sm - {put('w')}",
                    f"1 {get('w')} - {get('lift')} * {put('lift')}",
                    f"1 {get('w')} - {get('z')} * {get('w')} .22 * + {put('z')} then",
                ]
        arc = 4.3 if i < 2 else arc
        out += [
            f"{get('lift')} {n(arc)} * {get('z')} + {put('z')}",
            *(lantern_round() if i == L.LANTERN_KEEPER else []),
            f"{get('x')} {actor} mc-wx {get('y')} {actor} mc-wy {get('z')} {actor} mc-wz",
            f"{get('yaw')} {actor} mc-wc",
            f"{get('lift')} .052 * {actor} mc-wb",
            f"{get('clock')} 10 mc-mod {n(2.1 + wing_style * 0.1)} * sin-rev .16 * .50 + {get('lift')} .17 / 1 min * {actor} mc-pose",
            f"{get('lift')} .44 * .58 + {put('w')}",
            f"{get('x')} {get('yaw')} cos-rev {get('w')} * + {prop} mc-wx",
            f"{get('y')} {get('yaw')} sin-rev {get('w')} * + {prop} mc-wy",
            f"{get('z')} 1.38 + {get('lift')} .18 * - {prop} mc-wz",
            f"{get('yaw')} {prop} mc-wc",
        ]
        if i < 2:
            out += [
                f"{phase} 45 >= {phase} 78 < & if",
                f"{phase} 48 - 6 / mc-sm {phase} 68 - 7 / mc-sm - {get('residents')} 1 > if 1 else 0 then * {get('jobs')} * {put('s')}",
                f"1 {get('s')} 6 / - {actor} mc-pose then",
            ]
        if i == 0:
            out += [
                f"{phase} 45 >= {phase} 78 < & if",
                f"{get('s')} .39 * 2.2 - {prop} mc-wx",
                f"{get('s')} .45 * 2.57 swap - {prop} mc-wz",
                f"{get('s')} -.17 * {prop} mc-wb else 0 {prop} mc-wb then",
            ]
        if i == L.LANTERN_KEEPER:
            out += [
                f"{get('clock')} 2 / sin-rev {get('lift')} * .067 * {put('s')}",
                f"{get('s')} {prop} mc-wb",
            ]
        out += ["then"]
    out.append(
        f"589 mc@ {L.TOOL + L.LANTERN_KEEPER} mc@ * mc-night-factor * INDEXOF_POINT_POWER_SCALE {ix['WickLight']} write-actor-mailbox"
    )
    for name, _, count, _, _, base in planting.FAMILIES:
        if name in ("Bell", "River"):
            out.append(
                f"{count} 0 do i {base} + mc@ if {now} 5 i 3 mc-mod + / i .15 * + sin-rev .008 * {L.FOLIAGE} mc@ * i {ix[name + '0']} + mc-wb then loop"
            )
    out += [f"{L.FIREFLIES} mc@ if"]
    for i in range(14):
        k = ix[f"Spark{i}"]
        out += [
            f"{now} {10 + i} / {n(i * 0.18)} + {put('s')}",
            f"{get('s')} cos-rev 3 * {i * 2 - 11} + {k} mc-wx",
            f"{get('s')} sin-rev 2 * {i % 5 - 5} + {k} mc-wy",
            f"{get('s')} 3 * sin-rev 1.3 * {2 + i % 4} + {k} mc-wz",
        ]
    out += [f"then {L.WATER} mc@ if"]
    for i in range(4):
        out += [
            f"{t} .5 * {i * 0.25} + mc-frac -6.7 * 6.7 + dup {ix[f'Fall{i}']} mc-wz .5 * 13.88 + {ix[f'Fall{i}']} mc-wy"
        ]
    for i in range(6):
        k = ix[f"Ripple{i}"]
        out += [
            f"{t} 5 / {n(i * 0.16)} + mc-frac .5 * sin-rev .02 max dup INDEXOF_X_SCALE {k} write-actor-mailbox INDEXOF_Y_SCALE {k} write-actor-mailbox"
        ]
    out += [
        "then ;",
        ": mc-show",
        f"{mi} {t} 60 / + 60 / {ix['HandMinute']} mc-wb",
        f"{hr} 12 mc-mod {mi} 60 / + {t} 3600 / + 12 / {ix['HandHour']} mc-wb",
        f"{hr} 11 + 12 mc-mod 1 + {put('calls')}",
    ]
    for i in range(12):
        k = ix[f"Hour{i}"]
        out += [
            f"{mi} 0 = if {get('calls')} {i} > {t} {n(i * 1.4)} >= & {t} 23 < & else {mi} {5 * (i + 1)} = {mi} 15 mc-mod 0 = & {t} 7 < & then if 1 else 0 then {get('parade')} * {L.FLOWER + i} mc!",
            f"{mi} 0 = if {t} {n(i * 1.4)} - mc-sm 23 {t} - mc-sm * else {t} mc-sm 7 {t} - mc-sm * then .01 max",
            f"dup INDEXOF_X_SCALE {k} write-actor-mailbox INDEXOF_Z_SCALE {k} write-actor-mailbox",
        ]
    return out + [";"]
