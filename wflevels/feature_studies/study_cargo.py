"""Loose crates on a moving tray. Nothing ties the crates to the tray but friction.

The tray is an ordinary platform that the script moves through its position
mailboxes. The crates are rigid bodies. Mailbox 730 counts the crates dropped
from above, 731 counts the six authored crates that have left the tray, 732 is
where the first crate stands on the tray, 740
holds the tray's position along the rails and 741 its speed.
"""

from scene import Shape, actor, material, start

GRIP = {"Surface Friction": 0.5, "Vertical Elasticity": 0.0}
TOP = 0.1  # the tray's surface above its origin
CRATES = [  # x on the tray, height above its surface, edge length
    (-0.95, 0.0, 0.8),
    (0.0, 0.0, 0.8),
    (0.95, 0.0, 0.8),
    (-0.48, 0.8, 0.7),
    (0.48, 0.8, 0.7),
    (0.0, 1.5, 0.55),
]
EXTRAS = 6


def crate(size, panel, frame):
    """A slatted box whose outline is exactly the cube it collides as."""
    bar, half = size * 0.13, size / 2
    shape = Shape().box(panel, (0, 0, 0), [size * 0.94] * 3)
    edge = half - bar / 2
    for a in (-edge, edge):
        for b in (-edge, edge):
            shape.box(frame, (0, a, b), (size, bar, bar))
            shape.box(frame, (a, 0, b), (bar, size, bar))
            shape.box(frame, (a, b, 0), (bar, bar, size))
    return shape


def build():
    start(
        eye=(0.3, -8.0, 4.4),
        target=(0.3, 0, 1.9),
        ambient=(0.56, 0.62, 0.74),
        sky=0x10243A,
    )
    frame = material("Batten", (0.36, 0.17, 0.06))
    panels = [
        material(name, color)
        for name, color in [
            ("Pine", (0.93, 0.62, 0.28)),
            ("Teal", (0.05, 0.55, 0.52)),
            ("Coral", (0.95, 0.30, 0.17)),
        ]
    ]
    for i, (x, z, size) in enumerate(CRATES):
        crate(size, panels[i % 3], frame).place(
            f"Crate{i}",
            (-3.2 + x, 0, 1.4 + TOP + z + size / 2),
            Mobility="Rigid box",
            Mass=size**3 * 2,
            **GRIP,
        )
    crate(0.6, material("Lemon", (0.98, 0.80, 0.16)), frame).place(
        "Extra",
        (0, -50, 0),
        Mobility="Rigid box",
        Mass=0.45,
        **GRIP,
        **{"Template Object": "True"},
    )
    import bpy

    bpy.data.objects["Level"]["wf_Number Of Temporary Objects"] = EXTRAS + 4

    steel = material("Steel", (0.34, 0.42, 0.50))
    hazard = material("Hazard", (1.0, 0.72, 0.08))
    dark = material("Dark", (0.05, 0.07, 0.10))
    tray = Shape().box(steel, (0, 0, 0), (4, 2.4, 0.2))
    for i in range(10):
        tray.box(
            hazard if i % 2 else dark, (-1.8 + i * 0.4, -1.205, 0), (0.4, 0.01, 0.2)
        )
    for x in (-1.3, 1.3):
        for y in (-0.9, 0.9):
            tray.disc(dark, (x, y, -0.2), 0.16, 0.12, (1.5708, 0, 0), n=20)
    # The wheels hang below the slab, which alone is the surface to rest on.
    tray.place("Tray", (-3.2, 0, 1.4), bounds=(-2, -1.2, -0.1, 2, 1.2, 0.1), **GRIP)

    # Rails rise a quarter of a unit per unit. They collide as the shape you see.
    rails = Shape()
    for y in (-0.9, 0.9):
        rails.box(steel, (0, y, 1.77), (10.8, 0.12, 0.12), (0, -0.245, 0))
        for x in (-5, -2.5, 0, 2.5, 5):
            height = 1.72 + x * 0.25
            rails.box(dark, (x, y, height / 2), (0.14, 0.14, height))
    actor("Rails", "statplat", (0, 0, 0), rails.mesh("Rails"), **{"Surface Friction": 0.4})

    floor = Shape().box(
        material("Slate", (0.055, 0.10, 0.16)), (0, 0, -0.2), (60, 60, 0.4)
    )
    for i in range(24):
        glow = (1 - i / 24) ** 2
        floor.disc(
            material(
                f"Pool{i}",
                (0.055 + 0.10 * glow, 0.10 + 0.17 * glow, 0.16 + 0.20 * glow),
            ),
            (0, 0, 0.002),
            (i + 1) * 0.45,
            0.002,
            n=40,
            hole=max(0.001, i * 0.45),
        )
    floor.place("Floor", bounds=(-30, -30, -0.4, 30, 30, 0), **GRIP)

    stow = "\n".join(
        f"  {x - 3.2:.3f} {1.4 + TOP + z + size / 2:.3f} {i} {{Crate0}} + put"
        for i, (x, z, size) in enumerate(CRATES)
    )
    return f"""
: x@ 740 read-mailbox ;
: z@ x@ .25 * 2.2 + ;
: v@ 741 read-mailbox ;
: it 743 read-mailbox ;
: it@ it read-actor-mailbox ;
: it! it write-actor-mailbox ;
: put 743 write-mailbox INDEXOF_Z_POS it! INDEXOF_X_POS it! 0 INDEXOF_Y_POS it!
  0 INDEXOF_ROTATION_A it! 0 INDEXOF_ROTATION_B it! 0 INDEXOF_ROTATION_C it!
  0 INDEXOF_XSPEED it! 0 INDEXOF_YSPEED it! 0 INDEXOF_ZSPEED it! ;
: slot 730 read-mailbox {EXTRAS} mod 750 + ;
: clear {EXTRAS} 0 do i 750 + read-mailbox if
    0 INDEXOF_ALIVE i 750 + read-mailbox write-actor-mailbox 0 i 750 + write-mailbox then loop ;
: load clear 0 730 write-mailbox 0 741 write-mailbox -3.2 740 write-mailbox
{stow} ;
: drop-in slot read-mailbox if x@ z@ 4 + slot read-mailbox put
  else x@ 0 z@ 4 + {{Extra}} spawn-template slot write-mailbox then
  730 read-mailbox 1 + 730 write-mailbox ;
: toward over - dt 12 * min dt -12 * max + ;
: steer v@ drive 5 * toward 741 write-mailbox
  x@ v@ dt * + dup abs 3.2 > if 0 741 write-mailbox then -3.2 max 3.2 min 740 write-mailbox ;
: cruise t 7 / .25 + sin-rev -3.2 * 740 write-mailbox ;
: gone {{Crate0}} + 743 write-mailbox INDEXOF_X_POS it@ x@ - abs 2.2 > INDEXOF_Z_POS it@ z@ < | if 1 else 0 then ;
: lost 0 {len(CRATES)} 0 do i gone + loop ;
4096 pressed 742 read-mailbox 0 = | if 1 742 write-mailbox load then
714 read-mailbox if steer else cruise then
x@ INDEXOF_X_POS {{Tray}} write-actor-mailbox z@ INDEXOF_Z_POS {{Tray}} write-actor-mailbox
action if drop-in then
lost 731 write-mailbox
INDEXOF_X_POS {{Crate0}} read-actor-mailbox x@ - 732 write-mailbox
"""
