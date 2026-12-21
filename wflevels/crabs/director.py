"""Generate a zForth director using Blender's actual depth-first bone order."""

from math import atan2, hypot, tau
from pathlib import Path

import placement

HEROES = ("Fiddler", "Ghost", "Bubbler", "Blue", "Spider", "Decorator", "Red0")
DISTANCES = (3.3, 3.25, 2.5, 3.6, 5.7, 3.6, 3.0)
SETTINGS = (
    "View",
    "Layout",
    "Scatter preview",
    "Walk and swim",
    "Claw actions",
    "Feeding morph",
    "Algae wave",
    "Animated reds",
    "Rig updates",
    "Crab meshes",
    "Shore dressing",
    "Water layers",
    "Placement", "Seed mode", "Seed", "Shell pairs", "Mud residents", "Forest residents", "Minimum gap",

)


def leg_data(i, kind):
    spider = kind == "Spider"
    radius = 0.36 if spider else 0.67 if kind == "Blue" else 0.51
    reach = (1.13, 1.24, 1.18, 0.94)[i] * (1.86 if spider else 1)
    h = 0.65 if spider else 0.34
    lift = 0.48 if spider else 0.19
    upper = reach * 0.76 - radius * 0.7
    lower = reach * 0.24
    a = atan2(lift, upper) / tau
    b = atan2(h + lift - 0.017, lower) / tau
    return upper + lower, 0.017 - h, hypot(upper, lift), hypot(lower, h + lift - 0.017), a, a + b


def poses(kind, bones):
    lines = ["common-pose"]

    # Reuse one scratch block across the cast. The paddle rig has a different order.
    def cell(name, axis):
        return 710 + 3 * bones.index(name) + axis

    def turn(name, axis, expr):
        lines.append(f"{expr} {cell(name, axis)} putc")

    for key, side in [("l", -1), ("r", 1)]:
        for i in range(4):
            name = key + str(i)
            if kind == "Blue" and i == 3:
                turn(name, 0, "ct 4 * sin-rev .09 * 303 getc * 328 getc *")
                turn(key + "paddle", 2, f"ct 4 * cos-rev {side * 0.083} * 303 getc * 328 getc *")
                continue
            if kind == "Blue":
                turn(name, 2, "ct 2 * sin-rev .048 * 303 getc * 328 getc *")
            a = 324 if (i % 2 == 0) == (side == 1) else 326
            dx, dz, *parts = leg_data(i, kind)
            # Lift the second right foot to follow the submerged ridge profile.
            height = ""
            if kind == "Spider" and name == "r1":
                height = f" cx {a} getc 2.3064 + 1.04 * + 6.65 - .38 / sq 1 swap - 0 max sqrt .2 * +"
            params = " ".join(f"{p:.7f}" for p in parts)
            lines.append(
                f"{dx:.7f} {side} {a} xstep + {dz:.7f} {a + 1} getc +{height} {params} {side} {cell(name, 1)} inverse-leg"
            )
        turn(key + "eye", 1, f"ct .31 * {side * 0.13} + sin-rev .025 *")
        turn(key + "finger", 2, f"pulse {side * 0.049} *")
        turn(key + "arm", 0, "pulse -.078 *")
        turn(key + "fore", 2, f"cwave {side * 0.056} *")
        turn(key + "palm", 1, f"pulse {side * 0.047} *")
    if kind == "Fiddler":
        turn("rarm", 0, "pulse -.212 *")
        turn("rarm", 2, "cwave .078 *")
        turn("rfore", 2, "pulse -.065 *")
    if kind == "Decorator":
        turn("rarm", 0, "361 getc -.315 *")
        turn("rfore", 2, "0")
        turn("rpalm", 1, "0")
        lines.extend(["ct .58 * 791 putc", "306 getc 792 putc"])
    if kind == "Spider":
        turn("larm", 0, "pulse .077 *")
        turn("rarm", 0, "pulse .077 *")
    if kind == "Red":
        turn("rarm", 0, "pulse .06 *")
    return "\n".join(lines)


def director_script(indices, fields, cast, layouts, eye, pellet_heights, patches):
    code = (Path(__file__).parent / "movement.fth").read_text()
    code += f": option-c swap {indices['CrabSettings']} swap property@ if nip else drop then ;\n"
    # One compiled word per distinct pose. No dictionary growth with the size of the red colony.
    words = {}
    for spec in cast.values():
        body = poses(spec["kind"], spec["bones"])
        if body not in words:
            name = "pose-c" + str(len(words))
            words[body] = name
            code += f": {name}\n{body} ;\n"
        spec["word"] = words[body]
    code += placement.sampler(patches)
    tick = []
    # Visibility controls use the free range immediately after the pellet mailboxes.
    for field, default, mailbox in zip(SETTINGS, (8, 0, 0, 1, 1, 1, 1, 8, 1, 1, 1, 1, 0, 0, 1, 14, 2, 8, 6),
                                       (*range(300, 308), *range(273, 284)), strict=True):
        tick.append(f"{fields[field]} {default} option-c {mailbox} putc")
    tick.extend(placement.pool(indices, layouts))
    tick.append("input-crabs tour-camera")
    # Missing central residents cancel their shot and leave the camera wide.
    for subject, active in ((1, 650), (7, 652)):
        tick.append(f"{active} getc 0 = if 380 getc {subject} = if 0 380 putc then "
                    f"312 getc {subject} = if 0 313 putc then then")

    for i, (name, spec) in enumerate(cast.items()):
        kind = spec["kind"]
        idx = indices[name]
        grouped = name in ("Fiddler", "Female") or kind == "Red"
        if grouped:
            group = 2 + int(name[3:]) if kind == "Red" else i
            tick.append(f"{650+group} getc if")
        size = spec["size"]
        tick.append(f"ct {(0.48 + i * 0.031):.4f} * {i * 0.153:.4f} + 360 putc")
        if name in ("Nursery", "NurseryMate"):
            tick.append(f"{spec['pos'][0]} 1.83 0 home ct .14 * sin-rev .09 * dup {size} / feet cx + 320 putc")
        elif kind in ("Fiddler", "Female"):
            tick.append(f"{442+3*i} getc {443+3*i} getc 0 home ct .19 * sin-rev .14 * dup {size} / feet cx + 320 putc")
        elif kind == "Red":
            j = int(name[3:])
            tick.append(f"{448+3*j} getc {449+3*j} getc 0 home")
            tick.append(
                f"ct 34 / {j * 0.008:.4f} + part .12 - 1.85 * limit .5 * sin-rev dup 1.42 * cx + 320 putc .50 * cy swap - 321 putc"
            )
            tick.append(f"cx {size} / {j * 0.084:.4f} + feet")
        elif kind == "Ghost":
            tick.append("ct 10 / part 330 putc 330 getc .23 - 13 * ease 330 getc .74 - 16 * ease - 331 putc")
            tick.append(
                "2.54 331 getc 3.11 * + 3.33 330 getc .32 - 20 * ease 330 getc .68 - 20 * ease - -1.12 * home cx .8 / feet"
            )
        elif kind == "Bubbler":
            tick.append("ct 27 / part 6.75 * 332 putc 332 getc 6 min floor .067 * .194 + 333 putc")
            tick.append(
                "332 getc part dup .75 / limit swap .75 - 4 * ease - .92 * .37 + 334 putc 333 getc cos-rev 334 getc * .42 + 333 getc sin-rev 334 getc * 1.39 + 0 home 334 getc .49 / feet"
            )
            tick.append(f"333 getc .25 + INDEXOF_ROTATION_C {idx} write-actor-mailbox")
        elif kind == "Blue":
            tick.append(
                f"ct 11 / sin-rev 1.78 * {spec['pos'][0]} + ct .14 * sin-rev .59 * -2.77 + ct 11 / cos-rev abs 328 putc 328 getc .48 * -1.37 + home cx .86 / feet"
            )
            tick.append(
                f"cx .11 + cy .09 + -1.419 {indices[name + 'Shade']} xyz"
            )
        elif kind == "Spider":
            tick.append("ct .077 * sin-rev .43 * 4.34 + -2.44 -1.41 home cx 1.04 / feet")
        elif kind == "Decorator":
            tick.append("ct .089 * cos-rev .39 * -4.15 + -2.44 -1.41 home cx .91 / feet")
            tick.append(
                "ct 10 / part 362 putc 362 getc .24 - 4 * ease 362 getc .64 - 4 * ease - 304 getc * 361 putc"
            )
        tick.append(f"{idx} arrive")
        if name in ("Nursery", "Cove"):
            tick.append(f"{9 if name == 'Nursery' else 10} 5 look-here")
        if name in HEROES:
            k = HEROES.index(name)
            tick.append(f"{k + 1} {DISTANCES[k]} look-here")
        tick.append(f"273 getc 0 <> 307 getc {j} > & if" if kind == "Red" else "273 getc if")
        n = 10 + len(spec["bones"]) * 3 + 2 * (kind == "Decorator")
        tick.append(f"{spec['word']} 700 {n} 8 {idx} deform-block {800 + i} putc")
        tick.append("then")
        if grouped:
            tick.append("then")
        if kind == "Blue":
            # Clear channels the alternate joint order wrote, including both rear paddles.
            tick.extend(f"0 {i} putc" for i in range(710, 797))
        if kind == "Fiddler":
            tick.append(f"0 {712 + 3 * spec['bones'].index('rarm')} putc")
        if kind == "Decorator":
            # The fixed finger tip is at (.29,-1,.41) in model units and
            # rotates about (.29,-.2,.34). Follow it up, then pin the sprig
            # to the shell. Sink it among the tufts before the next pickup.
            tick.append("361 getc 363 putc 362 getc .49 > 304 getc & if 1 363 putc then")
            tick.append("363 getc -.315 * sincos-rev 365 putc 364 putc")
            tick.append(
                f"cx .2639 + cy .182 - .728 365 getc * - .0637 364 getc * - cz .3094 + .728 364 getc * - .0637 365 getc * + 362 getc .92 - 12.5 * ease .56 * - {indices['Sprig']} xyz"
            )
    # Remove each pellet as the advancing foam reaches it. Do not reappear on the ebb.
    tick.append("332 getc 6 - 1.333333 * limit .5 min .5 * sin-rev 2.8 * 338 putc")
    for i, y in enumerate(pellet_heights):
        tick.append(
            f"332 getc {i // 7 + (i % 7 + 1) * 0.75 / 7:.5f} > 338 getc {y:.5f} < & if 1 else 0 then {230 + i} putc"
        )
    tick.append("332 getc 6 < 332 getc part .75 < & if 1 else 0 then 272 putc")
    tick.append(
        "332 getc part 9.333333 * part 335 putc .21 335 getc .50 * - 336 putc 333 getc cos-rev 336 getc * 337 putc"
    )
    tick.append(
        f"INDEXOF_X_POS {indices['Bubbler']} read-actor-mailbox 337 getc + INDEXOF_Y_POS {indices['Bubbler']} read-actor-mailbox 333 getc sin-rev 336 getc * + .15 335 getc .1 * - {indices['Pellet']} xyz"
    )
    # A small swash continues between the larger pellet-clearing waves.
    tick.append("ct .19 * sin-rev .16 * .18 + 332 getc 6 - 1.333333 * limit .5 * sin-rev 2.8 * + 339 putc")
    tick.append(f"0 339 getc .022 {indices['Tide']} xyz")
    tick.append(f"0 339 getc .036 {indices['Wash']} xyz")
    tick.append(f"ct .107 * sin-rev .42 * ct .19 * sin-rev .22 * .052 {indices['Glints']} xyz")
    tick.append(f"ct .073 * cos-rev .61 * ct .127 * sin-rev .34 * .063 {indices['Ripples']} xyz")
    tick.append(f"ct .081 * sin-rev .32 * ct .104 * cos-rev .15 * -1.431 {indices['Caustics']} xyz")
    tick.append(f"{-eye[1]} {eye[2]} compose-view")
    tick.append(f"314 getc 315 getc 316 getc {indices['LookAt']} xyz")
    for camera in ("Camera", "cs_wide"):
        tick.append(f"{indices[camera]} camera-here")
    return code + ": shore-tick\n" + "\n".join(tick) + " ;\nshore-tick\n"
