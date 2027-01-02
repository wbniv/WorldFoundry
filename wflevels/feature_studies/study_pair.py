"""Two eye-level views of Ember and Pepe passing a star."""

import math
import sys

from scene import ROOT, Shape, material, pi, shot, start


def build():
    start(eye=(0, -1.18, 1.82), target=(0, 1.96, 1.38), ambient=(1, 1, 1), sun=None)
    shot("Reverse", (0, 1.18, 1.82), (0, -1.96, 1.38))
    sys.path.insert(0, str(ROOT / "wflevels" / "spawn_study"))
    from characters import dragon, pepe, pedestal

    dragon().export("Ember", (0, 1.96, 0))
    pepe().export("Pepe", (0, -1.96, 0)).rotation_euler.z = pi
    base = pedestal()
    base.export("North", (0, 1.96, 0))
    base.export("South", (0, -1.96, 0))

    # Opposite ends of a little observatory. Each portal has its own sky.
    dusk = material("Dusk", (0.047, 0.078, 0.16), flat=True)
    gold = material("Brass", (1, 0.68, 0.24), flat=True)
    light = material("Light", (1, 0.98, 0.77), flat=True)
    room = Shape().box(dusk, (0, 0, -0.1), (16, 16, 0.2))
    for side, color, rim in (
        (1, (0.03, 0.24, 0.32), (0.22, 0.89, 0.88)),
        (-1, (0.22, 0.12, 0.34), (0.96, 0.46, 0.53)),
    ):
        sky = material("Sky", color, flat=True)
        edge = material("Edge", rim, flat=True)
        room.box(dusk, (0, side * 4.6, 2), (16, 0.1, 9))
        centre = (0, side * 4.45, 1.42)
        room.disc(sky, centre, 2.09, 0.06, (pi / 2, 0, 0), 80)
        for r, mat in ((2.09, edge), (2.18, gold)):
            room.disc(mat, centre, r, 0.08, (pi / 2, 0, 0), 80, r - 0.024)
        for i in range(32):
            a = i * pi / 16
            r = 1.96 if i % 2 else 1.81
            room.ball(
                light,
                (r * math.cos(a), side * 4.33, 1.42 + r * math.sin(a)),
                0.036 if i % 4 else 0.061,
                8,
            )
        for i in range(3):
            room.disc(
                edge,
                (0, side * 1.96, 0.005),
                1.21 + i * 0.16,
                0.006,
                n=64,
                hole=1.20 + i * 0.16,
            )
    room.place("Observatory")

    star = Shape()
    for i in range(5):
        a = i * 2 * pi / 5
        star.ball(
            gold,
            (0.086 * math.sin(a), 0, 0.086 * math.cos(a)),
            (0.045, 0.048, 0.089),
            12,
            (0, a, 0),
        )
    star.ball(light, (0, 0, 0), 0.085, 16).place("Star")
    # The host supplies the second player's phase and camera choice before
    # each step. Drive both cameras and all moving actors from those values.
    return """
    : clock 721 read-mailbox ;
    : across clock sin-rev ;
    : swivel clock .25 + sin-rev ;
    720 read-mailbox 0 = if
      4096 held if 0 else
        clock drive if drive dt * .32 * + else enabled if dt .16 * + then then
      then dup floor - 721 write-mailbox
      alternate 722 write-mailbox
    then
    720 read-mailbox 722 read-mailbox = if
      {Main} -1.18
    else
      {Reverse} 1.18
    then
    dup 730 write-mailbox INDEXOF_Y_POS {Camera} write-actor-mailbox
    INDEXOF_CAMSHOT write-mailbox
    swivel .22 * INDEXOF_X_POS {Star} write-actor-mailbox
    across .52 * dup 731 write-mailbox INDEXOF_Y_POS {Star} write-actor-mailbox
    across dup * .28 * 1.42 swap - INDEXOF_Z_POS {Star} write-actor-mailbox
    clock 2 * INDEXOF_ROTATION_B {Star} write-actor-mailbox
    swivel .024 * dup INDEXOF_ROTATION_C {Ember} write-actor-mailbox
    .5 swap - INDEXOF_ROTATION_C {Pepe} write-actor-mailbox
    """
