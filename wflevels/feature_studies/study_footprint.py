"""Minimal grid, a movable figure and one extra plinth for the starter exercise."""

import runpy

from scene import ROOT, actor, start, Shape, material, shot


def grid():
    baseline = runpy.run_path(str(ROOT / "wflevels/baseline/generate.py"))
    spacing = baseline["C"]["grid_minor"]
    light = material("Ivory", (0.85, 0.81, 0.67))
    slate = material("Slate", (0.17, 0.34, 0.42))
    floor = baseline["Geometry"]("Floor")
    for x in range(-7, 8):
        for y in range(-5, 6):
            origin = (x * spacing, y * spacing)
            half = spacing * 0.49
            floor.box(
                (origin[0] - half, origin[1] - half, -0.23),
                (origin[0] + half, origin[1] + half, 0),
                light if (x + y) % 2 else slate,
            )
    for axis, rgb in enumerate(
        [(0.94, 0.32, 0.31), (0.4, 0.73, 0.42), (0.26, 0.65, 0.96)]
    ):
        baseline["arrow"](floor, axis, material(f"Axis{axis}", rgb, flat=True))
    actor("Grid", "platform", mesh=floor.mesh())


def build():
    start(eye=(0, -8, 6), target=(0, 0, 0.51), ambient=(0.53, 0.59, 0.73))
    shot("Side", (6, -7, 4), (0, 0, 0.51))
    grid()
    amber = material("Amber", (1, 0.48, 0.08))
    blue = material("Blue", (0.035, 0.22, 0.54))
    mint = material("Glass", (0.43, 0.99, 0.86), flat=True)
    # A single addition to the measuring grid.
    Shape().box(amber, (2, 0, 0.5), (1, 1, 1)).place("Plinth")
    body = (
        Shape()
        .ball(blue, (0, 0, 0.65), (0.37, 0.31, 0.58), 18)
        .ball(amber, (0, 0, 1.39), 0.51, 18)
    )
    body.box(mint, (0, -0.39, 1.38), (0.7, 0.17, 0.29))
    for x in (-0.18, 0.18):
        body.box(blue, (x, 0, 0.17), (0.26, 0.47, 0.32))
    body.place("Walker", (-2, 0, 0))
    return """
    : x 730 read-mailbox 2 - ;
    : z 731 read-mailbox ;
    : vz 732 read-mailbox ;
    : above 2 - abs .74 < ;
    4096 held if 0 730 write-mailbox 0 731 write-mailbox 0 732 write-mailbox
    else
      action if vz 0 = if 6.8 732 write-mailbox then then
      x drive 3.2 * dt * + -6 max 6 min dup above z 1 < & if drop else 2 + 730 write-mailbox then
      vz dt 15 * - 732 write-mailbox
      z dt vz * + x above if 1 else 0 then
      2dup <= if swap drop 0 732 write-mailbox else drop then 731 write-mailbox
    then
    x INDEXOF_X_POS {Walker} write-actor-mailbox z INDEXOF_Z_POS {Walker} write-actor-mailbox
    """
