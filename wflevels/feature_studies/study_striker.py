"""The December 31 studio stack. Every block and the ball are rigid bodies.

Mailbox 730 counts the shots and 740 holds the launch height. A page may write a
height to 741 to fire there. Bit i of 737 is set while block i is off its place.
"""

import bmesh
import bpy
from scene import Shape, actor, start, material


def cube(name, paint):
    mesh = bpy.data.meshes.new(name)
    mesh.materials.append(paint)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=0.87)
    # Without `affect` bmesh bevels the corners alone, and its default profile dents them.
    bmesh.ops.bevel(
        bm, geom=list(bm.edges), offset=0.075, segments=4, affect="EDGES", profile=0.5
    )
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def build():
    start(
        eye=(0, -5.6, 3.0),
        target=(-0.82, 0, 1.32),
        ambient=(0.56, 0.64, 0.78),
        sky=0x0B1B30,
    )
    tiles = [
        cube(name, material(name, color))
        for name, color in [
            ("Ivory", (0.98, 0.84, 0.68)),
            ("Jade", (0.035, 0.65, 0.58)),
            ("Brass", (0.97, 0.43, 0.105)),
        ]
    ]
    surface = {"Surface Friction": 0.55, "Vertical Elasticity": 0.0}
    for i in range(9):
        actor(
            "Block" + str(i),
            "platform",
            ((i % 3) * 0.88 - 0.6, 0, 0.443 + 0.884 * (i // 3)),
            tiles[(i + i // 3) % 3],
            Mobility="Rigid box",
            Mass=1.0,
            **surface,
        )
    shot = Shape().ball(material("Cherry", (0.96, 0.055, 0.025)), (0, 0, 0), 0.73, 40)
    # A small enamel marking makes rotation visible as the ball rolls away.
    shot.disc(
        material("Glint", (1, 0.84, 0.68), flat=True),
        (-0.26, -0.53, 0.43),
        0.085,
        0.01,
        (0.89, -0.36, 0),
    )
    shot.place("Shot", (-4.6, 0, 0.74), Mobility="Rigid ball", Mass=4.0, **surface)
    floor = Shape().box(
        material("Slate", (0.045, 0.085, 0.15)), (0, 0, -0.2), (60, 60, 0.4)
    )
    # Concentric bands of light around the impact area on the studio floor.
    for i in range(32):
        strength = (1 - i / 32) ** 2
        wash = material(
            "Pool" + str(i),
            (0.045 + 0.075 * strength, 0.085 + 0.19 * strength, 0.15 + 0.23 * strength),
        )
        floor.disc(
            wash, (0, 0, 0.002), (i + 1) * 0.26, 0.002, n=40, hole=max(0.001, i * 0.26)
        )
    light = material("Glow", (0.53, 1, 1), flat=True)
    halo = material("Halo", (0.055, 0.31, 0.40), flat=True)
    for x in (-4.6, -3.25, -1.9):
        floor.disc(halo, (x, 0, 0.009), 0.53, 0.005, n=48, hole=0.41)
        floor.disc(light, (x, 0, 0.015), 0.49, 0.005, n=48, hole=0.45)
    # The light discs stand proud of the slab, which stays the surface to rest on.
    floor.place("Floor", bounds=(-30, -30, -0.4, 30, 30, 0), **surface)
    return """
: aim 740 read-mailbox ;
: shot! {Shot} write-actor-mailbox ;
: speed! INDEXOF_ZSPEED shot! INDEXOF_YSPEED shot! INDEXOF_XSPEED shot! ;
: carry INDEXOF_Z_POS shot! -4.6 INDEXOF_X_POS shot! 0 INDEXOF_Y_POS shot!
  0 INDEXOF_ROTATION_A shot! 0 INDEXOF_ROTATION_B shot! 0 INDEXOF_ROTATION_C shot! 0 0 0 speed! ;
: fire carry 14.175 .9 .981 speed! 730 read-mailbox 1 + 730 write-mailbox ;
: home-x 3 mod .88 * .6 - ;
: home-z 3 / floor .884 * .443 + ;
: block! {Block0} + write-actor-mailbox ;
: block@ {Block0} + read-actor-mailbox ;
: rack 9 0 do
    i home-x INDEXOF_X_POS i block! 0 INDEXOF_Y_POS i block! i home-z INDEXOF_Z_POS i block!
    0 INDEXOF_ROTATION_A i block! 0 INDEXOF_ROTATION_B i block! 0 INDEXOF_ROTATION_C i block!
    0 INDEXOF_XSPEED i block! 0 INDEXOF_YSPEED i block! 0 INDEXOF_ZSPEED i block!
  loop 0 730 write-mailbox .74 740 write-mailbox ;
: off-place dup home-x over INDEXOF_X_POS swap block@ - abs .1 > if drop 1 else
    dup home-z swap INDEXOF_Z_POS swap block@ - abs .1 > if 1 else 0 then then ;
: displaced 0 1 9 0 do i off-place if swap over + swap then 2 * loop drop ;
4096 pressed 742 read-mailbox 0 = | if 1 742 write-mailbox rack then
8192 pressed if aim .4 + 2.34 min 740 write-mailbox then
16384 pressed if aim .4 - .74 max 740 write-mailbox then
action if aim fire then
741 read-mailbox if 741 read-mailbox .74 max fire 0 741 write-mailbox then
730 read-mailbox 0 = if aim carry then
displaced 737 write-mailbox
"""
