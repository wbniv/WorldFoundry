"""A travelling radial wave displaces the drum head before normal calculation."""

from math import hypot, pi
from scene import start, Shape, material, light


def build():
    start(eye=(0, -6.3, 4.2), sun=None, ambient=(0.16, 0.22, 0.31))
    light(
        "Lamp",
        "Lamp",
        (1, 0.83, 0.51),
        (-4, 1, 3),
        **{"Lamp power": 80.0, "Lamp reach": 20.0, "Lamp shadows": 0},
    )
    gold = material("Brass", (0.89, 0.51, 0.09))
    metal = material("Silver", (0.39, 0.67, 0.89))
    body = Shape().disc(gold, (0, 0, -0.63), 4.08, 1.32, n=64, hole=3.93)
    for i in range(16):
        from math import sin, cos

        a = pi * i / 8
        body.disc(metal, (4.04 * cos(a), 4.04 * sin(a), -0.56), 0.111, 1.36, n=10)
    body.place("Rim")
    skin = (
        Shape()
        .lathe(metal, (0, 0, 0), [(4 - i * 0.0999, 0) for i in range(41)], 64)
        .place("Skin")
    )
    skin["wf_pose"] = True
    mesh = skin.data
    mesh.attributes.new("wf_wave_offset", "FLOAT_VECTOR", "POINT")
    mesh.attributes.new("wf_wave_delay", "FLOAT", "POINT")
    for v in mesh.vertices:
        r = hypot(*v.co[:2])
        mesh.attributes["wf_wave_offset"].data[v.index].vector = (
            0,
            0,
            0.46 * (1 - r / 4),
        )
        mesh.attributes["wf_wave_delay"].data[v.index].value = r * 0.68
    return "phase 6 * 730 write-mailbox enabled 731 write-mailbox 730 2 8 {Skin} deform-block drop"
