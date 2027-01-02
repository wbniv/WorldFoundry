"""Resize one instance of a shared spruce mesh beside two fixed references."""

from scene import start, actor, Shape, material


def build():
    start(eye=(0, -8.4, 3.5), target=(0, 0, 2.65), sky=0x244659)
    colors = [
        (0.62, 0.28, 0.09),
        (0.014, 0.29, 0.2),
        (0.025, 0.47, 0.32),
        (0.055, 0.64, 0.38),
        (0.97, 0.94, 0.78),
    ]
    pine = Shape()
    for i, (lo, hi, r, s) in enumerate(
        [
            (0, 1, 0.2, 0.16),
            (0.65, 2.2, 1.22, 0.15),
            (1.3, 2.8, 1, 0.11),
            (2, 3.5, 0.82, 0.02),
            (2.68, 3.58, 0.48, 0.01),
        ]
    ):
        pine.lathe(
            material("Fir" + str(i), colors[i]),
            (0, 0, 0),
            [(0.001, lo), (r, lo), (s, hi), (0.001, hi)],
            10,
        )
    mesh = pine.mesh("Pine")
    snow = material("Snow", (0.74, 0.92, 1))
    slate = material("Slate", (0.07, 0.18, 0.31))
    ticks = Shape()
    base = Shape()
    for i, (x, size) in enumerate([(-5.1, 0.6), (-0.75, 1), (4.15, 1.5)]):
        base.disc(slate, (x, 0, -0.18), 2, 0.18).disc(snow, (x, 0, -0.05), 1.98, 0.1)
        actor("Fir" + str(i), "platform", (x, 0, 0), mesh).scale = (size,) * 3
        ticks.box(snow, (x - 1.99, 0.3, 2.72), (0.03, 0.025, 5.48))
        for j in range(16):
            ticks.box(
                snow,
                (x - 1.90, 0.3, j * 0.358),
                (0.48 if j % 5 == 0 else 0.2, 0.04, 0.032),
            )
    base.place("Plinths")
    ticks.place("Rule")
    # 730 holds the requested size, 731 the direction of the automatic sweep.
    # Read the actor back after the writes so the UI can report its actual size.
    return """
: pine! {Fir1} write-actor-mailbox ;
: resize
  dup INDEXOF_X_SCALE pine!
  dup INDEXOF_Y_SCALE pine!
      INDEXOF_Z_SCALE pine! ;
: size 730 read-mailbox ;
size 0 = 4096 held | if 1 730 write-mailbox 0 731 write-mailbox then
drive if
  1 712 write-mailbox
  size drive dt * .62 * + .5 max 1.5 min 730 write-mailbox
else
  enabled t .45 > & if
    size 1.5 >= if 1 731 write-mailbox then
    size .5 <= if 0 731 write-mailbox then
    size 731 read-mailbox if -.4 else .4 then dt * + .5 max 1.5 min 730 write-mailbox
  then
then
size resize
INDEXOF_X_SCALE {Fir1} read-actor-mailbox 732 write-mailbox
INDEXOF_Y_SCALE {Fir1} read-actor-mailbox 733 write-mailbox
INDEXOF_Z_SCALE {Fir1} read-actor-mailbox 734 write-mailbox
alternate if -9 else 0 then INDEXOF_Z_POS {Rule} write-actor-mailbox
"""
